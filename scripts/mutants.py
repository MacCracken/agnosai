#!/usr/bin/env python3
"""Break the code on purpose, one small change at a time, and see that a test notices.

    scripts/mutants.py tests/mutants/task_hints.toml
    scripts/mutants.py tests/mutants/task_hints.toml route: score:     only those named like this

A list is TOML, one table a mutant:

    [[mutant]]
    name = "route: refusal ignored"
    file = "src/server/routes/crews.cyr"
    suites = ["server_task_hints"]
    old = '''    if (_agnosai_task_req_hints_a(a, t, v) == 0) { return 0; }'''
    new = '''    _agnosai_task_req_hints_a(a, t, v);'''

`old` has to be in the file exactly once. Each mutant is made in a copy of the tree, never in the checkout, and its
suites are compiled and run there. A suite that fails, crashes or outlasts `--timeout` kills it, and is stopped at the
first assertion that does. One that no suite notices SURVIVED, and is a test to write.

The suites are run once unchanged first: one that fails by itself would kill every mutant. Exits 1 on a survivor, on a
mutant that does not compile, and on one whose `old` is no longer there.
"""
import argparse
import collections
import os
import queue
import shutil
import sys
import threading
import tomllib
from concurrent.futures import ThreadPoolExecutor

import gate_common as gate


def read_list(path, only):
    with open(path, "rb") as f:
        mutants = tomllib.load(f)["mutant"]
    if only:
        mutants = [m for m in mutants if any(o in m["name"] for o in only)]
    seen, bad = set(), []
    for m in mutants:
        if m["name"] in seen:
            bad.append(f"{m['name']}: two mutants have this name")
        seen.add(m["name"])
        with open(os.path.join(gate.ROOT, m["file"]), encoding="utf-8") as f:
            n = f.read().count(m["old"])
        if n != 1:
            bad.append(f"{m['name']}: `old` is in {m['file']} {n} times, not once")
        bad += [f"{m['name']}: no suite {s}" for s in m["suites"]
                if not os.path.exists(os.path.join(gate.ROOT, "tests", s + ".tcyr"))]
    return mutants, bad


class Runner:
    def __init__(self, timeout, wide):
        self.timeout = timeout
        self.wide = wide
        # A suite binds fixed ports and writes fixed files, so two copies of one never run at once.
        self.turn = collections.defaultdict(threading.Lock)

    def try_suite(self, tree, suite):
        """"" when the suite passes in `tree`, else how it did not."""
        said = gate.build(tree, f"tests/{suite}.tcyr", "build/suite")
        if said:
            return "does not compile: " + said
        env = gate.toolchain_env(tree, tmp=os.path.join(tree, "build", "tmp"), CYRIUS_DCE="1")
        with self.turn[suite]:
            _, failed, code, text = gate.run_suite(os.path.join(tree, "build", "suite"), tree, env, self.timeout,
                                                   gate.nice([]), first_failure=True)
        if code == 124:
            return f"{suite}: still running after {self.timeout} s"
        if code or failed:
            return f"{suite}: " + (gate.complaints(text, 1) or ["exit %d" % code])[0].strip()[:90]
        return ""

    def mutate(self, tree, m):
        said = self._mutate(tree, m)
        print(f"{m['name']:{self.wide}}  {said or 'SURVIVED'}", flush=True)
        return said

    def _mutate(self, tree, m):
        path = os.path.join(tree, m["file"])
        with open(path, encoding="utf-8") as f:
            whole = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(whole.replace(m["old"], m["new"]))
        try:
            for s in m["suites"]:
                said = self.try_suite(tree, s)
                if said:
                    return said
            return ""
        finally:
            with open(path, "w", encoding="utf-8") as f:
                f.write(whole)


def in_copies(trees, work, items):
    """`work(tree, item)` for each of `items`, as many at once as there are `trees`. Returns the answers in order."""
    free = queue.Queue()
    for t in trees:
        free.put(t)

    def one(item):
        tree = free.get()
        try:
            return work(tree, item)
        finally:
            free.put(tree)

    with ThreadPoolExecutor(len(trees)) as pool:
        return list(pool.map(one, items))


def judge(run, mutants, trees):
    """{name: what killed it, or ""}, or None when a suite fails with nothing changed."""
    suites = sorted({s for m in mutants for s in m["suites"]})
    sick = [(s, said) for s, said in zip(suites, in_copies(trees, run.try_suite, suites)) if said]
    if sick:
        print("these fail with nothing changed, so they cannot judge a mutant:")
        print("\n".join(f"  {s}: {said}" for s, said in sick))
        return None
    return dict(zip([m["name"] for m in mutants], in_copies(trees, run.mutate, mutants)))


def main():
    ap = argparse.ArgumentParser(description="Break the code on purpose and see that a test notices.")
    ap.add_argument("list", help="a TOML list of mutants")
    ap.add_argument("only", nargs="*", help="run only mutants whose name contains one of these")
    ap.add_argument("--jobs", type=int, default=max(1, min(5, (os.cpu_count() or 2) // 2)), help="mutants at once")
    ap.add_argument("--timeout", type=int, default=90, help="seconds before a suite counts as hung, so killed (90)")
    a = ap.parse_args()

    mutants, bad = read_list(a.list, a.only)
    if bad or not mutants:
        print("\n".join(bad) or "no mutant has that name")
        return 1

    run = Runner(a.timeout, max(len(m["name"]) for m in mutants))
    name = gate.mine("mutants")
    trees = [gate.copy_tree(f"{name}-{i}") for i in range(min(a.jobs, len(mutants)))]
    try:
        out = judge(run, mutants, trees)
    finally:
        for t in trees:
            shutil.rmtree(t, ignore_errors=True)
    if out is None:
        return 1

    survived = [m["name"] for m in mutants if not out[m["name"]]]
    broken = [m["name"] for m in mutants if out[m["name"]].startswith("does not compile")]
    print(f"{len(mutants) - len(survived) - len(broken)} of {len(mutants)} killed"
          + (f"; SURVIVED: {', '.join(survived)}" if survived else "")
          + (f"; do not compile: {', '.join(broken)}" if broken else ""))
    return 1 if survived or broken else 0


if __name__ == "__main__":
    sys.exit(main())
