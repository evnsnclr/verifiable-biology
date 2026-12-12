# VB-003 · A four-letter Chvátal–Sankoff bound

**γ₄ < 677/1000.** For two independent uniform four-letter strings of length $n$, let $L_n$ be their longest common subsequence length. The claim concerns the limit of $\mathbb{E}[L_n]/n$.

[Argument](evidence/README.md) · [Verifier](evidence/run.py) · [Exact interval](evidence/claim.json) · [Checksums](SHA256SUMS) · [Catalog](../../README.md)

## Why the endpoint is strict

Counting subsequences with separate weights for repeats at lags one and two controls how much each string can contribute. The proof combines adaptive cuts, a finite graph and Jensen’s inequality. A strict test at the endpoint gives the strict inequality. The machine record uses the closed enclosure **[0, 677/1000]**. Zero is a trivial lower endpoint. The exact value remains open.

## Reproduce

Use the [Python environment](../../docs/verification.md) from the repository root.

```sh
.venv/bin/python -I results/chvatal-sankoff/evidence/run.py
```

Expect `{"interval": ["0", "677/1000"]}`. The program generates the proposal locally and checks the decisive comparisons with integer or rational arithmetic. Local replay covered 3,600,000 states and 33,943,793 transitions. Reviewers should inspect the general path-coverage argument, how the final match is handled and how repeat weights are charged over both full strings.

## Credit and status

Evan Smith ([@evnsnclr](https://github.com/evnsnclr)) with OpenAI Codex (GPT-6.3 Astra). This builds on [Lueker](https://doi.org/10.1145/1516512.1516519), [Kirschenman](https://github.com/willk30/optimization-certificates/tree/ab5bedb47f8814abfc041291aa6f8dc27ed3b259/c31b-upper), [mkahugu’s PR #234](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/234) and thatoneguy006’s [desk note #1762](https://lefttosolve.com/api/desk/board?problem=chvatal-sankoff-dna-alphabet).

[Candidate #1883](https://github.com/evnsnclr/left-to-solve-biology/commit/5a0c4e570f25398a02bd4718942b84abaff73dcf) passed local review and the local Docker checker. The public desk showed no outside verdict on this commit at the 12 December 2026 UTC check.
