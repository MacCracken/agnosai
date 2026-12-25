#!/usr/bin/env python3
"""Run the release gate: everything CI runs, before CI does.

    scripts/gate.py                 here, in about ten minutes
    scripts/gate.py --container     the same steps as CI's runner has them, from nothing, in about half an hour
    scripts/gate.py --list          the steps, and what becomes of each
    scripts/gate.py fuzz clean      only the steps with one of these in their name

**The steps come from `.github/workflows/ci.yml`, not from a list here**, so a step added to CI is in the gate. Here,
the ones that install things are left out, and `Test` is `scripts/suites.py`, which runs the same suites and compiles
them side by side.

`--container` copies the tree, changes not committed included, into a bare ubuntu:26.04 and runs every step there as a
new user with an empty home. It has no `lib/`, no toolchain and no resolved dependencies, so it finds what only works on
this machine. It needs Docker. Some suites skip what a container forbids, so it counts fewer assertions than here.

A failing step does not stop the ones after it. Exits 1 if any failed.
"""
import argparse
import os
import re
import shutil
import signal
import subprocess
import sys
import time

import gate_common as gate

IMAGE = "ubuntu:26.04"
WORKFLOW = os.path.join(gate.ROOT, ".github", "workflows", "ci.yml")
# What a development machine has already, and would not want changed under it.
NOT_HERE = {"Install Cyrius toolchain", "Install wasmtime"}
INSTEAD = {"Test": "python3 scripts/suites.py"}


def ci_steps():
    """[(name, script, environment)] for each step of CI's job that runs a script."""
    try:
        import yaml
    except ImportError:
        sys.exit("this reads ci.yml with PyYAML, which is not installed (python3-yaml, or python-yaml)")
    with open(WORKFLOW, encoding="utf-8") as f:
        steps = yaml.safe_load(f)["jobs"]["build-and-test"]["steps"]
    out = []
    for s in steps:
        if "run" not in s:
            continue
        script = s["run"].replace("${{ github.event.repository.name }}", "agnosai")
        if "${{" in script:
            sys.exit(f"ci.yml's step {s['name']!r} uses an expression this does not know: {script[:200]}")
        out.append((s["name"], script, {k: str(v) for k, v in (s.get("env") or {}).items()}))
    return out


def said(text):
    """What a step that passed has to say for itself, in a line."""
    tally = re.findall(r"(\d+) passed, (\d+) failed \(\d+ total\)", text)
    ours = re.search(r"^(\d+ suites, .*), \d+ s$", text, re.M)
    if ours:
        return ours[1]
    if tally:
        return f"{sum(int(a) for a, _ in tally)} assertions passed in {len(tally)} results"
    for want in (r"^.*\d+/\d+.*(?:referenced|\d%).*$", r"^=== \d+.*$", r"^cleanliness check OK"):
        found = re.findall(want, text, re.M)
        if found:
            return found[-1].strip(" =")[:100]
    return ""


def report(name, code, took, text):
    line = said(text)
    print(f"{'ok  ' if code == 0 else 'FAIL'} {name}, {took:.0f} s" + (f": {line}" if line and code == 0 else ""),
          flush=True)
    if code:
        print("   " + "\n   ".join(text.splitlines()[-40:]), flush=True)


