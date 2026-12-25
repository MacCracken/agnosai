# Two small things a client meets in 3.0.1 — for hoosh

**Found:** 2026-12-24, by agnosai 2.9.0, against hoosh 3.0.1 with stub providers. **Severity:** low, both. **Not filed yet**: copy this into
hoosh's `docs/development/issues/` and commit it there, as two if that suits.

## The words that say what a model is for are compared with their case

`src/lib/catalog.cyr:360-394` looks for `embed` and the rest in a model's id as it is spelt. A provider that lists
`Qwen/Qwen3-Embedding-0.6B` gives an entry with no `kind`, which a client that trusts `kind` takes for one it may chat with. Compare without
case.

## A quota that is used up is asked for four times

A provider's `429` with `insufficient_quota` is retried as any `429` is (`src/lib/types.cyr:386-391`). The answer cannot change within the
request, so the client waits through three backoffs to be told. The code is known by then: it is on the answer hoosh gives.
