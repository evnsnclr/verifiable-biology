# Verifiable Biology

**Proofs, bounds, and reproducible discoveries in biology.**

Curated by [Evan Smith](https://github.com/evnsnclr) with OpenAI tools. Each entry credits the people, prior work and tools behind that result.

[Search the collection](https://evnsnclr.github.io/verifiable-biology/) · [Full catalog](CONTENTS.md) · [Verification](docs/verification.md) · [History](HISTORY.md) · [Cite](CITATION.cff) · [Releases](https://github.com/evnsnclr/verifiable-biology/releases)

## Results

| ID | Question | Result | Verification | Review |
| --- | --- | --- | --- | --- |
| VB-001 | [Quaternary edit codes](results/dna-edit/) | E₄(6,4) = 30 | [Exhaustive C++ search](results/dna-edit/evidence/note.md) | Manual review requested |
| VB-002 | [Smoluchowski coagulation](results/smoluchowski/) | At most one profile at fixed mass for K(y,z) = (yz)¹⁄⁴ | [Lean 4 kernel replay](results/smoluchowski/evidence/Direct.lean) | Statement and proof awaiting review |
| VB-003 | [Chvátal–Sankoff constant](results/chvatal-sankoff/) | γ₄ < 677/1000 | [Integer graph certificate](results/chvatal-sankoff/evidence/README.md) | Outside review pending |
| VB-004 | [Random RNA folding](results/random-rna/) | 219/625 ≤ β ≤ 997/2445 | [Two integer certificates](results/random-rna/evidence/README.md) | Outside check by Aranduil |
| VB-005 | [Square-lattice contact process](results/contact-process/) | λc ≥ 1573/4000 = 0.39325 | [Exact integer dual](results/contact-process/evidence/README.md) | Local checks only |
| VB-006 | [Eden growth on the square lattice](results/eden-lower/) | μ(e₁) ≥ 205286873/625000000 = 0.3284589968 | [Exact transfer inequalities](results/eden-lower/evidence/README.md) | Local checks only |

The results above concern mathematical models. A proof can settle a stated theorem while the connection to a broader biological question remains open. The review column describes the linked version. See the [dated records](CONTENTS.md) for details.

## Reproduce a result

Open a question to find the exact assumptions, proof, commands and expected output. Run `python3 -I scripts/catalog.py --check` with Python 3.11+ to check the catalog and file hashes. The [verification guide](docs/verification.md) explains which claims require a full replay or a mathematical argument.

## Cite, contribute or correct

Include the VB identifier, title, [release](https://github.com/evnsnclr/verifiable-biology/releases) or commit, and the contributors named in the result. The [citation file](CITATION.cff) covers the collection. Please [report earlier work or a correction](https://github.com/evnsnclr/verifiable-biology/issues) with a source or a reproducible example. [Contribution guide](CONTRIBUTING.md) · [Inspiration](https://github.com/1337isnot1337/solved-conjectures)
