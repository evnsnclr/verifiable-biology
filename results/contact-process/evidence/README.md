# A lower bound of 1573/4000 for the square-lattice contact process

For the abstract process on $\mathbb Z^2$ with recovery rate one and rate $\lambda$ per occupied nearest neighbor, the certificate proves **$\lambda_c \ge 1573/4000 = 0.39325$**. It improves the exact endpoint $393/1000$ reported in PR #235 by $1/4000$. The finite linear program follows Cho's invariant-measure bootstrap and starts from the row support of tugayabdulla's ten-cell certificate. We computed the integer multipliers and the residual bounds locally. [Cho, Eq. (1.25)](https://arxiv.org/html/2505.13609v3) · [PR #235, head d129ddc](https://github.com/lefttosolve-bio/left-to-solve-biology/tree/d129ddce0643e96f0a15d75bf9f3bf37ff700432/evidence/contact-process-z2-critical-rate-lower-bound/tugayabdulla-5)

## Finite linear program

Let $\nu$ be the upper invariant law at $\lambda=p/q$, with occupation probability $\rho$ at the origin. The ordered graphical coupling from all occupied sites gives an invariant law that dominates every invariant law and inherits translation and square symmetries. Assume $\rho>0$. For a finite set $A$, let $f_A(\eta)=1\{\eta\cap A\ne\varnothing\}$ and $v_A=\nu(f_A)/\rho$. Then $v_\varnothing=0$ and $v_{\{0\}}=1$. Symmetric and translated shapes share a variable. The program reconstructs the 147,966 canonical nonempty subsets of free ten-cell polyominoes. It builds the support of the witness from their geometric definitions and includes all generator terms, with each external neighbor counted once per edge into $A$.

The stationarity row $E_A=\nu(Lf_A)/\rho=0$ is

$$
E_A=\sum_{x\in A}(v_{A\setminus\{x\}}-v_A)
 + (p/q)\sum_{x\in A}\sum_{y\sim x,\,y\notin A}(v_{A\cup\{y\}}-v_A).
$$

A recovery changes $f_A$ when it removes the last occupied site in $A$. A birth changes $f_A$ when all sites in $A$ are vacant, so births from inside $A$ contribute zero.

For a window $B$ and prescribed occupied sites $T$ with $1\le |T|\le2$, write $H=B\setminus T$. Cylinder positivity gives

$$
P_{B,T}=\nu(\eta\cap B=T)/\rho
      =\sum_{J\subseteq T}(-1)^{|J|+1}v_{H\cup J}\ge0.
$$

Two more consequences of stationarity bound the residual terms.

- For nearest neighbors $x$ and $y$, the singleton generator gives $\nu(\eta_y=1,\eta_x=0)/\rho=q/(4p)$, since all four incoming expectations are equal. Thus $v_{\{x,y\}}=1+q/(4p)$. This is a lower bound on $v_A$ whenever $A$ contains an edge. If $A$ has $n$ sites and $c$ connected components, order a rooted spanning forest with parents first. A root adds at most one to the normalized union. A nonroot adds occupation mass only when it is occupied and its parent is vacant, so it adds at most $q/(4p)$. This gives $v_A\le c+(n-c)q/(4p)$.
- For any distinct $x$ and $y$ put $m=\nu(\eta_x\eta_y)/\rho$. The product's normalized recovery contribution is $-2m$. A birth changes the product only when exactly one site of the pair is occupied. Its total normalized contribution is at most $8\lambda(1-m)$, since the birth rate at the vacant site is at most $4\lambda$. Stationarity implies $m\le 4p/(q+4p)$, so $v_A\ge1+q/(q+4p)$ for any $A$ with at least two sites.

For the integer multipliers $y$ and $z$ the verifier builds

$$
S=\sum_A y_A qE_A-\sum_{B,T} z_{B,T}qP_{B,T}=\sum_A s_Av_A,
$$

and checks that all $z_{B,T}\ge0$. It charges each positive coefficient at the lower bound and each negative coefficient at the upper bound. This gives $S\ge896666596375180/4047329>0$, while stationarity and positivity give $S\le0$. Therefore $\rho=0$. By stochastic domination, any invariant law has zero occupation probability at every site and is concentrated at the empty configuration. This gives $\lambda_c\ge p/q$.

## Replay

Run `python3.12 -I run.py`. The last stdout line is the exact interval. The input is the embedded witness, and the verifier uses arbitrary-precision integers and exact fractions from Python's standard library. An inexact numerical search located the weights, followed by integer coordinate adjustments. The checker rebuilds and verifies the final integer inequality independently of the search.

Run `python3.12 -I run.py --witness` to emit the LP window description, rate and encoded exact dual. Decode the payload from base85, XZ compression and signed zigzag varints. It stores the family size, the equality weights in increasing (cardinality, coordinates) order, the number of positivity rows, and three blocks of positivity shape-index deltas, site codes and nonnegative weights. The site code is `17*i + j` for 1-based positions $i$ and $j$, with $j=0$ for a singleton $T$. The raw varint SHA-256 is `999feaa9909d6809edc6f140cbd0af7c135b003a4dbf58781cae49c095bde600`.

The interval upper endpoint 2 is the classical upper bound for the one-dimensional contact process. The square-lattice process dominates the restriction to any horizontal line. [Holley and Liggett (1978)](https://doi.org/10.1214/aop/1176995567)
