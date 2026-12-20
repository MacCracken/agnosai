#!/usr/bin/env python3
"""Compile the test suites side by side, then run them one at a time.

    scripts/suites.py                       every suite
    scripts/suites.py sandbox orch_caps     those whose name has one of these in it
    scripts/suites.py --repeat 20 orch_caps
    scripts/suites.py --busy                each suite sharing two CPUs with 32 spinning processes

`cyrius test` gives the same verdict and is what CI runs; it compiles one suite at a time, and compiling is most of the
time. This compiles in copies of the tree, as two builds cannot share one. The suites themselves never run side by
side: they bind fixed ports and time what they do.

`--busy` is how a test that fails only on a loaded machine is found on one that is not. The suite and the spinners are
pinned to the same two CPUs, and the rest of the machine is left alone. The numbers were chosen against four tests that
had failed for load in earlier releases (2.8.1): 32 spinners on two CPUs fail all four, each at least once in five runs.
Eight on one CPU failed none, and one CPU however loaded misses a race between threads, as it runs them in order.

A failing suite is named with what it printed. Exits 1 if any failed.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import gate_common as gate


def compile_all(suites, jobs):
    """Compile `suites` in `jobs` copies of the tree. Returns (where the binaries are, {suite: compiler output})."""
    run = gate.mine("suites")
    out = gate.work_dir(run, fresh=True)

    def share(i):
        bad = {}
        mine = suites[i::jobs]
        if not mine:
            return bad
        tree = gate.copy_tree(f"{run}-{i}")
        for s in mine:
            said = gate.build(tree, f"tests/{s}.tcyr", f"build/{s}")
            if said:
                bad[s] = said
            else:
                shutil.move(os.path.join(tree, "build", s), os.path.join(out, s))
        shutil.rmtree(tree, ignore_errors=True)
        return bad

    failed = {}
    with ThreadPoolExecutor(jobs) as pool:
        for bad in pool.map(share, range(jobs)):
            failed.update(bad)
    return out, failed


class Busy:
    """Spinning processes on two CPUs, and the prefix that puts a suite there with them."""

    def __init__(self, spinners):
        self.cpus = ",".join(str(c) for c in sorted(os.sched_getaffinity(0))[-2:])
        self.count = spinners
        self.procs = []

    def __enter__(self):
        for _ in range(self.count):
            self.procs.append(subprocess.Popen(gate.nice(["taskset", "-c", self.cpus, sys.executable, "-c",
                                                          "while True: pass"])))
        return gate.nice(["taskset", "-c", self.cpus])

    def __exit__(self, *_):
        for p in self.procs:
            p.kill()
            p.wait()


class Quiet:
    """No load, and no prefix."""

    def __enter__(self):
        return []

    def __exit__(self, *_):
        pass


def main():
    ap = argparse.ArgumentParser(description="Compile the test suites side by side, then run them one at a time.")
    ap.add_argument("names", nargs="*", help="run only suites whose name contains one of these")
    ap.add_argument("--jobs", type=int, default=max(1, min(6, (os.cpu_count() or 2) // 2)), help="compiles at once")
    ap.add_argument("--repeat", type=int, default=1, help="run each suite this many times")
    ap.add_argument("--busy", type=int, nargs="?", const=32, default=0, metavar="SPINNERS",
                    help="share two CPUs with this many spinning processes (32)")
    ap.add_argument("--timeout", type=int, default=300, help="seconds a suite may take (300)")
    ap.add_argument("--times", action="store_true", help="print how long each suite took, slowest first")
    a = ap.parse_args()

    suites = sorted(f[:-5] for f in os.listdir(os.path.join(gate.ROOT, "tests")) if f.endswith(".tcyr"))
    if a.names:
        suites = [s for s in suites if any(n in s for n in a.names)]
    if not suites:
        print("no suite has that name")
        return 1

    began = time.time()
    out, broken = compile_all(suites, max(1, min(a.jobs, len(suites))))
    print(f"compiled {len(suites) - len(broken)} of {len(suites)} in {time.time() - began:.0f} s", flush=True)
    for s, said in sorted(broken.items()):
        print(f"FAIL {s}: does not compile\n   " + said.replace("\n", "\n   "), flush=True)

    env = gate.toolchain_env(tmp=os.path.join(out, "tmp"), CYRIUS_DCE="1")
    asserted, bad, took = 0, set(broken), {}
    with (Busy(a.busy) if a.busy else Quiet()) as prefix:
        for s in suites:
            if s in broken:
                continue
            wrong = []
            for _ in range(a.repeat):
                t0 = time.time()
                passed, failed, code, text = gate.run_suite(os.path.join(out, s), gate.ROOT, env, a.timeout, prefix)
                took[s] = max(took.get(s, 0), time.time() - t0)
                if code or failed:
                    wrong.append((code, passed, failed, gate.complaints(text)))
            asserted += passed
            if wrong:
                bad.add(s)
                code, passed, failed, said = wrong[0]
                times = f", {len(wrong)} of {a.repeat} runs" if a.repeat > 1 else ""
                print(f"FAIL {s}: exit {code}, {passed} passed, {failed} failed{times}\n   " + "\n   ".join(said),
                      flush=True)
    if a.times:
        for s in sorted(took, key=took.get, reverse=True):
            print(f"{took[s]:8.1f} s  {s}")
    shutil.rmtree(out, ignore_errors=True)
    print(f"{len(suites)} suites, {asserted} assertions passed, {len(bad)} suites failed"
          f"{': ' + ', '.join(sorted(bad)) if bad else ''}, {time.time() - began:.0f} s")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
