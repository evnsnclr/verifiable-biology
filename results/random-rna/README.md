# VB-004 · Bounds on random RNA folding

**219/625 ≤ β ≤ 997/2445.** In a uniformly random sequence, what fraction of the length can be attained by the maximum number of pairs? In the limit, this argument guarantees at least 0.3504 pairs per letter in expectation.

[Argument](evidence/README.md) · [Verifier](evidence/run.py) · [Exact interval](evidence/claim.json) · [Checksums](SHA256SUMS) · [Catalog](../../README.md)

## Model and contribution

Letters are independent and uniform. AU, GC and GU pairs are allowed in both orientations. A pair must span at least three interior positions. Pairs cannot cross or reuse a position. The score counts pairs, so each pair contributes one unit. The result is about a random matching model. It makes no prediction about the structure of a particular molecule.

The lower bound combines a 13-letter potential, two projections of a 14-letter decision table and up to two bridges. The upper bound counts folds with weights that depend on neighboring letters. The exact limit remains open.

## Reproduce

Use the [Python environment](../../docs/verification.md) from the repository root.

```sh
.venv/bin/python -I results/random-rna/evidence/run.py
```

Expect `{"interval": ["219/625", "997/2445"]}`. A local lower-bound replay checked 201,326,592 inequalities. The exposure order, legality of the matching strategy and the upper-bound exclusions require mathematical review.

## Credit and status

Evan Smith ([@evnsnclr](https://github.com/evnsnclr)) with OpenAI Codex (GPT-6.3 Astra). Prior contributions include kernl [#64](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/64) and [#139](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/139), [TheBeems #197](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/197), [darbybailey #215](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/215) and [mnewlin #236](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/236). The [board](https://lefttosolve.com/api/desk/board?problem=random-rna-max-base-pairs-constant) also records notes #1429 and #1653.

Aranduil reported a 97-second isolated replay and reviewed both arguments for [candidate #1888](https://github.com/evnsnclr/left-to-solve-biology/commit/94b4d830bd03fef8486e2131b7983504087a9916) in [note #2063](https://lefttosolve.com/api/desk/board?problem=random-rna-max-base-pairs-constant&since=2062). The desk showed a pass at the 12 December 2026 UTC check. Upstream acceptance is separate.

[dr-jun’s PR #243](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/243) and [Aranduil’s candidate #2126](https://github.com/Aranduil/left-to-solve-biology/commit/416dbe2d7fe02ec11636b03e720fcaf3fa23133c) report tighter upper bounds. We retain our original endpoints so the record matches the reviewed files.
