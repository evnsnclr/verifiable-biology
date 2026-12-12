# How to check a result

[Results](../README.md) · [Full catalog](../CONTENTS.md) · [History](../HISTORY.md)

Start with the result page. It states what the symbols mean, where the proof starts, which steps the program checks, and what still needs scrutiny. The evidence is kept with the argument so you can work from one checkout.

## Check the files

From the repository root, using Python 3.11 or later, run

```sh
python3 -I scripts/catalog.py --check
```

This uses only the standard library. It compares each evidence file with its recorded SHA-256 digest, checks exact interval metadata, resolves local Markdown links and checks the generated indexes. The same check runs on GitHub. It does not execute proof code. For provenance, start from a trusted release or pinned commit. A manifest in a working copy can be edited along with the files.

## Verify a published download

From a full Git clone of the current catalog, check one entry in the [release ledger](../releases.json). Omit the tag to check every recorded release.

```sh
python3 -I scripts/release.py verify v1.2.0
```

This reads GitHub without signing in. It checks the tag's commit, publication time, asset digests, checksum file, ZIP contents and result IDs. It compares every archived file with the Git tree without extracting or executing the download. It requires network access and local copies of the recorded commits. The check detects differences from your copy of the ledger. It cannot establish who first proved a claim.

## Check the argument

| Evidence | What to verify | What still needs mathematical review |
| --- | --- | --- |
| Lean | Compile against the pinned dependencies, inspect the theorem type and axioms, and replay the declarations. | Whether the definitions and quantifiers match the intended problem. |
| Native search | Regenerate every branch and check the exclusions and termination conditions. | Completeness of the case split, symmetry reductions and correctness of the implementation. |
| Interval certificate | Rebuild the finite objects and compare exact outputs with the submitted endpoints. | The mathematical reduction, handling of rounding and passage from finite computations to a limiting result. |

Review unfamiliar code before running it. Use a disposable environment with no credentials, no network during computation, and explicit resource limits. For the NumPy certificates we used Python 3.12, NumPy 2.2.6 and one numerical library thread. To prepare an isolated Python environment on a machine with Python 3.12 installed, run

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install numpy==2.2.6
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
```

The individual result pages give the commands and expected outputs. Resource figures describe particular runs. A different platform can produce a different floating-point proposal. The verifier must check the final integer inequalities on that platform too.

## Read the review record

**Local** means the work was checked in the contributor’s environment. Separate AI runs under the same account are local checks. **Outside check** identifies another contributor who reviewed a specific artifact. **Upstream status** concerns the linked project’s own acceptance process. A pull request, a successful build, and an outside check each answer different questions. Journal peer review requires its own reference.

The [Left to Solve verification guide](https://lefttosolve.com/biology/verify) describes that project’s criteria. This collection is maintained independently.

## Cite or correct a claim

Cite the result identifier, title, version and permanent source link. Credit the original construction, method and data providers separately. When reporting a problem, include the version and a failing case, earlier source, or precise mathematical step. The [history](../HISTORY.md) preserves corrections and superseded claims.
