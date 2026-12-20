#!/usr/bin/env python3
"""Time the benchmarks on a machine that is also doing other things.

    scripts/bench.py compare 2.8.0                          every row, that tag against this tree
    scripts/bench.py compare 2.8.0 rest_crews --rounds 24   one file
    scripts/bench.py record                                 this version's rows, into bench-history.csv

`compare` answers "did this get slower". It builds both, runs them in turn, and sets the best reading of each side by
side, with the medians beside them. Believe a row once the two agree. Three rounds are too few: at 2.8.0 they read a
crew +5% to +12%, and 24 rounds of the same two programs read it +1% to +2%.

`record` keeps the history. It runs a file at a time, and keeps a file only if its rows are, at the median, no more than
8% slower than the last release's: every row of a file that slow says the machine was busy, not that the code was.
Faster is kept, as the last release may have been the one recorded busy. A file this release did slow down will not be
kept: name its changed rows with `--changed`, and they are left out of the judging.

Both start a run only while the CPUs are under `--under` percent busy, and save after every one, so stopping loses
nothing: the same command goes on from there. A long one should outlive the terminal:

    setsid nohup scripts/bench.py record > build/gate/record.log 2>&1 &
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time

import gate_common as gate

HISTORY = os.path.join(gate.ROOT, "bench-history.csv")
_NS = {"ns": 1, "us": 1e3, "ms": 1e6, "s": 1e9}
_NUM = r"([0-9.]+)(ns|us|ms|s)"
# "  ucb1_select_50arms: 1.154us avg (min=1.154us max=1.154us) [20000 iters]", from lib/bench.cyr's `bench_report`
_ROW = re.compile(rf"^\s+([A-Za-z_]\w*): {_NUM} avg(?: \(min={_NUM})?", re.M)


def rows(text):
    """{row: (average, best)} in ns, from what a benchmark printed."""
    out = {}
    for m in _ROW.finditer(text):
        avg = float(m[2]) * _NS[m[3]]
        out[m[1]] = (avg, float(m[4]) * _NS[m[5]] if m[4] else avg)
    return out


def bench_files(names):
    files = sorted(f[:-len(".bcyr")] for f in os.listdir(os.path.join(gate.ROOT, "benches")) if f.endswith(".bcyr"))
    unknown = [n for n in names if n not in files]
    if unknown:
        sys.exit(f"no benches/{unknown[0]}.bcyr; there are: {', '.join(files)}")
    return [f for f in files if not names or f in names]


def _cpu():
    with open("/proc/stat", encoding="ascii") as f:
        v = [int(x) for x in f.readline().split()[1:9]]
    return sum(v), v[3] + v[4]


def wait_for_quiet(under, until):
    """Return once the CPUs have been under `under` percent busy for two seconds, or 0 past `until`."""
    told = time.time()
    while time.time() < until:
        a = _cpu()
        time.sleep(2)
        b = _cpu()
        busy = 100 * (1 - (b[1] - a[1]) / max(1, b[0] - a[0]))
        if busy < under:
            return 1
        if time.time() - told > 600:
            told = time.time()
            print(f"{time.strftime('%H:%M')} waiting: the CPUs are {busy:.0f}% busy", flush=True)
    return 0


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save_json(path, what):
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(what, f)
    os.replace(path + ".new", path)


# --- compare ---------------------------------------------------------------------------------------------------------

def tree_of(ref):
    """The tree at `ref`, with its own `lib/`, kept for the next comparison with it."""
    sha = subprocess.run(["git", "rev-parse", "--verify", ref + "^{commit}"], cwd=gate.ROOT, text=True,
                         capture_output=True)
    if sha.returncode:
        sys.exit(f"git knows no {ref}")
    name = "base-" + sha.stdout.strip()[:12]
    d = os.path.join(gate.WORK, name)
    if os.path.exists(os.path.join(d, "ready")):
        return d
    d = gate.work_dir(name, fresh=True)
    with subprocess.Popen(["git", "archive", sha.stdout.strip()], cwd=gate.ROOT, stdout=subprocess.PIPE) as ar:
        subprocess.run(["tar", "xf", "-", "-C", d], stdin=ar.stdout, check=True)
    env = gate.toolchain_env(d, tmp=os.path.join(d, "build", "tmp"))
    for cmd in (["cyrius", "lib", "sync", "--full"], ["cyrius", "deps"]):
        p = subprocess.run(gate.nice(cmd), cwd=d, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode:
            sys.exit(f"{' '.join(cmd)} failed for {ref}:\n{p.stdout[-1500:]}")
    open(os.path.join(d, "ready"), "w", encoding="ascii").close()
    return d


def build_bench(tree, name, out):
    """Compile a benchmark to keep. `cyrius bench` prepends the harness and `cyrius build` does not, so it is named."""
    src = os.path.join(tree, "build", f"bench_{name}.cyr")
    os.makedirs(os.path.dirname(src), exist_ok=True)
    with open(os.path.join(tree, "benches", name + ".bcyr"), encoding="utf-8") as f, \
            open(src, "w", encoding="utf-8") as g:
        g.write('include "lib/bench.cyr"\n' + f.read())
    said = gate.build(tree, src, out)
    if said:
        sys.exit(f"{name} does not compile in {tree}:\n{said}")


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def compare(a):
    files = bench_files(a.files)
    old = tree_of(a.ref)
    files = [f for f in files if os.path.exists(os.path.join(old, "benches", f + ".bcyr"))]
    out = gate.work_dir("compare")
    new = gate.copy_tree(gate.mine("compare"))
    sides = {}
    for f in files:
        for side, tree in (("old", old), ("new", new)):
            sides[f, side] = (os.path.join(out, f"{f}-{side}"), tree)
            build_bench(tree, f, sides[f, side][0])
    save = os.path.join(out, "readings.json")
    # Readings are of two programs: a change to either starts that file again.
    kept = load_json(save, {})
    for f in files:
        key = digest(sides[f, "old"][0]) + digest(sides[f, "new"][0])
        if kept.get(f, {}).get("key") != key:
            kept[f] = {"key": key, "rounds": 0, "rows": {}}
    until = time.time() + a.hours * 3600
    env = gate.toolchain_env()
    while time.time() < until:
        todo = [f for f in files if kept[f]["rounds"] < a.rounds]
        if not todo or not wait_for_quiet(a.under, until):
            break
        f = min(todo, key=lambda x: kept[x]["rounds"])
        order = ("old", "new") if kept[f]["rounds"] % 2 == 0 else ("new", "old")
        for side in order:
            binary, tree = sides[f, side]
            said = subprocess.run([binary], cwd=tree, env=env, text=True, errors="replace", stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL).stdout
            for k, (_, best) in rows(said).items():
                kept[f]["rows"].setdefault(k, {"old": [], "new": []})[side].append(best)
        kept[f]["rounds"] += 1
        save_json(save, kept)
    shutil.rmtree(new, ignore_errors=True)
    return report(a, files, kept)


def report(a, files, kept):
    pattern, best_moves, short = re.compile(a.rows), [], 0
    for f in files:
        print(f"{f}: {kept[f]['rounds']} of {a.rounds} rounds")
        short += kept[f]["rounds"] < a.rounds
        for k, v in kept[f]["rows"].items():
            if not pattern.search(k):
                continue
            o, n = sorted(v["old"]), sorted(v["new"])
            if not (o and n):
                print(f"   {'gone' if o else 'new':>7}           {k}: {(o or n)[0]:.0f} ns")
            elif o[0] > 0:
                best, mid = n[0] / o[0] - 1, statistics.median(n) / max(1e-9, statistics.median(o)) - 1
                best_moves.append(best)
                print(f"   {best:+7.1%} {mid:+7.1%}   {k}: {o[0]:.0f} -> {n[0]:.0f} ns")
    if best_moves:
        print(f"{len(best_moves)} rows; by the best reading, then by the median one. "
              f"Median move {statistics.median(best_moves):+.1%}")
    return 1 if short else 0


# --- record ----------------------------------------------------------------------------------------------------------

def last_release(version):
    """The version before this one that has rows, and {row: ns}."""
    seen = {}
    with open(HISTORY, encoding="utf-8") as f:
        for line in f.read().splitlines()[1:]:
            _, v, k, ns = line.split(",")
            if v != version:
                seen.setdefault(v, {})[k] = float(ns)
                newest = v
    return newest, seen[newest]


def busy_reading(got, before, changed):
    """What says a file was read on a busy machine, or ""."""
    moves = [got[k][0] / before[k] - 1 for k in got
             if before.get(k, 0) >= 20 and not (changed and changed.search(k))]
    if not moves:
        return ""
    mid, far = statistics.median(moves), sum(m > .25 for m in moves)
    if mid > .08 or far > max(1, len(moves) // 12):
        return f"median {mid:+.1%}, {far} of {len(moves)} rows over 25% slower"
    return ""


def record(a):
    with open(os.path.join(gate.ROOT, "VERSION"), encoding="ascii") as f:
        version = f.read().strip()
    against, before = last_release(version)
    files = bench_files([])
    save = os.path.join(gate.work_dir("record"), version + ".json")
    kept = load_json(save, {})
    changed = re.compile(a.changed) if a.changed else None
    until = time.time() + a.hours * 3600
    print(f"recording {version}, judged against {against}; {len(kept)} of {len(files)} files are in", flush=True)
    while time.time() < until and len(kept) < len(files):
        for f in [x for x in files if x not in kept]:
            if not wait_for_quiet(a.under, until):
                break
            p = subprocess.run(["cyrius", "bench", f"benches/{f}.bcyr"], cwd=gate.ROOT, env=gate.toolchain_env(),
                               text=True, errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            got = rows(p.stdout)
            if p.returncode or not got:
                sys.exit(f"{f} did not run:\n{p.stdout[-1500:]}")
            why = busy_reading(got, before, changed)
            print(f"{time.strftime('%H:%M')} {'again' if why else 'kept '} {f}: {len(got)} rows" +
                  (f", {why}" if why else ""), flush=True)
            if not why:
                kept[f] = got
                save_json(save, kept)
    missing = [f for f in files if f not in kept]
    if missing:
        print(f"not written: {', '.join(missing)} not read yet. Run this again to go on from here")
        return 1
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    lines = [f"{stamp},{version},{k},{ns:.0f}\n" for f in files for k, (ns, _) in kept[f].items() if round(ns)]
    with open(HISTORY, "a", encoding="utf-8") as f:
        f.writelines(lines)
    os.remove(save)
    now = {k: v[0] for f in files for k, v in kept[f].items()}
    moves = [now[k] / before[k] - 1 for k in now if before.get(k)]
    print(f"{len(lines)} rows for {version} in bench-history.csv, median {statistics.median(moves):+.1%} on {against}")
    gone = sorted(set(before) - set(now))
    if gone:
        print(f"⚠ {against} had these and {version} does not: {', '.join(gone)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Time the benchmarks on a machine that is also doing other things.")
    sub = ap.add_subparsers(dest="what", required=True)
    c = sub.add_parser("compare", help="another commit against this tree, in turn")
    c.add_argument("ref", help="a tag or commit")
    c.add_argument("files", nargs="*", help="benches/ files, without the .bcyr (every one)")
    c.add_argument("--rounds", type=int, default=12, help="times each side is run (12)")
    c.add_argument("--rows", default="", help="print only rows matching this")
    c.set_defaults(run=compare)
    r = sub.add_parser("record", help="write this version's rows to bench-history.csv")
    r.add_argument("--changed", default="", help="rows this release moved on purpose, left out of the judging")
    r.set_defaults(run=record)
    for s in (c, r):
        s.add_argument("--under", type=float, default=22, help="start only when the CPUs are under this %% busy (22)")
        s.add_argument("--hours", type=float, default=12, help="give up after this long (12)")
    a = ap.parse_args()
    return a.run(a)


if __name__ == "__main__":
    sys.exit(main())
