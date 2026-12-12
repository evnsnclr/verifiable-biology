# A repeat-weighted upper bound for the four-letter Chvátal–Sankoff constant

For two independent uniform four-letter words of length $n$ I obtain

$$
  \gamma_4=\lim_{n\to\infty}\mathbb E L_n/n < 677/1000 .
$$

The program returns the closed enclosure $[0,677/1000]$. The strict
inequality follows from a strict test at the endpoint. The lower endpoint is
trivial. This computation does not determine the constant.

Run `python -I run.py` with Python 3.12 and NumPy 2.2.6. There are no input
files. The script constructs its own witness, verifies every labeled edge
and every row and prints the interval only after the checks pass. The
construction uses floating point for proposals. The decisive comparisons
use integers or fractions. Failure to find a suitable proposal raises an
error and cannot return the interval.

## The idea

Charge extra for an appended symbol if it equals the symbol one or two
positions back **in the same word**. These features have exactly known
expectations even though they can correlate with the LCS. Jensen's
inequality lets us use both charges simultaneously without any independence
assumption on the features. The search also compares alternative cuts of
both DP windows, retaining the successor with the smaller estimated
continuation weight. It uses a fixed priority on the two physical strings.

## 1. Paths that must be covered

Use alphabet $0,1,2,3$. Prepend $00$ to each word. These two symbols
are anchors and generate no edges. Write $L(i,j)$ for the ordinary prefix
LCS table of the augmented pair. Adding an identical first letter to both
words increases LCS by exactly one. Matching it gives the lower bound, and
an alignment uses at most one matched pair involving either first position,
whose removal leaves a subsequence of the original words. Hence
$L(n+2,n+2)=2+L_n$. In particular, for $i,j\ge2$,
$L(i,j)=2+\operatorname{LCS}(X_{1:i-2},Y_{1:j-2})$.

Backtrack to $(2,2)$ in this quadrant. Take a score-preserving deletion
from Y if possible, otherwise a score-preserving deletion from X, otherwise
a diagonal. On a boundary the longer side can be deleted. Reading this
path forward gives the following steps at current score $k$.

* Y appends one letter to Y with no gain.
* X appends one letter to X with no gain. At its destination the value one
  position back in Y is strictly less than $k$, since deleting Y was not
  chosen. This also holds when $j=2$, since a word of length one has
  score at most one.
* M appends the same letter to both words and increases the score by one.
  Both intermediate corners obtained by appending to just one side have
  score $k$. Indeed neither deletion at the destination preserves its
  score, and each single addition changes a score by at most one. The LCS
  recurrence forces equality of the two letters.

Only the prefix **through the last M** is used. If there is no M use the
empty prefix. Its M count is $L_n$. Any remaining suffixes are accounted
for in Section 4.

## 2. Local certificate and covering induction

An X arm holds the last $a$ X letters, newest first, and $a$ bits of
successive drops. They encode estimates $D_0=0,\ D_{r+1}=D_r-d_r$
with

$$
             k+D_r\le L(i-r,j),\qquad 0\le r\le a .
$$

The Y arm holds the analogous estimates for $L(i,j-r)$. Both heads are
exact. Each character uses two bits, with a leading base-4 digit 1 to mark the
length. The drop mask uses nine bits, with the newest drop in bit zero.
The initial state has two zeros and two one-bits on each arm, since
the initial score is 2. The bounds are lower estimates, so no assumption
that a cut preserves the entire future language is needed.

When Y receives $c$, cross the X arm $x$ by a single DP update with
frozen outer boundary

$$
  D'_a=D_a,\qquad
  D'_r=\max(D_r,D'_{r+1}, D_{r+1}+[x_r=c])
       \quad (r=a-1,\ldots,0).
$$

Here $x_0$ is newest. Monotonicity in the new Y prefix proves the
boundary inequality. Each max is monotone in all its score inputs, so
backward induction proves the inequality at every retained coordinate.
The same argument crosses Y on appending to X. With the old earlier
score set to zero, the three inputs are $d,g,e$, a drop, incoming gain,
and equality flag. Each lies in $\{0,1\}$. Thus $v=\max(d,g,e)$
gives new drop $v-g$ and outgoing gain $v-d$, both bits. High zero
padding of the two masks propagates zero gain up to the actual boundary.

For an X step the crossed Y head must be 0 and its first drop must be 1.
The estimate at the head cannot decrease and cannot exceed the true
unchanged score. The penultimate estimate is below that score by the
priority rule. Prepend the new X letter with drop 0 to the unchanged X
arm. For Y, require the crossed X head to be 0 and prepend a zero drop to
Y. For M, both separately crossed heads must be 0. Prepend the common
letter and a one-drop to both crossed arms, which shifts the relative
estimates by the score increase. These rules preserve the two inequalities.

One extra rejection is safe before cutting. Collect the letters at the
initial consecutive zero drops on each updated arm. If $d$ occurs there
on X, the X prefix just before that occurrence already has score $k$
with the current Y. Appending $d$ to Y therefore attains at least
$k+1$. This remains true after any intervening additions that keep the
score $k$, since the earlier alignment and the reserved occurrence are
still available. Thus $d$ cannot be the next M letter, whose two
single-side additions must both leave the score unchanged. The argument
also holds with X and Y interchanged. If the two sets cover all four
letters, **no next M is possible**. This test is only applied to X and Y
steps in a prefix that must still reach M. It would be unsafe to require
the terminal deletions of the full backtrack to pass it.

Now cut any number of oldest positions on either arm, retaining at least
two and at most nine. Every retained inequality is unchanged. The two
newest symbols always remain available for the weights. Induction from
the anchor state proves that every required path survives.

## 3. Relabeling and multiplicities

