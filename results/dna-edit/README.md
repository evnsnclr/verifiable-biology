# VB-001 · Quaternary edit codes

**E₄(6,4) = 30.** How many length-six words can you choose from a four-symbol alphabet if every pair must be at least four edits apart? Each insertion, deletion and substitution costs one. No symmetry of the code is assumed.

[Proof with sources](evidence/note.md) · [Original submission](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/237) · [Checksums](SHA256SUMS) · [Catalog](../../README.md)

## What closes the gap

[Abraham Yeung’s construction](https://abrahamyeung.com/edit-codes/codes/edit4_n6_d4_size30.txt) supplies 30 words. The [earlier table](https://cosc.brocku.ca/~shoughten/quaternaryedit.html) credited an upper bound of 32 to Ashlock and Houghten. The contribution here is the unrestricted upper bound of 30.

Any larger code would contain 31 words. Counting possible first and last symbols restricts the possible endpoint matrices of those 31 words. The proof reduces these to search cases and checks that no case has a full extension. The symmetries remove duplicate choices of starting data without requiring a symmetric solution.

## Reproduce

Use Python 3.9+ on a 64-bit system with GNU g++ 12 or newer and libstdc++. From the repository root, choose a fresh output directory. The extractor is the program in Appendix A of the note.

```sh
mkdir -p build
python3 -I results/dna-edit/evidence/extract.py results/dna-edit/evidence/note.md build/dna
python3 -I build/dna/verify.py -j 8
```

Set `--compiler g++-15` if needed. The extractor checks all ten source digests. The full driver must finish all 16 searches and print `{"interval": ["30", "30"]}`. The optional `--quick` run omits the upper-bound searches.

Two complete native replays each checked 3,545,414,528 compatible joins. Reviewers should examine the exhaustiveness of the case split, the symmetry reductions and the pruning conditions. Compiler and hardware correctness are part of the trust assumptions.

## Credit and status

Evan Smith ([@evnsnclr](https://github.com/evnsnclr)) submitted the [original note](https://github.com/evnsnclr/left-to-solve-biology/blob/5815794682e226ec69d8d8879730b3b22280a551/notes/dna-edit-distance-codes-short/evnsnclr-1.md). The proof, search and verifier originated in ChatGPT with GPT-6 and research agents. OpenAI Codex with GPT-6 performed separate local audits. See also [Yeung’s paper](https://arxiv.org/abs/2609.39081).

At the 12 December 2026 UTC check, PR #237 was open for human review. The [hosted run](https://github.com/lefttosolve-bio/left-to-solve-biology/actions/runs/48870186278) reported `action_required`. This is a native computer-assisted proof with no hosted certification or Lean formalization.
