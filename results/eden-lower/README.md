# VB-006 · A lower bound for axial Eden growth

**μ(e₁) ≥ 205286873/625000000 = 0.3284589968.** Assign independent rate-one exponential passage times to the undirected nearest-neighbor edges of the square lattice. The axial time constant is the limiting minimum passage time from the origin to $(n,0)$ divided by $n$.

[Argument](evidence/README.md) · [Verifier changes](evidence/reconstruct.py) · [Exact interval](evidence/claim.json) · [Checksums](SHA256SUMS) · [Catalog](../../README.md)

## What changed

The proof follows a shortest path through a succession of 17-step windows. When a site has four contacts with the path, the time between the two middle contacts can constrain two possible shortcuts. The argument identifies windows where the two constraints can be charged jointly. It also accounts for sites that appear outside the current window but lie elsewhere on the path.

The transfer argument yields

$$
\mu(e_1)\ \ge\ \frac{\log(269/100)}{1506339/500000}\ >\ \frac{205286873}{625000000}.
$$

The rational endpoint exceeds the unrounded lower expression in [TheBeems’ PR #208](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/208), $\log(269/100)/(30127/10000)$, by more than 0.0000023985281. The program proves the comparison with rational bounds on the logarithm. The upper endpoint 0.503 is inherited from Alm and Parviainen, as reported by [Alm and Deijfen](https://arxiv.org/abs/1412.5924). This entry concerns only the lower bound.

## Reconstruct and replay

We supply our changes to the [pinned verifier from PR #208](https://github.com/TheBeems/left-to-solve-biology/blob/a2526d6ba8cb87467777a4fb0f4997a08d175a20/evidence/eden-fpp-time-constant-z2/TheBeems-1/run.py). Prepare the [Python environment](../../docs/verification.md). From the repository root, download the original file once and reconstruct the tested program in a fresh directory.

```sh
mkdir -p build/eden
curl -fL -o build/eden/original.py https://raw.githubusercontent.com/TheBeems/left-to-solve-biology/a2526d6ba8cb87467777a4fb0f4997a08d175a20/evidence/eden-fpp-time-constant-z2/TheBeems-1/run.py
python3 -I results/eden-lower/evidence/reconstruct.py build/eden/original.py build/eden/run.py
```

The reconstruction checks the SHA-256 of its input and output. It refuses an unexpected base or an existing destination. The tested output digest is `298bf6e41b3bd2883e434922128b23a020fb386b5a8989e2e1aa449008f09837`. Inspect the reconstructed source, then run offline with Python 3.12 and NumPy 2.2.6. Keep assertions enabled.

```sh
.venv/bin/python -I results/eden-lower/evidence/debits.py build/eden/run.py
.venv/bin/python -I results/eden-lower/evidence/turn_brackets.py build/eden/run.py
.venv/bin/python -I build/eden/run.py
```

The two supporting checks compare 23,403 local rows against full paths and 1,007 turn profiles against exact scalar products. The full transfer checks 139,400,034 strict inequalities over 23,233,339 windows modulo reflection. Floating point proposes a vector. The decisive row comparisons use integer arithmetic. Expect `{"interval": ["205286873/625000000", "0.503"]}`. Allow several minutes and a few gigabytes of memory.

## Credit and review

Evan Smith ([@evnsnclr](https://github.com/evnsnclr)) with OpenAI Codex. The transfer, moment formulas and certificate machinery build on [TheBeems #208](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/208), [retiredrats #179](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/179) and the earlier work they cite. The contribution is the four-contact middle-gap argument and its verified parameters.

The [local Linux sandbox](evidence/runner.txt) completed in 206 seconds. A [fresh replay](evidence/replay.txt) of the reconstructed code gave minimum integer slack 71,935,907. Review of the geometry and the limiting argument remains important. No external sign-off, upstream acceptance or worldwide priority is claimed. [Related submissions](https://github.com/lefttosolve-bio/left-to-solve-biology/pulls?q=is%3Apr+eden-fpp-time-constant-z2)
