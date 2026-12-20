"""What the gate's tools share: the pinned toolchain, copies of the tree, and how a suite's answer is read."""
import functools
import os
import re
import select
import shutil
import signal
import subprocess
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Everything the tools write goes here. `build/` is ignored by git, and it is not /tmp, which is a quota'd tmpfs on
# some machines and fills up.
WORK = os.path.join(ROOT, "build", "gate")

# Left out of a copy: what a build makes, what git keeps, and an agent's own files. `lib/` is copied, as a build
# without it resolves every dependency again.
_NOT_COPIED = ("build", ".git", ".claude", "target", "__pycache__")


def pin(tree=ROOT):
    """The toolchain version `tree` is pinned to, from its manifest."""
    with open(os.path.join(tree, "cyrius.cyml"), encoding="utf-8") as f:
        return re.search(r'^cyrius = "([^"]+)"', f.read(), re.M).group(1)


@functools.lru_cache(maxsize=None)
def _cyrius_home(version):
    """A CYRIUS_HOME with nothing in it but toolchain `version`, or "" when that is not installed beside others.

    **Putting a version's `bin` first on PATH is not enough.** `cyrius` takes its compiler from `$CYRIUS_HOME/bin`, and
    `~/.cyrius/bin` is whichever version was installed last: 6.7.18's driver ran 6.7.22's compiler, said it was 6.7.18,
    and the server came out at 1.3 MB for the release's 3.5 (2.8.1)."""
    real = os.path.expanduser("~/.cyrius")
    own = os.path.join(real, "versions", version)
    if not os.path.isdir(os.path.join(own, "bin")):
        return ""
    home = work_dir("home-" + version)
    for name, target in (("bin", os.path.join(own, "bin")), ("lib", os.path.join(own, "lib")),
                         ("deps", os.path.join(real, "deps")), ("versions", os.path.join(real, "versions"))):
        link = os.path.join(home, name)
        if not os.path.islink(link):
            os.symlink(target, link)
    with open(os.path.join(home, "current"), "w", encoding="ascii") as f:
        f.write(version + "\n")
    return home


def toolchain_env(tree=ROOT, tmp=None, **extra):
    """The environment a build or a suite of `tree` runs in: the toolchain it is pinned to and no other, as on CI's
    runner. Its `bin` is first on PATH too, as `sandbox_cx` looks there for an interpreter."""
    env = dict(os.environ, **extra)
    home = _cyrius_home(pin(tree))
    if home:
        env["CYRIUS_HOME"] = home
        env["PATH"] = os.path.join(home, "bin") + ":" + env["PATH"]
    if tmp:
        os.makedirs(tmp, exist_ok=True)
        env["TMPDIR"] = tmp
    return env


def work_dir(name, fresh=False):
    """A directory of the tools' own, under build/gate."""
    if not name or os.path.basename(name) != name or name in (".", ".."):
        raise ValueError(f"not a plain name: {name!r}")
    d = os.path.join(WORK, name)
    if fresh:
        shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d, exist_ok=True)
    return d


def mine(name):
    """`name` for this run alone, so that two runs of a tool do not share a directory. What an earlier run left when
    it was killed goes."""
    os.makedirs(WORK, exist_ok=True)
    for d in os.listdir(WORK):
        left = re.fullmatch(r"[a-z]+-run(\d+)(-\d+)?", d)
        if left and not os.path.exists(f"/proc/{left[1]}"):
            shutil.rmtree(os.path.join(WORK, d), ignore_errors=True)
    return f"{name}-run{os.getpid()}"


def copy_tree(name, tree=ROOT):
    """A copy of `tree` to build in. Two builds cannot share one: each rewrites `lib/` and `cyrius.lock`, even with
    `--no-deps`. So does one in the checkout while it is being copied, and then the copy is made again."""
    top = os.path.abspath(tree)

    def skip(where, names):
        return [n for n in names if n in _NOT_COPIED] if os.path.abspath(where) == top else []

    for again in range(5, -1, -1):
        d = work_dir(name, fresh=True)
        try:
            shutil.copytree(tree, d, symlinks=True, ignore=skip, dirs_exist_ok=True)
            break
        except shutil.Error:
            if not again:
                raise
            time.sleep(1)
    os.makedirs(os.path.join(d, "build"), exist_ok=True)
    return d


def nice(cmd):
    """`cmd`, giving way to whatever else the machine is doing."""
    return ["nice", "-n", "10"] + cmd


def build(tree, src, out):
    """Compile `src` in `tree`. Returns "" or what the compiler said."""
    env = toolchain_env(tree, tmp=os.path.join(tree, "build", "tmp"), CYRIUS_DCE="1")
    p = subprocess.run(nice(["cyrius", "build", src, out]), cwd=tree, env=env, text=True, errors="replace",
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if p.returncode == 0:
        return ""
    said = [x for x in p.stdout.splitlines() if "error" in x or "undefined" in x]
    return "\n".join(said[:12]) or p.stdout[-800:]


_TALLY = re.compile(r"(\d+) passed, (\d+) failed")


def run_suite(binary, tree, env, timeout, prefix=(), first_failure=False):
    """Run one compiled suite. Returns (passed, failed, exit code, output); a suite past `timeout` exits 124. With
    `first_failure`, it is stopped at the first assertion that fails, as its verdict is in by then.

    What the suite started goes when it ends: a program it left running would hold its output open."""
    said, code, end = b"", None, time.time() + timeout
    with subprocess.Popen(list(prefix) + [binary], cwd=tree, env=env, start_new_session=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as p:
        try:
            out = p.stdout.fileno()
            while code is None:
                if time.time() > end:
                    code = 124
                elif select.select([out], [], [], 0.2)[0]:
                    more = os.read(out, 1 << 16)
                    said += more
                    if first_failure and b"FAIL: " in said:
                        code = 1
                    elif not more:
                        code = p.wait(max(0.1, end - time.time()))
                elif p.poll() is not None:
                    code = p.returncode
        except subprocess.TimeoutExpired:
            code = 124
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    text = said.decode("utf-8", "replace")
    found = _TALLY.findall(text)
    if not found and code == 0:
        code = 1  # It ended without saying what it checked.
    return sum(int(a) for a, _ in found), sum(int(b) for _, b in found), code, text


def complaints(text, most=12):
    """The lines of a suite's output worth reading when it fails."""
    lines = text.splitlines()
    return [x for x in lines if "FAIL" in x][:most] or lines[-6:]
