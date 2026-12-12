# Axial lower bound for independent rate-one exponential edge weights

The local candidate certifies μ(e₁) ≥ `205286873/625000000` using `log(269/100)/(1506339/500000)`. The upper endpoint `0.503` is the published bound of Alm and Parviainen (2002), as recorded by Alm and Deijfen (2015). [Paper](https://arxiv.org/abs/1412.5924)

The path counting, feature packing, moment formulas and finite transfer build on [TheBeems, PR #208](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/208) (commit `a2526d6ba8cb87467777a4fb0f4997a08d175a20`) and [retiredrats, PR #179](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/179) (commit `43c9e03da2e2773f5e31c733ec02197920227f48`).

The earlier exact lower bound is `log(269/100)/(30127/10000)`. Both values have the same positive numerator and the current θ is smaller. The replay also verifies improvement by bounding log with the first 48 terms of `2 atanh(t)` for `t = 169/369` and adding the tail bound `2*t**97/(97*(1-t*t))` when comparing to the old expression. The printed endpoint is rounded down at scale `10**10`.

## Long middle gaps seen throughout

Fix a candidate self-avoiding geodesic and its edge times. For a lattice center w with four distinct path contacts at indices a < i < j < b, write s, S, u for the elapsed path times in the three consecutive gaps. If w lies outside the path, write K(x) = exp(-x)(1+x), F(x) = 2-exp(-x), A(x) = (1-exp(-2x))/2, as in PR #179. The four conditional independent Exp(1) spoke times meet the geodesic shortcut constraints with probability exactly

    exp(-s-2S-u) * [1 + 2S + A(s) + A(u)].

This is the four-contact star formula of PR #179. The product inequality

    1 + 2S + A(s) + A(u) <= (1+2S) F(s) F(u)

follows from A(z) <= F(z)-1 and F(z) >= 1. It gives a factor K(2S) jointly for the two charges across the middle gap. If j-i >= 4 there is no linked square-turn chain reaching either side gap through the middle gap. Any side turn thus retains its singleton bracket, either 1+s or F(s), both at least F(s). The original envelope or product bounds for the side gaps also remain valid. We use the joint middle-gap factor only when every ordinarily charged row sees all four contacts, so an external center uses it consistently.

For the central path edge h the seventeen-step window has vertices [h-8,h+9]. The ordinary charged rows are

    max(i,j-9) <= h <= min(j-1,i+8).

For j-i <= 9 their window intersection is [j-9,i+9]. If both a and b belong to this intersection, the rows agree on the presence of all four contacts. Such a long gap has span 4 or 6 because a <= i-2 and b >= j+2 by parity. Use the ordinary K envelope with slope alpha = 3/5 at span 4 or 7/10 at span 6. In either case, for r = 1-alpha, `K(2S) <= C exp(-2alpha S)` with `C = exp(r-1)/r`, rounded upward by the inherited degree-18 alternating-decimal certificate. All ordinarily charged rows pay rate `2alpha`, with C at their first row only. Dropped end rows can only enlarge the exponential factor and incur a bounded factor from missed first-row fees.

## Additional middle-gap charge on the remaining gaps

Otherwise retain the PR #208 middle-gap factor K(S). The rows that see all four contacts and straddle the middle gap are exactly

    max(i,b-9) <= h <= min(j-1,a+8).

The integer length k of this interval is identifiable at every such row. If k is one or two, use the existing product of K(tau_h) over these rows. For k >= 3 use the ordinary exponential envelope `K(S) <= C exp(-alpha S)` with alpha 2/5 when k=3, 9/20 when k=4 or 5, and 1/2 otherwise. Every such row pays the rate alpha on tau_h. The first row pays C. The ordinary gap factors are inherited and used simultaneously. If the path ends truncate an interval, the accounting drops rates and can lose at most a bounded number of fees.

## Center absent locally but on the path

For an actually on-path center w outside the current window, the ordinary middle-gap charge uses the chord from contact i when w is ahead, or contact j when w is behind. The extra charge uses the separate chord from contact a when w is ahead, or from b when w is behind. This follows the two-chord rule proved and used in PR #208. Each chord spans h. A direct debit requires both chord endpoints visible, and a turn at the invisible endpoint cannot use h because h has eight window edges on each side. An eligible turn at the visible ordinary endpoint pointing toward h would produce another intervening contact two steps away, inconsistent with the long gap when the ordinary charge is used. An eligible turn at the visible extra endpoint cannot cover h, because a+2 <= i <= h or h < j <= b-2. Distinct locally invisible centers cannot claim the same chord since that chord has exactly one invisible endpoint. For the joint factors, the two independent chord factors give exp(-2 tau_h), at most the proposed exp(-2alpha tau_h), and every fee is at least one. In the nonjoint envelope use just the extra chord for exp(-tau_h) <= exp(-alpha tau_h). Thus the revised rates preserve the upper bound on the conditional geodesic probability in each case.

## Reproduction and transfer

Run `OPENBLAS_NUM_THREADS=1 python3 -I run.py` with Python 3.12 and NumPy 2.2.6. The code rebuilds all 23,233,339 seventeen-step self-avoiding windows modulo vertical reflection, closes the transitions under all legal extensions and regenerates the rational moment tables. All genuine self-avoiding continuations are represented, with multiplicity, because transitions forget vertices older than the current window. Original short-turn states and passage-time weights are inherited from PR #208 and PR #179.

For an external center the gap/star factors bound the probability of all shortcut inequalities conditional on the path times. The spoke sets of distinct external centers are disjoint, and all chords have both endpoints on the path. For an on-path center missed by a window, the chord reservation rule assigns distinct time terms to the respective detections. Therefore the simultaneous product of the local factors upper bounds the conditional probability of geodesicity. The tilted row coefficient adds `X**(horizontal increment)` and `exp(-theta*t)` to the independent Exp(1) time density. Integrating its time powers, exponential factors and one-minus-exponential factors gives a sum of rational Laplace moments. Each of the at most eight boundary edges per end costs only a uniformly bounded factor. For those edges the dropped time factors are at most one, or involve a fixed number of polynomial powers with finite Exp(1) moments; the number of omitted fee anchors and missing tilts is bounded independently of path length.

The single precision potential is a proposal. For the proof, each rational nonnegative matrix entry is rounded **up** to units of `2**-31`. The verifier then splits that integer coefficient into two radix `2**15` digits and checks every row against the dyadic proposal vector using non-overflowing signed 64-bit arithmetic. The dummy missing-successor state is zero, and every real row vector entry is positive. Strict inequalities imply a uniform contraction with a constant strictly below one on this finite graph. A final-window vector fits under a finite multiple of the positive vector, including a window with no permitted extension, so the total tilted geodesic weight over every length is finite.

A finite geodesic exists almost surely, since at most `4 * 3**(m-1)` simple paths of length `m` start at the origin and each has probability at most `b**m/m!` of time at most `b` for any fixed positive `b`. Each geodesic to `(n,0)` has the same horizontal tilt `X**n`. Markov's inequality and the preceding finite total weight give `P(T(0,(n,0)) <= c*n) <= C * exp(theta*c*n) * X**(-n)`. For `c < log(X)/theta` this bound is summable in `n`. Borel–Cantelli and the almost-sure time constant limit yield the lower bound.
