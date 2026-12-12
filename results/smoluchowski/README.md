# VB-002 · Uniqueness for the quarter-power coagulation kernel

**Two nonnegative profiles of the same finite positive mass agree almost everywhere on positive sizes** if they solve the stated conservative flux equation for $K(y,z)=(yz)^{1/4}$.

[Seven-page proof](evidence/quarter-power.pdf) · [Standalone Lean theorem](evidence/Direct.lean) · [Verification log](evidence/verification.txt) · [Checksums](SHA256SUMS) · [Catalog](../../README.md)

## What the theorem says

The profile equation is

$$
2x^2 f(x) = \int_0^x y^{5/4} f(y) \left(\int_{x-y}^\infty z^{1/4} f(z)\,dz\right)dy.
$$

The proof aligns the 5/4 moments by rescaling. This cancels a growing term in the transformed difference. An energy estimate forces the rescaled profiles to coincide, and equal mass fixes the scale.

The theorem starts with this flux formulation. Its conclusion is uniqueness conditional on being a profile. Existence, convergence, and other kernels are outside the claim. The comparison to a weak formulation in the appendix is a paper argument.

## Reproduce

The [guide](evidence/README.md) gives the definitions and dependency checks. Use a disposable [biology checkout](https://github.com/lefttosolve-bio/left-to-solve-biology/tree/fb6694b40167e4c36666bfbfa38fc4a873725199) with Lean 4.33.1 and Mathlib at `0df444a360eaa60ab8c11dca51a86af692955474`. From this repository’s root, with that checkout prepared and cached, run

```sh
proof="$PWD/results/smoluchowski/evidence/verify.py"
cd "$BIOLOGY_CHECKOUT"
lake env python3 -I "$proof"
```

The verifier hashes the two files, checks the proof against the proposed statement, then regenerates and checks the standalone version. Only the statement template contains a placeholder. The direct theorem has none. Both builds require kernel replay and an axiom report containing only `propext`, `Classical.choice` and `Quot.sound`.

## Credit and status

Evan Smith ([@evnsnclr](https://github.com/evnsnclr)) with OpenAI Codex (GPT-6). The normalization follows [McLeod, Niethammer and Velázquez, Eq. 2.3](https://arxiv.org/pdf/1103.2894#page=3). The [paired review archive](https://github.com/evnsnclr/left-to-solve-biology/tree/64ac76870179a45ef073dc46ee73f394e9702302/research/smoluchowski-self-similar-uniqueness) preserves earlier work.

At the 12 December 2026 UTC [desk check](https://lefttosolve.com/api/desk/board?problem=smoluchowski-self-similar-uniqueness), both [statement #1761](https://github.com/evnsnclr/left-to-solve-biology/commit/58f416300711febc5acb239be9ec91b688db5588) and [proof #1850](https://github.com/evnsnclr/left-to-solve-biology/commit/50491568842c36e418131861aa15c730f7f789a0) awaited outside review. A key question is whether the statement captures the intended model. Neither candidate had upstream acceptance.
