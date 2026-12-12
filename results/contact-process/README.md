# VB-005 · A lower bound for the square-lattice contact process

**λc ≥ 1573/4000 = 0.39325.** In the nearest-neighbor process on the infinite square lattice, occupied sites become vacant at rate one. Each occupied neighbor contributes rate λ to the transition from vacant to occupied. The normalization is per neighbor. The exact critical rate remains open.

[Argument](evidence/README.md) · [Certificate and verifier](evidence/run.py) · [Second implementation](evidence/independent.py) · [Exact interval](evidence/claim.json) · [Checksums](SHA256SUMS) · [Catalog](../../README.md)

## What changed

[Cho’s invariant-measure method](https://arxiv.org/abs/2505.13609) gives linear constraints on finite sets. [tugayabdulla’s PR #235](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/235) reports 393/1000. This result raises that endpoint by **1/4000**.

We used the ten-cell shape family, support and starting weights from [that certificate](https://github.com/lefttosolve-bio/left-to-solve-biology/tree/d129ddce0643e96f0a15d75bf9f3bf37ff700432/evidence/contact-process-z2-critical-rate-lower-bound/tugayabdulla-5). The contribution is a new set of integer multipliers with tighter residual bounds from spanning forests and two-site stationarity. The proof assumes a positive invariant density and derives incompatible bounds on the same sum. Stationarity and positivity give a nonpositive upper bound. Exact arithmetic gives a positive lower bound of **896666596375180/4047329**.

## Reproduce

Run both implementations from the repository root with Python 3.12. They use only the standard library and the embedded numerical witness.

```sh
python3.12 -I results/contact-process/evidence/run.py
python3.12 -I results/contact-process/evidence/independent.py results/contact-process/evidence/run.py
```

The first returns `{"interval": ["1573/4000", "2"]}`. The second reads the witness without executing the first program, constructs the shapes using bitboards and recomputes the residual in a vacancy basis. Both should give 147,966 shapes, 28,228 nonzero equality weights, 112,492 positivity rows and the same positive margin. The independent residual has 139,176 nonzero coefficients.

The upper endpoint 2 comes from the one-dimensional comparison with [Holley and Liggett](https://doi.org/10.1214/aop/1176995567). Only the lower bound is claimed as a contribution.

## Credit and review

Evan Smith ([@evnsnclr](https://github.com/evnsnclr)) with OpenAI Codex. The [local Linux sandbox replay](evidence/runner.txt) passed in 10 seconds. Both implementations ran locally on the same witness. See the [second check](evidence/second-check.txt). A separate local review checked the signs, symmetries, generator and cylinder inequalities. As a negative control, changing the rate to 787/2000 with the same witness fails the strict margin test.

This is a mathematical preprint. The checks are local. No external sign-off, upstream acceptance or worldwide priority is claimed. [Related submissions](https://github.com/lefttosolve-bio/left-to-solve-biology/pulls?q=is%3Apr+contact-process-z2-critical-rate-lower-bound)
