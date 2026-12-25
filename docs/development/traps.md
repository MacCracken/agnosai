# Traps

> What has cost this project real hours and could again. Each is numbered, as comments in `src/` and `tests/` cite some by number ("standing
> rule 5"), so a number is never used for something else. The full accounts were in `state.md` until 2.9.0:
> `git show 2.8.7:docs/development/state.md`. Each that is about a tool was tried again on cyrius 6.7.24.

1. **Walk `src/` with `find src -name '*.cyr'`.** `src/*.cyr` matches only the files at its root, so a check written that way passes over
   nearly everything.
2. **A green `cyrius lib sync` is not proof that `lib/` is the pin's.** A dependency's own pin can hold a standard-library module back, and
   the next build puts the old one back. `cyrius deps --verify` cannot see it, as the lock is written from what is on disk. The snapshot
   comparison in `scripts/check-clean.sh` is the check that does.
3. **A dependency that is also in the standard library moves with the pin.** `cyrius deps` copies each bundle into `lib/`, the last one wins,
   and an old tag overwrites a newer module.
4. **A repeated parameter name compiles.** Put an allocator `a` in front of a function whose first parameter is `a`, and every `load64(a + …)`
   reads the allocator. It crashes with no assertion printed.
5. **`map_keys` allocates on the heap that never frees**, and has no `_a` form. Walk a map with `_agnosai_map_slots`, `_slot_live`, `_slot_key`
   and `_slot_val` (`src/core/json.cyr`).
6. **Every call binds to the last definition of a name, wherever it was read**, a dependency's own calls too, so a struct's size can
   change under it. The compiler warns, and goes on. `scripts/check-symbols.sh` is what fails.
7. **Measure before claiming, and break the code to see that the test fails.** `scripts/mutants.py` does the second.
8. **When no assertion can be made to fail, look at the code's shape.** A function that reads the environment cannot be tested by a process that
   cannot set it. Take the input as a parameter, or start the suite again with the environment it needs.
9. **`callptr` does not check how many arguments a function takes.** Change the signature behind a function pointer and the old functions
   compile, and read the wrong word. Look for each of them by name.
10. **When a gate's number moves and nothing in the diff explains it, suspect the gate.** Work the number out a second way.
11. **Read what a mutant's file says before believing its failure**, and break what the test calls, not what production calls.
12. **A call in return position could free its caller's frame first** when it had exactly six arguments and a pointer into that frame. Fixed in
    cyrius 6.5.14. The lesson stays: when a buffer "cannot" be a local, count the arguments.
13. **sigil's crypto once shared its scratch between threads**, and 888 of 400,000 forged signatures passed. sigil 3.14.0 has no lanes left.
    What agnosai still does about it is in `src/server/auth.cyr`.
14. **Bare `cyrius bench` finds the files at the top of `benches/` and `tests/`**, not in folders below them.
15. **`cyrius fmt`, `lint` and `doc` need a file.** With none they print their usage and exit 1, having looked at nothing. `cyrius fmt <file>`
    rewrites it; `--check` is what a gate wants.
16. **`cyrius vet` checks what the build trusts, not the code.** An undefined symbol is found by `cyrius build`.

## Known, and left as it is

- **A private key is in the history**, `probe_key_tmp.pem` in `bb76e67`. It was made for a probe and never opened anything. It was deleted on
  2026-08-10, and the user decided not to rewrite `main`. No key belongs in the repository, and `.gitignore` refuses one: the key that signs the
  Agent Card (`AGNOSAI_A2A_SIGNING_KEY`) is the operator's, by its path.
