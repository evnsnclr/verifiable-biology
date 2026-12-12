"""An integer Bellman subsolution and an adjacency-weighted loop supersolution.

See README.md for the reductions. Digits 0,1,2,3 mean A,U,G,C. Two digits
pair exactly when they differ by one. The low digit is the outermost letter.
"""

import hashlib
import json
import resource
import sys
import time
from fractions import Fraction as Q
from math import prod

import numpy as np

D = 5000
P = 1752
K = 12
START = time.monotonic()


def require(condition, explanation):
    if not condition:
        raise ArithmeticError(explanation)


def log(*args):
    print(*args, file=sys.stderr, flush=True)


def avg4(v, ax):
    """Four-way conditional mean rounded down, including for negative scores."""
    return (v.sum(axis=ax, dtype=np.int32) >> 2).astype(np.int16)


def tables():
    """N[k] is the exact optimum. J[k] can stop or draw up to length K."""
    # Nussinov by removing an endpoint, pairing the extremes, or splitting.
    # For a split with pairs on both sides, both pieces have length >= 5.
    n = [np.zeros(4**k, np.int8) for k in range(5)]
    for k in range(5, K + 1):
        h = 4 ** (k - 1)
        g = np.empty(4 * h, np.int8)
        for t in range(4):
            inn = n[-2].reshape(-1, 1)
            p = (1 + inn) * (np.abs(np.arange(4, dtype=np.int8) - t) == 1)
            v = g[t * h : t * h + h]
            np.maximum(n[-1], p.ravel(), out=v)
            y = v.reshape(-1, 4)
            np.maximum(y, n[-1][t * (h // 4) : (t + 1) * (h // 4), None], out=y)
            for j in range(5, k - 4):
                y = v.reshape(-1, 4**j)
                np.maximum(y, n[j] + n[k - j].reshape(4, -1)[t, :, None], out=y)
        n.append(g)
    j = [None] * (K + 1)
    z = None
    for k in range(K, 4, -1):
        v = n[k].astype(np.int32) * D - k * P
        if z is not None:
            np.maximum(v, avg4(z.reshape(4, -1), 0), out=v)
        z = v.astype(np.int16)
        if k <= 9:
            j[k] = z
    j[4] = avg4(j[5].reshape(4, -1), 0)  # only in the warm start
    require(int(n[11].sum()) == 10143452, "catalogue length-11 check")
    for a in range(5, 10):
        require(int(j[a].min()) >= -9 * P and int(j[a].max()) <= D, "adaptive score")
    return n[:10], j[:10]


N, J = tables()


def refill(h, W, M):
    """All ways of revealing more letters, stopping at W. Store swaps as views."""
    u = {}
    for a, x in h.items():
        b = W - a
        u[a, b] = x
        if a != b:
            u[b, a] = x.T
    for m in range(W - 1, -1, -1):
        for a in range((m + 1) // 2, min(m, M) + 1):
            b = m - a
            v = None
            if a < M:
                v = avg4(u[a + 1, b].reshape(4, 4**a, 4**b), 0)
            if b < M:
                z = avg4(u[a, b + 1].reshape(4**a, 4, 4**b), 1)
                if v is None:
                    v = z
                else:
                    np.maximum(v, z, out=v)
            u[a, b] = v
            if a != b:
                u[b, a] = v.T
    return u


def actions(a, b, u):
    """Local alternatives on one end. Scores factor into an offset and a table."""
    acts = []
    for k in range(5, a):
        acts.append(("fold", k, N[k].astype(np.int16) * D - k * P, u[a - k, b]))
    acts.append(("all", 0, J[a], u[0, b]))
    # A stopped fold after r saved outer letters leaves a physical gap.
    # g[r,t] retains those r letters and t new letters beyond the gap.
    # Rows are indexed by (outer code) + 4**r * (new code).
    g = {(0, t): u[t, b] for t in range(4)}
    for r in range(1, min(2, a - 5) + 1):
        for t in range(3, -1, -1):
            v = u[r + t, b].copy()  # ignore the gap
            if t < 3:  # or reveal a fresh letter
                np.maximum(v, avg4(g[r, t + 1].reshape(4, -1, 4**b), 0), out=v)
            code = np.arange(4 ** (r + t))
            # Or take a bridge. Delete i letters on the near side, j on the far.
            for i in range(1, r + 1):
                for j in range(1, t + 1):
                    ok = (
                        np.abs(((code // 4 ** (r - i)) % 4) - ((code // 4 ** (r + j - 1)) % 4))
                        == 1
                    )
                    y = code[ok] % 4 ** (r - i) + (code[ok] // 4 ** (r + j)) * 4 ** (r - i)
                    v[ok] = np.maximum(v[ok], g[r - i, t - j][y] + (D - (i + j) * P))
            g[r, t] = v
        acts.append(("gap", r, J[a - r], g[r, 0]))
    return [(w, k, f, np.ascontiguousarray(val)) for w, k, f, val in acts]


def step(h, W, M):
    """One conservative Bellman update on W visible letters.

    Reveal one more, select either side's action, refill to W. Half the
    temporary rows suffice by path reversal A<->C and U<->G.
    """
    mn = min(int(x.min()) for x in h.values())
    mx = max(int(x.max()) for x in h.values())
    require(-16600 <= mn <= mx <= 21000, "potential outside proved range")
    u = refill(h, W, M)
    out = {}

    def keep(a, b, v):
        if a < b:
            a, b, v = b, a, v.T
        if a not in out:
            out[a] = v
        else:
            np.maximum(out[a], v, out=out[a])

    # W odd. For a==b one projection and the reflected side order suffice.
    for a in range((W + 1) // 2, M + 1):
        b = W + 1 - a
        n, m = 4 ** (a - 1), 4**b
        left = actions(a, b, u)
        right = [(w, k, f, np.ascontiguousarray(val.T)) for w, k, f, val in actions(b, a, u)]
        l = np.empty((n, m), np.int16)
        r = np.empty((4 * n, m // 4), np.int16) if a != b else None
        chunk = min(n, 2**18 // m)
        # Each tile covers all right words. Process two of four new left letters.
        for p in range(0, n, chunk):
            acc = np.zeros((chunk, m), np.int32)
            for x in (0, 1):
                start = p + x * n
                s = slice(start, start + chunk)
                t = slice(start // 4, (start + chunk) // 4)
                y = np.ascontiguousarray(u[a, b - 1][s])
                z = np.ascontiguousarray(u[a - 1, b][t])
                # Drop either outer letter or pair the two compatible fronts.
                v = np.maximum(
                    z.reshape(chunk // 4, 1, m // 4, 4), y.reshape(chunk // 4, 4, m // 4, 1)
                )
                v -= P
                q = u[a - 1, b - 1][t] + (D - 2 * P)
                for i, j in ((0, 1), (1, 0), (1, 2), (2, 1), (2, 3), (3, 2)):
                    np.maximum(v[:, i, :, j], q, out=v[:, i, :, j])
                v = v.reshape(chunk, m)
                idx = np.arange(start, start + chunk)
                # In a fixed fold the continuation retains the high digits.
                # In a gap action it retains the low digits. An all-fold leaves none.
                for which, k, f, val in left:
                    if which == "all":
                        z = f[s, None] + val
                    elif which == "fold":
                        z = val[idx // 4**k]
                        z += f[idx % 4**k, None]
                    else:
                        z = val[idx % 4**k]
                        z += f[idx // 4**k, None]
                    np.maximum(v, z, out=v)
                for which, k, f, val in right:
                    if which == "all":
                        z = val[s] + f
                    elif which == "fold":
                        z = val[s][:, :, None] + f
                    else:
                        z = val[s][:, None, :] + f[:, None]
                    np.maximum(v, z.reshape(chunk, m), out=v)
                acc += v
                if a != b:
                    r[s] = avg4(v.reshape(chunk, 4, -1), 1)
            # Floor each two-letter average before averaging the two groups.
            l[p : p + chunk] = acc >> 1
        # The other two draws are the jointly reflected codes.
        for p in range(0, n // 2, chunk):
            sl = slice(p, min(p + chunk, n // 2))
            l[sl] = (l[sl].astype(np.int32) + l[::-1, ::-1][sl]) >> 1
        l[n // 2 :] = l[n // 2 - 1 :: -1, ::-1]
        keep(a - 1, b, l)
        if a != b:
            r[2 * n :] = r[2 * n - 1 :: -1, ::-1]
            keep(a, b - 1, r)
    return out


def finish(h):
    """Check the alphabet symmetry used in the proof sweep and log the witness."""
    sha = hashlib.sha256()
    for a in (7, 8, 9):
        v = h[a]
        require(v.shape == (4**a, 4 ** (13 - a)) and v.dtype == np.int16, "table format")
        for block in np.array_split(v, 32):
            sha.update(block.astype("<i2", copy=False).tobytes())
        require(np.array_equal(v, v[::-1, ::-1]), "alphabet reflection")
    log("V sha256", sha.hexdigest())


def lower():
    # A smaller problem only generates a starting table. Its accuracy is irrelevant.
    h = {a: np.full((4**a, 4 ** (11 - a)), 4100, np.int16) for a in (6, 7, 8)}
    for _ in range(27):
        h = step(h, 11, 8)
    h = {a + 1: np.tile(v, (4, 4)) for a, v in h.items()}
    for iteration in range(1, 39):
        nxt = step(h, 13, 9)
        if iteration >= 17:
            slack = []
            for a in (7, 8, 9):
                # Check all rows. Widen before subtracting.
                slack.append(
                    min(
                        int((x.astype(np.int32) - y).min())
                        for x, y in zip(np.array_split(nxt[a], 32), np.array_split(h[a], 32))
                    )
                )
            log("sweep", iteration, "minimum increments", slack)
            if min(slack) >= 0:
                finish(h)
                return Q(P, D)
        h = nxt
    raise ArithmeticError("no subsolution")


def upper():
    """Check every weighted loop inequality, then the six child bounds."""
    # Grid units for adjacency and for the two activity types respectively.
    B = 10**8
    A, C, D, E, F, G = 190163861, 97603409, 101158984, 161651934, 57800365, 57732671
    w = ((A, C, D, E), (C, F, G, D), (D, G, F, C), (E, D, C, A))
    require(prod(prod(row) for row in w) >= B**16, "negative mean log weight")
    u = Q(10159432, 10**5)
    z = Q(1519349, 10**7)
    q = Q(997, 2445)
    require(u > 1 and 0 < z < 1 and u**q.numerator * z**q.denominator > 1, "upper exponent")
    bases = range(4)
    pairs = [(a, b) for a in bases for b in bases if abs(a - b) == 1]
    masks = [sum(1 << b for b in bases if abs(a - b) == 1) for a in bases]
    M = 10**10
    p = {(a, b): 82805743 if {a, b} == {1, 2} else 144551303 for a, b in pairs}
    k = z / 4
    require((k * M).denominator == 1, "grid")
    dot = int(k * M)
    # State: forbidden singles, forbidden child closers, recent singles, last symbol.
    states = [(0, 0, (), a) for a in bases]
    number = {s: i for i, s in enumerate(states)}

    def state(s):
        if s not in number:
            number[s] = len(states)
            states.append(s)
        return number[s]

    rows = []
    for blocked, ban, tail, i in states:
        row = []
        for j in bases:
            if blocked >> j & 1:
                continue
            expired = masks[tail[0]] if len(tail) == 3 else 0
            tgt = state((blocked | expired, ban | masks[j], tail[-2:] + (j,), j))
            row.append((tgt, w[i][j] * dot))
        for a, b in pairs:
            if ban >> b & 1:
                continue
            tgt = state((blocked | ban | masks[a], ban, (), b))
            row.append((tgt, w[i][a] * p[a, b]))
        rows.append(row)
    scale = 10**14
    den = M * B
    gaps = []
    # A completion includes the edge to a prescribed terminal symbol.
    for end in bases:
        base = [scale * w[s[-1]][end] * M for s in states]
        y = [0] * len(states)

        def rhs(i, base=base, y=y):
            return base[i] + sum(arc * y[j] for j, arc in rows[i])

        for _ in range(100):
            for i in reversed(range(len(states))):
                y[i] = (rhs(i) + den - 1) // den
        require(all(t > 0 and t * den >= rhs(i) for i, t in enumerate(y)), "loop supersolution")
        for a, b in pairs:
            if b != end:
                continue
            short = Q(w[a][b], B) + k * Q(sum(w[a][i] * w[i][b] for i in bases), B**2)
            short += (
                k * k * Q(sum(w[a][i] * w[i][j] * w[j][b] for i in bases for j in bases), B**3)
            )
            need = u * k * k * (Q(y[a], scale) - short)
            require(0 < need <= Q(p[a, b], M), "child supersolution")
            gaps.append(Q(p[a, b], M) - need)
    log(
        "upper states",
        len(states),
        "edges",
        sum(map(len, rows)),
        "min activity slack",
        min(gaps),
    )
    return q


if __name__ == "__main__":
    hi = upper()
    lo = lower()
    log(
        "seconds",
        round(time.monotonic() - START, 2),
        "ru_maxrss",
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    print(json.dumps({"interval": [str(lo), str(hi)]}))