One simultaneous permutation of the four letters is applied to both
retained arms. It preserves every comparison, mask-union test and
repeat charge. The program scans X and then Y, newest first, in first
appearance order. It does not exchange the strings. To count paths,
start with the identity naming of physical letters. At each step record
the operation and the current name of the physical letter. Compose the
naming with the chosen permutation after the cut. The permutation on
unused names can be completed deterministically, as in the lookup table.
Consequently a label sequence can be decoded to a unique physical pair
of prefixes. Even if labels have the same target, their columns are
summed separately. There is no orbit-size factor.

## 4. Weighted counting for alphabet size four

Use

$$
 z=29/50,\qquad A=2191/500,\qquad R=9/8,\qquad T=17/16.
$$

For each appended symbol use a factor $z/4$, multiplied by $R$ if
it equals the preceding symbol in its own word and by $T$ if it equals
the symbol two positions back. An M step incurs two such factors, one
for each string, and one extra factor $A$. Thus a diagonal has base
weight $A(z/4)^2$ for each of its four possible labels. Let $B$
sum these weights by source and destination.

The checked vector $v>0$ satisfies $Bv<v$. In particular
$(B^l\mathbf 1)_{s_0}\le v_{s_0}/\min_s v_s=:C$ for every $l\ge0$.
This bounds the sum of the weights of the length-$l$ paths. No
irreducibility or asymptotic eigenvalue assumption enters the proof.

Let $N_1,N_2$ count the repeats of each lag across all $2n$ random
positions, including comparisons to the anchors. For each pair of words,
its uniform probability times
$z^{2n}A^{L_n}R^{N_1}T^{N_2}$ is exactly its path weight through the
last M times the charges for its remaining symbols. For fixed $n$,
a path fixes both prefix lengths. If there are $b$ letters left, there
are at most $4^b$ completions and their total extra weight is at most
$(zRT)^b\le1$, because $R,T\ge1$ and $zRT\le1$. This also handles
the empty path. Summing over lengths $0,\ldots,2n$ gives

$$
 \mathbb E[z^{2n} A^{L_n}R^{N_1}T^{N_2}]\le(2n+1)C .
$$

Each fresh symbol is uniform independently of the earlier symbols.
Therefore $\mathbb E N_1=\mathbb E N_2=n/2$ exactly. Apply the concavity
of log to the preceding display, divide by $n$, and let $n\to\infty$.
The limit in the question satisfies

$$
       2\log z+\gamma_4\log A+\tfrac12\log(RT)\le0 .
$$

Since $A>1$, a rational $p/q$ with
$z^{4q}A^{2p}(RT)^q>1$ is a strict upper bound. For $677/1000$
the script checks precisely

$$
 29^{4000}\,2191^{1354}\,153^{1000}
 >
 50^{4000}\,500^{1354}\,128^{1000}.
$$


## 5. What is checked

* `local_proof` checks the local corner and monotonicity implications,
  all $512^2$ drop/equality mask pairs against direct DP updates,
  the plateau condition, symbol tables and all 24 relabelings. The
  finite checks support the induction above. The induction, path
  counting and limiting argument are mathematical arguments for review.
* The search starts with all live length-two pairs up to simultaneous
  renaming. It estimates the left and right weights of a growing graph,
  groups missing targets and expands in estimated order of total incoming
  contribution. A final pass compares alternative cuts with an approximate
  right vector. These choices need not be optimal.
* `inspect_graph` checks the anchor, state encodings and all 12 possible
  labeled steps per source. It checks gates, repeat codes and that the
  chosen target is a simultaneous relabeling of genuine suffixes, with
  exactly the retained drops. It does not trust the search's hash table.
* `certify` demands positive integer entries bounded by $2^{31}$.
  Each rational edge weight $w$ is replaced by
  $\lceil10^9 w\rceil/10^9$. The check uses the larger weights and
  demands strictly positive slack at every row. A sentinel for an absent
  label has both value and coefficient zero and is outside the state set.
  For an insertion its weight code is $a+3b$ where $a,b$ are the two
  repeat counts. For a match it is $5+a+3b$ with $0\leq a,b\leq 2$.
  Code 14 is reserved for an absent edge.
  The script checks with Python integers that the largest possible sum
  of 12 products and the scaled right side are each below $2^{63}$.
  All products and partial sums are nonnegative. Their difference is
  also in signed 64-bit range. The final endpoint comparison uses exact
  rational powers.

The matrix has 3,600,000 rows. A local run had 33,943,793 labeled edges
and minimum integer slack 3,992,928,763,500 at scale $10^9$. The
normalization of the vector is arbitrary. Floating-point search
differences may change the graph or the vector. Every run must pass the
same complete integer tests before returning an interval.

## Sources and credit

The counting framework comes from Dančík–Paterson and
[Lueker (2009)](https://doi.org/10.1145/1516512.1516519).
The one-letter backtracking construction and the exclusion of a next
match follow [Kirschenman, proof and verifiers](https://github.com/willk30/optimization-certificates/tree/ab5bedb47f8814abfc041291aa6f8dc27ed3b259/c31b-upper).
This builds on [mkahugu-1, PR #234](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/234)
for adaptive expansion by estimated left and right weights and on
[public board note #1762 by thatoneguy006](https://lefttosolve.com/api/desk/board?problem=chvatal-sankoff-dna-alphabet&since=0)
for the arbitrary-cut invariant and comparison of endpoints. The
two-lag weights, Jensen calculation, final comparison of alternative
suffix projections and the implementation here are specific to this
certificate. See the [31b catalogue](https://teorth.github.io/optimizationproblems/constants/31b.html)
for other unrefereed results. Prepared locally for evnsnclr with Codex (gpt-6.3-astra).