def here(steps):
    os.makedirs(gate.WORK, exist_ok=True)
    failed = []
    for name, script, extra in steps:
        if name in NOT_HERE:
            continue
        env = gate.toolchain_env(tmp=os.path.join(gate.WORK, "tmp"), **extra)
        t0 = time.time()
        p = subprocess.run(gate.nice(["bash", "-e", "-c", INSTEAD.get(name, script)]), cwd=gate.ROOT, env=env,
                           text=True, errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        report(name, p.returncode, time.time() - t0, p.stdout)
        if p.returncode:
            failed.append(name)
    return failed


# In the container, as root: what GitHub's runner image comes with, and a user who has never run anything.
_ROOT_SH = """#!/bin/bash
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq >/dev/null
apt-get install -y -qq curl ca-certificates xz-utils python3 git sudo build-essential >/dev/null
useradd -m runner
echo 'runner ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/runner
mkdir -p /home/runner/agnosai
tar xf /gate/tree.tar -C /home/runner/agnosai
chown -R runner:runner /home/runner
exec su runner -c 'python3 -u /gate/steps.py'
"""

# As that user: each step in turn, with PATH carried between them as GitHub does.
_STEPS_PY = '''import json, os, subprocess, time
os.environ.update(HOME="/home/runner", GITHUB_PATH="/tmp/github-path", RUNNER_TEMP="/tmp")
open("/tmp/github-path", "w").close()
os.chdir("/home/runner/agnosai")
for name, script, extra in json.load(open("/gate/steps.json")):
    path = [p for p in open("/tmp/github-path").read().split("\\n") if p] + [os.environ["PATH"]]
    t0 = time.time()
    p = subprocess.run(["bash", "-e", "-c", script], env=dict(os.environ, **extra, PATH=":".join(path)),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(json.dumps([name, p.returncode, time.time() - t0, p.stdout.decode("utf-8", "replace")]), flush=True)
'''


def files_to_copy():
    """What a commit of the tree as it stands would hold: tracked and new files, less deleted and ignored ones."""
    p = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=gate.ROOT, check=True,
                       stdout=subprocess.PIPE)
    return [f for f in p.stdout.decode().split("\0") if f and os.path.lexists(os.path.join(gate.ROOT, f))]


def container(steps, cpus):
    import json
    import tarfile
    if not shutil.which("docker"):
        sys.exit("--container needs docker")
    d = gate.work_dir("container", fresh=True)
    with tarfile.open(os.path.join(d, "tree.tar"), "w") as t:
        for f in files_to_copy():
            t.add(os.path.join(gate.ROOT, f), f, recursive=False)
    for name, text in (("root.sh", _ROOT_SH), ("steps.py", _STEPS_PY), ("steps.json", json.dumps(steps))):
        with open(os.path.join(d, name), "w", encoding="utf-8") as f:
            f.write(text)
    box = f"agnosai-gate-{os.getpid()}"
    cmd = ["docker", "run", "--rm", "--name", box, f"--cpus={cpus}", "-v", f"{d}:/gate:ro"]
    if not os.path.isdir(f"/lib/modules/{os.uname().release}"):
        # The kernel was updated and not yet booted, so Docker cannot load `veth` for a network of the container's own.
        print("the running kernel's modules are gone, so the container shares this machine's network")
        cmd.append("--network=host")
    failed, seen, other = [], 0, []

    def stopped(*_):
        # `docker run` is only a client: the container goes on without it.
        subprocess.run(["docker", "kill", box], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        sys.exit("stopped")

    signal.signal(signal.SIGTERM, stopped)
    signal.signal(signal.SIGINT, stopped)
    with subprocess.Popen(cmd + [IMAGE, "bash", "/gate/root.sh"], text=True, errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as p:
        for line in p.stdout:
            try:
                name, code, took, text = json.loads(line)
            except ValueError:
                other.append(line.rstrip())
                continue
            seen += 1
            report(name, code, took, text)
            if code:
                failed.append(name)
    if seen < len(steps):
        print("\n".join(other[-20:]))
        failed.append(f"the container, which stopped after {seen} of {len(steps)} steps")
    shutil.rmtree(d, ignore_errors=True)
    return failed


def main():
    ap = argparse.ArgumentParser(description="Run the release gate: everything CI runs, before CI does.")
    ap.add_argument("only", nargs="*", help="run only steps whose name contains one of these")
    ap.add_argument("--container", action="store_true", help="in a bare ubuntu:26.04, as CI's runner does")
    ap.add_argument("--cpus", type=int, default=4, help="CPUs the container may use (4, as a runner has)")
    ap.add_argument("--list", action="store_true", help="print the steps and stop")
    a = ap.parse_args()

    steps = ci_steps()
    if a.only:
        if a.container:
            sys.exit("--container runs every step: each needs what the ones before it set up")
        steps = [s for s in steps if any(o.lower() in s[0].lower() for o in a.only)]
        if not steps:
            sys.exit("no step has that name")
    if a.list:
        for name, _, _ in steps:
            print(f"{name}" + (": only in the container" if name in NOT_HERE else
                               f": here, {INSTEAD[name]}" if name in INSTEAD else ""))
        return 0

    began = time.time()
    failed = container(steps, a.cpus) if a.container else here(steps)
    print(f"gate {'FAILED: ' + ', '.join(failed) if failed else 'passed'}, {(time.time() - began) / 60:.0f} min")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
