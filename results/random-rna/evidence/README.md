# Two bounds on the uniform Nussinov constant

For the [stated problem](https://lefttosolve.com/biology/p/random-rna-max-base-pairs-constant), the computation gives

$$
\frac{219}{625}\leq\beta\leq\frac{997}{2445}.
$$

The endpoints are 0.3504 and approximately 0.4077709611. The width is
17534/305625, about 0.057371. The limiting value remains unknown.

Letters are independent and uniform. Both computations use the order
A, U, G, C, so two digits pair exactly when their absolute difference is one.
This gives AU, GC and GU in both orientations. Each pair must have at least
three indices strictly inside it. Each site is used at most once and arcs
cannot cross. Concatenating matchings shows that the mean optimum is
superadditive. Its ratio to length tends to a limit since it is at most half
the length. See [Clote, Kranakis, Krizanc and Stacho (2007)](https://doi.org/10.1016/j.dam.2005.04.022).

Run `python -I run.py` with Python 3.12 and NumPy 2.2.6. No files, random
numbers or network requests are needed. The final stdout line is
`{"interval": ["219/625", "997/2445"]}`. The elapsed time and memory
diagnostics play no part in the proof.

## Lower bound by a strategy on a single word

Keep a list of live sites in physical order, initially the whole word.
A state consists of two strings L and R, read from their respective ends
toward the middle. The live list is L, an unseen middle, then reversed R.
The two lengths sum to 13 and neither exceeds 9. Thus there are three
shapes up to exchange, (7,6), (8,5), (9,4). Let H be the integer table on
these states, with H(R,L) defined by transposition. Put D = 5000 and P = 1752.
Removing c live sites and gaining g pairs earns Dg − Pc units.

The following procedure defines the Bellman operator. Every maximum is a
choice made using the information already exposed at that point. Every
fresh draw is an independent uniform letter conditional on that history.
This follows by deferred decisions in the iid word. In particular the
choice of which end to inspect can depend on the past.

### Drawing, acting and refilling

1. Choose an end with fewer than nine visible sites and expose one letter
   there. The temporary shapes are (7,7), (8,6), (9,5) and their exchanges.
   Take the maximum **after** this draw over the legal actions below.
   Either side can act, even when the other side just drew.
2. Drop either outer site, or pair the two outer sites if compatible.
   Alternatively use one of the one-sided folds described below.
3. Return to 13 visible sites. For any shorter state use the refill table U.
   Its boundary values are H. At each shorter state choose an end below the
   cap and average the four U values obtained by appending one letter at
   that end. Maximize over the allowed ends. Refilling earns zero.
   This recursion is acyclic in decreasing total visible width.

For example, the ordinary two-front pair is worth
$D-2P+U(L_{1:},R_{1:})$. The operator at a 13-letter state takes the
maximum over the initial choice of end of the mean of the four temporary
values. In particular the algorithm never maximizes over which random
letter was drawn.

### One-sided folds and the gap left by a fold

Let a be the length of the acting side, in outside-to-inside order. Call
its visible word s. The other word stays visible throughout.

* A fixed prefix of length $5\le k<a$ can be removed for
  $D N(s_{0:k})-Pk$, retaining its visible suffix. The table N is exact
  through length 12. An optimum omits an extreme, pairs the extremes
  around an optimum interior, or splits into two shorter optima. In the
  last case with both extremes paired separately the two pieces each
  have length at least five. Lengths below five have value zero.
* An adaptive fold starts with the entire visible side or the suffix after
  saving r outer letters, where $r=1,2$ and $a-r\ge5$. For a current word
  v of length k the table J can stop for $D N(v)-Pk$ or draw one more
  letter there and take the mean of $J(vx)$ over the four letters x.
  At k = 12 it must stop. It consumes exactly the word observed by this
  fold. With no saved letters add U of the empty side and the other word.
  With r saved letters add the gap value below. This continuation is
  independent of the consumed word and of the stopping length.

After folding beyond r saved letters there is a real gap of at least five
removed sites. The gap value $G(r,t)$ also records the strings of r
surviving outer letters and t visible letters just beyond the gap, plus
the unchanged opposite side. Initially $t=0$. The continuation may

* ignore the gap, concatenate the two strings and take U,
* for $r>0$ and $t<3$, expose one more letter beyond the gap and average
  the four new values, or
* take the following arc across the gap. For $1\le i\le r$ and
  $1\le j\le t$, if the ith site counting back from the gap pairs with
  the jth site beyond it, use that pair and remove the i and j sites nearest
  the gap, including its two endpoints. Add $D-(i+j)P$ and continue at
  $G(r-i,t-j)$ with the remaining two strings.

For $r=0$ only U is used. The recursion increases r in table construction
and decreases t for fixed r. Thus every dependency is computed first.
The initial restriction $r\le a-5$ ensures $r+t+b\le12$ for opposite
length b in the proof sweep. The gap permits short arcs in compressed
coordinates only when the original separation is sufficient.

### Why the resulting matching is legal

A fold uses a contiguous block of the live list. A gap arc removes the
whole live interval between its endpoints, inclusive. Previously closed
blocks have no live site inside, so a future pair can enclose a block or
avoid it. A two-front pair surrounds all surviving sites. These invariants
give disjoint endpoints and noncrossing arcs by induction. Distances in
the physical word are at least those in the live list. Every gap arc
spans the entire folded block, including when a second arc enlarges the
gap. The ordinary fold recurrence enforces the loop rule directly.

Run a step only with at least 33 live sites. A step removes at least one
and at most $12+2+2\cdot3=20$ sites. The latter bound allows a length-12
fold, two saved letters and up to three further removals per gap arc.
There are at most two such arcs. Starting and ending with 13 exposed
letters, a step draws exactly as many fresh letters as it removes, since
no exposed live letter is forgotten. Hence the unseen middle supplies all
draws without overlap. In particular every two-front pair spans well over
three interior sites. Stopping leaves at most 32 live sites.

### From the finite inequalities to the limit

The program constructs a proposed H using 27 iterations at width 11,
extends its tables by ignoring the newest digit on both sides, then
iterates at width 13. This initialization needs no convergence theorem.
At the successful sweep it verifies, for **every** state s, that

$$
H(s)\le \max_{\text{allowed strategies for one step}}
\mathbb E[Dg-Pc+H(s')\mid s].
$$

In fact the checked right side is rounded down. The policy choosing the
recorded maximizing alternatives therefore satisfies the same inequality
without rounding. Summing the conditional inequalities until stopping
(at most n steps, or pad with zero steps) telescopes the H terms. On a
uniform word of length n at least 33,

$$
\mathbb E N(X_n)\ge (P/D)(n-32)-(\max H-\min H)/D .
$$

The range of this one finite table is fixed independently of n. Dividing
by n and taking the limit gives $\beta\ge1752/5000=219/625$.

### Representation and arithmetic

The low base-four digit is the outer letter. A front deletion uses integer
division by four. A new letter is a high digit. A code for r saved letters
followed by t fresh ones is the saved code plus $4^r$ times the fresh code.
The bridge indices in `actions` are zero-based positions $r-i$ and $r+j-1$.
The continuation keeps the low $r-i$ digits and the high $t-j$ digits.

`step` processes each temporary shape in tiles. It averages out the newest
left digit and, for unequal lengths, also the newest right digit. The
resulting alternatives for each input shape are combined by maximum.
For equal temporary lengths the second projection follows by exchanging
the two ends, which reverses the original word. The simultaneous digit
map $d\mapsto3-d$ preserves all actions and pairing. The input H is
explicitly checked invariant under this map. Thus the omitted newest
left digits 2,3 are supplied by reversing both code axes for digits 1,0.
The two halves of a left average are each floored before the final floored
average. All other means use floor of a four-term sum divided by four.
Signed NumPy shifts implement these floors. Monotonicity of addition,
averages and maxima makes every rounding conservative.

The input range is checked before each sweep. Refills preserve
$[-16600,21000]$. N uses 8-bit signed integers and never exceeds six.
J is constructed with 32-bit stop values, bounded between $-12P$ and
$6D$, with 16-bit storage. All J offsets used on the proof frontier are
between $-9P$ and D, also checked. The four-letter warm start always
draws a fifth letter before stopping. A gap table can ignore its gap, so
its minimum is at least −16600. Each of at most two bridges adds at most
$D-2P=1496$ and at least $D-5P=-3760$. Hence gap candidates fit and
$G\le23992$. The resulting local scores lie between
$-16600-9P=-32368$ and $23992+D=28992$. Fixed folds have length at
most eight and their offsets also lie in $[-9P,D]$. Drops and ordinary
pairs fit the same bounds. Thus 16-bit stored entries and additions are
safe. Four-term sums and differences widen to signed 32-bit first.
The comparison covers $3\cdot4^{13}=201326592$ representatives.

The observed sweep 22 increments by shape were 1, 1 and 0. Equality is
allowed. The input table SHA-256 in increasing order of larger side, row
major, signed little-endian 16-bit, was
`39aab79cca2b002a0570b9e336446bcb8eb484c1f08e5af1295910f319ac2cf6`.
The digest identifies the witness and is unnecessary for the proof.

## Upper bound by weighting adjacent letters

For each word choose a maximum matching of largest total span
$\sum(j-i)$. Read each loop as a sequence of its direct unpaired
letters and its direct child arcs. The exterior is also a loop.

1. Two direct unpaired letters at distance at least four cannot pair.
   Otherwise one can add the arc, enclosing whole children as needed.
2. A direct unpaired letter before a child cannot pair with its closer.
   It could replace the opener and strictly increase span, enclosing any
   intervening siblings. By the same argument a direct unpaired letter
   after a child cannot pair with its opener.

These are necessary conditions. Counting all structures obeying them
can only increase the sum used below.

Let W be the positive symmetric matrix `w/B` in `upper`. For a word put
one fixed sentinel letter at each end and multiply W over all consecutive
letter pairs, including sentinel edges. Write the resulting weight as
$A(x)$. The product of the 16 entries of W is checked to be at least one,
so for two independent uniform letters the mean log weight is nonnegative.
The two sentinel contributions to $\mathbb E\log A(X_n)$ are bounded by a
constant independent of n. Independence **between** overlapping edges is
unnecessary.

Assign a factor $k=z/4$ per real site and u per matched pair, with
$z=1519349/10^7$ and $u=10159432/10^5$. We show the sum of
$k^n u^{|S|} A(x)$ over all finite words and counted structures is finite.

### A loop with specified boundary letters

A state stores the forbidden next unpaired symbols, forbidden child
closers, last up to three consecutive unpaired symbols, and previous
letter i. The initial state for preceding letter a has empty masks and
history and previous letter a. For each prescribed following letter e
the stopping weight is $W_{ie}$. Reading a single j costs $kW_{ij}$,
checks its first mask, adds its partners to the second mask and moves
any partner mask expiring from the three-letter window into the first.
The next previous letter is j. This imposes restriction 1 at distance
four, permitting shorter distances.

Reading a compatible child (a,b) checks b against the second mask. Add
that mask and the partners of a to the first mask and clear the history.
All earlier singles are now sufficiently far from any later single,
since a valid child has length at least five. The new previous letter
is b. These rules enforce restriction 2. Temporarily give this transition
weight $W_{ia}p_{ab}$, where p bounds the child including both endpoint
site factors, the pair factor and the entire interior between a and b.
The edge into a is charged exactly once and the edge out of b is charged
by the next transition or by stopping.

For each e the code generates positive values $Y_s^e$ on a grid by
integer ceiling iteration and then verifies all inequalities

$$
Y_s^e\ge W_{ie}+\sum_{s\to t} c_{st}Y_t^e .
$$

Each edge is counted with multiplicity. The transition denominator is
$10^{18}$ and the Y scale is $10^{14}$. Induction on path length and
nonnegativity bound all finite paths. For an interior between a and b
subtract the exact weight of lengths zero, one and two,

$$
B_{ab}=W_{ab}+k(W^2)_{ab}+k^2(W^3)_{ab}.
$$

Only singles occur at these lengths and every such word is allowed.
The code verifies for all six ordered pairs

$$
p_{ab}\ge uk^2 (Y_{\mathrm{start}(a)}^b-B_{ab})>0 .
$$

Indeed a loop without children is bounded by Y. If loops of depth at
most h are bounded by Y, their interiors of length at least three have
weight at most Y minus this exact short contribution. Thus the assigned
child weights suffice for depth h+1. By induction and monotone convergence
all finite depths are covered. The exterior with sentinel letters has
finite mass C, with no subtraction for its length.

### Exponent comparison

The chosen optimum for every length-n word is included. Jensen's
inequality gives

$$
\log C\ge n\log z+\log(u)\,\mathbb E N(X_n)+\mathbb E\log A(X_n).
$$

Divide by n and take the limit. Since $u>1$, the exact rational check
$u^{997}z^{2445}>1$ implies
$\beta\le-\log z/\log u<997/2445$. Python integers and rational
arithmetic verify these comparisons. No logarithm is evaluated for
certification.

## Attribution and scope

The two-end method builds on [kernl #139](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/139)
and [TheBeems #197](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/197).
The adaptive folds and variable split build on [mnewlin #236](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/236).
Keeping an outer letter across a folded block follows [darbybailey #215](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/215).
The present computation combines a 13-letter potential, both projections
of the 14-letter decision table and up to two bridges. The loop restrictions
come from [kernl #64](https://github.com/lefttosolve-bio/left-to-solve-biology/pull/64)
and the composition-weighted method of #197. Here weights depend on the
two consecutive symbols and the proof separately checks each possible
following letter. These bounds concern only the stated random-word model.
