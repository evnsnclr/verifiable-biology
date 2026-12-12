"""Four-letter uniform LCS upper certificate. No input or external data.

The adaptive search is untrusted. The checks in local_proof, inspect_graph
and certify are mandatory. See README.md for the invariant and Jensen step.
The newest character is at the low end of each window. No string swap.
"""

import hashlib
import itertools
import json
import sys
import time
from fractions import Fraction as F

import numpy as np

Z = F(29, 50)
R = F(9, 8)
T = F(17, 16)
ALPHA = F(2191, 500)
U = F(677, 1000)
SIZE = 3600000

H = 9
K = 2
A = 1 << H
B = 1 << (2 * H + 1)
NS = 1 << 15
T0 = time.monotonic()


def say(*a):
    print("%7.2f" % (time.monotonic() - T0), *a, file=sys.stderr, flush=True)


def check(x):
    if not x:
        raise ValueError("check failed")


def tables():
    """Make finite tables for row updates, cuts and letter actions.
    d and e are masks of drops and equalities. g is an incoming gain.
    See local_proof for checks against the plain DP recurrence.
    """
    global nlen, eq, up, occ, order, join, translate, trunc, shorten, cost, head
    d, e = np.indices((A, A), dtype=np.uint32)
    g = 0
    up = d.copy()
    for j in reversed(range(H)):
        h = (1 ^ ((d >> j) & 1)) & (g | ((e >> j) & 1))
        up ^= (h ^ g) << j
        g = h
    up |= g << H
    nlen = np.zeros(B, np.uint32)
    eq = np.zeros((4, B), np.uint32)
    order = np.zeros(B, np.uint8)
    perms = list(itertools.permutations(range(4)))
    seqs = [p for k in range(5) for p in itertools.permutations(range(4), k)]
    extend = np.array(
        [
            [seqs.index((c,) + tuple(x for x in p if x != c)) for c in range(4)]
            for p in seqs
        ],
        np.uint8,
    )
    join = np.array(
        [
            [perms.index(tuple(dict.fromkeys(p + q + perms[0]))) for q in seqs]
            for p in seqs
        ],
        np.uint8,
    )
    translate = np.zeros((24, B), np.uint32)
    translate[:, 1] = 1
    sym = np.array([[p.index(c) for c in range(4)] for p in perms], np.uint32)
    for n in range(1, H + 1):
        s = np.arange(1 << (2 * n), 2 << (2 * n), dtype=np.uint32)
        nlen[s] = n
        order[s] = extend[order[s >> 2], s & 3]
        for c in range(4):
            eq[c, s] = (eq[c, s >> 2] << 1) | ((s & 3) == c)
        for t in range(24):
            translate[t, s] = (translate[t, s >> 2] << 2) | sym[t, s & 3]
    occ = np.zeros(4 * B, np.uint8)
    occ[:B] = np.array([sum(1 << c for c in p) for p in seqs], np.uint8)[order]
    v = np.arange(B * 2, B * 4, dtype=np.uint32)
    occ[v] = occ[v >> 2] | (1 << (v & 3))
    trunc = np.array([1 << (2 * j) for j in range(H + 2)], np.uint32)
    shorten = np.zeros((H + 2, A * 2), np.uint32)
    cost = np.zeros_like(shorten)
    head = np.zeros_like(shorten)
    for n in range(1, H + 2):
        for d in range(1 << n):
            j = min(n, H)
            while j > K and (d >> (j - 1)) & 1:
                j -= 1
            shorten[n, d] = j
            cost[n, d] = n + 2 * d.bit_count()
            head[n, d] = (d & -d).bit_length() - 1 if d else n
    say("tables ready")


def canon(x, dx, y, dy):
    """Letters of each arm in base 4 under a length marker. A separate H-bit
    field stores drops. First occurrence order in x then y determines ONE
    permutation for both words. Never transpose the arms.
    """
    p = join[order[x], order[y]]
    return (((translate[p, y].astype(np.uint64) << H) | dy) << 30) | (
        (translate[p, x] << H) | dx
    )


def unpack(keys):
    a = keys.astype(np.uint32) & ((1 << 30) - 1)
    b = (keys >> 30).astype(np.uint32)
    return a >> H, a & (A - 1), b >> H, b & (A - 1)


def cut(x, d, n):
    v = trunc[n]
    return (x & (v - 1)) | v, d & ((1 << n) - 1)


def trim(x, d, n):
    return cut(x, d, shorten[n, d])


def letters(x, d, n):
    end = trunc[head[n, d]]
    # mask before the first drop, including the extra incoming position
    return occ[(x & (end - 1)) | end]


class Index:
    """Accelerator for proposals. The final checker never uses this table.
    Hash multiplication is intentionally modulo 2^64.
    """

    def __init__(self, keys):
        self.n = n = len(keys)
        self.keys = np.append(keys, np.uint64(0))
        self.shift = 64 - (n * 3).bit_length()
        self.mask = (1 << (64 - self.shift)) - 1
        self.index = a = np.full(self.mask + 1, n, np.int32)
        ids = np.arange(n, dtype=np.int32)
        p = self.pos(keys)
        while len(p):
            a[p] = ids
            lost = a[p] != ids
            p = (p[lost] + 1) & self.mask
            ids = ids[lost]
            while len(p) and np.any(a[p] != n):
                p = (p + (a[p] != n)) & self.mask

    def pos(self, k):
        return ((k * np.uint64(11400714819323198485)) >> self.shift).astype(np.int32)

    def get(self, k):
        p = self.pos(k)
        out = self.index[p]
        mis = np.flatnonzero((out != self.n) & (self.keys[out] != k))
        p = p[mis]
        while len(mis):
            p = (p + 1) & self.mask
            q = self.index[p]
            out[mis] = q
            more = (q != self.n) & (self.keys[q] != k[mis])
            mis, p = mis[more], p[more]
        return out


def project(db, x, dx, y, dy):
    """First try the uncut key. Fall back by discarding oldest entries,
    preserving both lag statistics. All live minimum-size keys are seeded.
    """
    raw = canon(x, dx, y, dy)
    dst = db.get(raw)
    m = np.flatnonzero(dst == db.n)
    sel = m
    while len(m):
        x, dx, y, dy = x[sel], dx[sel], y[sel], dy[sel]
        a, b = nlen[x], nlen[y]
        check(np.all((a > K) | (b > K)))
        left = (b <= K) | ((a > K) & (cost[a, dx] >= cost[b, dy]))
        x, dx = trim(x, dx, a - left)
        y, dy = trim(y, dy, b - (~left))
        dst[m] = nxt = db.get(canon(x, dx, y, dy))
        sel = nxt == db.n
        m = m[sel]
    return dst, raw


def edges(keys, db):
    x, dx, y, dy = unpack(keys)
    a, b = nlen[x], nlen[y]
    for c in range(4):
        rx = up[dx, eq[c, x]]
        ry = up[dy, eq[c, y]]
        # Add to X, to Y or simultaneously to both
        for t in (0, 1, 2):
            X, D, Y, E = x, rx, y, ry
            if t != 1:
                X = (x << 2) | c
                D = ((dx if t == 0 else rx) << 1) | (t == 2)
            if t != 0:
                Y = (y << 2) | c
                E = ((dy if t == 1 else ry) << 1) | (t == 2)
            if t == 0:
                ok = (ry < A) & ((ry & 1) == 1)
            elif t == 1:
                ok = rx < A
            else:
                ok = (rx < A) & (ry < A)
            ix = np.flatnonzero(ok)
            X, D, Y, E = X[ix], D[ix], Y[ix], E[ix]
            na = a[ix] + (t != 1)
            nb = b[ix] + (t != 0)
            if t != 2:
                live = (letters(X, D, na) | letters(Y, E, nb)) != 15
                X, D, Y, E, na, nb, ix = (v[live] for v in (X, D, Y, E, na, nb, ix))
            X, D = trim(X, D, na)
            Y, E = trim(Y, E, nb)
            dst, raw = project(db, X, D, Y, E)
            tx = ((x[ix] & 3) == c).astype(np.uint8)
            ty = ((y[ix] & 3) == c).astype(np.uint8)
            cx = tx + 3 * (((x[ix] >> 2) & 3) == c).astype(np.uint8)
            cy = ty + 3 * (((y[ix] >> 2) & 3) == c).astype(np.uint8)
            rep = cx if t == 0 else cy if t == 1 else 5 + cx + cy
            yield 4 * t + c, ix, dst, raw, rep


def graph(keys):
    db = Index(keys)
    n = len(keys)
    check(np.all(db.get(keys) == np.arange(n)))
    dst = np.full((n, 12), n, np.int32)
    rep = np.full((n, 12), 14, np.uint8)
    miss = np.zeros((n, 12), np.uint64)
    for start in range(0, n, NS):
        for k, i, t, raw, r in edges(keys[start : start + NS], db):
            dst[start + i, k] = t
            rep[start + i, k] = r
            miss[start + i, k] = np.where(keys[t] == raw, 0, raw)
    return dst, rep, miss


def init():
    s = np.arange(1 << (2 * K), 2 << (2 * K), dtype=np.uint32)
    d = np.arange(1 << K, dtype=np.uint32)
    x, dx, y, dy = np.meshgrid(s, d, s, d)
    keys = np.unique(canon(x, dx, y, dy))
    x, d, y, e = unpack(keys)
    return keys[(letters(x, d, nlen[x]) | letters(y, e, nlen[y])) != 15]


def weights(z, w, alpha):
    r, t = w
    return (
        [z / 4 * r ** (i % 3) * t ** (i // 3) for i in range(5)]
        + [z * z * alpha / 16 * r ** (i % 3) * t ** (i // 3) for i in range(9)]
        + [0]
    )


def perron(dst, rep, z, w, alpha, it=28, left=True):
    """Only a proposal. Rounding and convergence do not enter the proof."""
    n = len(dst)
    p = np.array(weights(z, w, alpha))[rep]
    v = np.ones(n + 1)
    v[n] = 0
    u = np.zeros(n + 1)
    u[0] = 1
    for j in range(it):
        r = np.empty(n)
        for start in range(0, n, 131072):
            sl = slice(start, start + 131072)
            r[sl] = np.sum(v[dst[sl]] * p[sl], axis=1)
        if j == it - 1:
            say("rho", r[0] / v[0], np.min(r / v[:-1]), np.max(r / v[:-1]))
        v[:-1] = r
        if left:
            u = np.bincount(
                dst.ravel(), weights=(u[:-1, None] * p).ravel(), minlength=n + 1
            )
    return v, u


def choose(dst, rep, miss, v, u, count, z, w, alpha):
    """Group projected-away targets by key. Add states with largest
    aggregate estimated left times edge times right weight."""
    m = np.flatnonzero(miss)
    k = miss.ravel()[m]
    p = u[m // 12] * np.array(weights(z, w, alpha))[rep.ravel()[m]] * v[dst.ravel()[m]]
    del m, miss
    s = np.argsort(k, kind="stable")
    k = k[s]
    i = np.r_[0, 1 + np.flatnonzero(k[1:] != k[:-1])]
    sc = np.add.reduceat(p[s], i)
    k = k[i]
    count = min(np.count_nonzero(sc), count)
    check(count > 0)
    return k[np.argpartition(-sc, count - 1)[:count]]


def adapt(N, z, w, alpha, factor=2.0):
    keys = init()
    while len(keys) < N:
        dst, rep, miss = graph(keys)
        say(
            len(keys),
            "edges",
            np.count_nonzero(rep != 14),
            "miss",
            np.count_nonzero(miss),
        )
        v, u = perron(dst, rep, z, w, alpha, 24)
        cnt = min(N - len(keys), int(len(keys) * (factor - 1)))
        extra = choose(dst, rep, miss, v, u, cnt, z, w, alpha)
        keys = np.union1d(keys, extra)
        del v, u, extra, dst, rep, miss
    return keys


def better(keys, dst, miss, v):
    """For misses, compare alternative simultaneous suffix cuts in both axes
    using the preliminary right vector. Rank once, then freeze the graph.
    """
    db = Index(keys)
    v[-1] = np.inf
    count = 0
    for a0 in range(0, len(keys), 12000):
        r = miss[a0 : a0 + 12000].ravel()
        out = dst[a0 : a0 + 12000].ravel()
        m = np.flatnonzero(r)
        if not len(m):
            continue
        x, d, y, e = unpack(r[m])
        old = out[m]
        best = old.copy()
        first = True
        while True:
            mi = np.arange(len(x))
            X, D, Y, E = x, d, y, e
            while len(mi):
                if not first or Y is not y:
                    idx = db.get(canon(X, D, Y, E))
                    sub = v[idx] < v[best[mi]]
                    best[mi[sub]] = idx[sub]
                b = nlen[Y]
                ok = b > K
                X, D, mi = X[ok], D[ok], mi[ok]
                Y, E = trim(Y[ok], E[ok], b[ok] - 1)
            first = False
            a = nlen[x]
            ok = a > K
            if not np.any(ok):
                break
            # commit results and continue for shorter X suffixes
            count += np.count_nonzero(old[~ok] != best[~ok])
            out[m[~ok]] = best[~ok]
            m, best, old, y, e = m[ok], best[ok], old[ok], y[ok], e[ok]
            x, d = trim(x[ok], d[ok], a[ok] - 1)
        out[m] = best
        count += np.count_nonzero(old != best)
    say("changed", count)


def local_proof():
    """Finite checks for the local lemmas used in the covering induction."""
    # Scores at a cell, relative to the value at its diagonal predecessor.
    # a = after adding X, b = after adding Y, c = after adding both.
    for a, b, same in itertools.product(range(2), repeat=3):
        c = max(a, b, same)
        # A computed head cannot fall below its old value or exceed
        # the true crossed score. A computed penultimate may be lower.
        if a == c:  # delete Y, including ties
            for lower in range(a, c + 1):
                check(lower == a)
        elif b == c:  # delete X, with no competing Y deletion
            check(a == c - 1)
            for lower in range(b, c + 1):
                for penultimate in (lower - 1, lower):
                    if penultimate <= a:
                        check(lower == b and lower - penultimate == 1)
        else:
            check(same == 1 and c == 1 and a == b == 0)
            for x in range(a + 1):
                for y in range(b + 1):
                    check(x == y == 0)

    # One crossed DP cell. Old prefix scores 0 and d, updated score g
    # at the earlier prefix. Exhaust all d, g, character equality flags.
    # The 3 inputs to the max can only rise in the true row.
    for d, g, e in itertools.product(range(2), repeat=3):
        v = max(d, g, e)
        check(v - d == ((1 - d) & (g | e)))
        check(v - g == (d ^ (v - d) ^ g))
        # Stored values are >= -H. True entries after crossing are <= 1
        # relative to the old corner. Thus every error lies in 0..H+1.
        for a, b, c in itertools.product(range(H + 2), repeat=3):
            check(max(d + a, g + b, e + c) >= v)
    # Independently compute all 4^H possible drop and equality masks,
    # directly maximizing prefix scores, with a frozen left boundary.
    # Shorter rows use zero high bits of both masks.
    d = np.arange(A, dtype=np.int32)[:, None]
    e = np.arange(A, dtype=np.int32)[None, :]
    old = [np.zeros_like(d)]
    for j in range(H):
        old.append(old[-1] - ((d >> j) & 1))
    tail = old[-1]
    result = np.zeros((A, A), np.int32)
    for j in reversed(range(H)):
        val = np.maximum(np.maximum(tail, old[j]), old[j + 1] + ((e >> j) & 1))
        delta = val - tail
        check(np.all((delta == 0) | (delta == 1)))
        result += delta << j
        tail = val
    check(np.all((tail == 0) | (tail == 1)))
    check(np.array_equal(up, result + (tail << H)))
    # A letter in the initial zero plateau certifies a gain. Its
    # occurrence can be used in any later supersequence at the same score.
    prefix = (1 << head[H, d]) - 1
    check(np.all((tail == 1) == ((e & prefix) != 0)))
    # Verify every letter mask, every plateau lookup including pre-cut
    # length H+1, and each simultaneous renaming as a genuine permutation.
    for n in range(H + 2):
        check(int(trunc[n]) == 4**n)
        w = np.arange(1 << (2 * n), 2 << (2 * n), dtype=np.uint32)
        sets = np.zeros(len(w), np.uint8)
        for c in range(4):
            mask = np.zeros(len(w), np.uint32)
            for j in range(n):
                mask += (((w >> (2 * j)) & 3) == c).astype(np.uint32) << j
            sets |= (mask != 0).astype(np.uint8) << c
            if n <= H:
                check(np.array_equal(eq[c, w], mask))
        check(np.array_equal(occ[w], sets))
        for d in range(1 << n):
            r = int(head[n, d])
            check(0 <= r <= n and d % (1 << r) == 0 and (r == n or d >> r & 1))
        if n <= H:
            check(np.all(nlen[w] == n))
            for i, p in enumerate(itertools.permutations(range(4))):
                z = translate[i, w]
                check(np.all((z >> (2 * n)) == 1))
                # The newest character and the already checked shorter word.
                if n:
                    check(np.all(z >> 2 == translate[i, w >> 2]))
                    check(np.all((z & 3) == np.argsort(p)[w & 3]))
    check(int(join.max()) < 24)
    say("finite local checks passed")


def inspect_graph(keys, dst, rep):
    """Independent pass over all labels. Does not trust the hash table,
    selection strategy, convergence, or the optimizer's choice of cuts."""
    n = len(keys)
    check(np.all(keys[1:] > keys[:-1]))
    check((H, K) == (9, 2))
    start = ((4**K << H) + (1 << K) - 1) * ((1 << 30) + 1)
    check(np.any(keys == start))
    check(dst.shape == rep.shape == (n, 12))
    check(int(dst.min()) >= 0 and int(dst.max()) <= n)
    check(np.array_equal(dst == n, rep == 14))
    for block in range(0, n, NS):
        rng = slice(block, block + NS)
        x, d, y, e = unpack(keys[rng])
        for word, bits in ((x, d), (y, e)):
            m = nlen[word]
            check(
                np.all(
                    (m >= K) & (m <= H) & ((word >> (2 * m)) == 1) & ((bits >> m) == 0)
                )
            )
        check(np.all(canon(x, d, y, e) == keys[rng]))
        for col in range(12):
            op, c = divmod(col, 4)
            ux = up[d, eq[c, x]]
            uy = up[e, eq[c, y]]
            if op == 0:
                valid = (uy < A) & (uy % 2 == 1)
                X, D, Y, E = 4 * x + c, 2 * d, y, uy
            elif op == 1:
                valid = ux < A
                X, D, Y, E = x, ux, 4 * y + c, 2 * e
            else:
                valid = (ux < A) & (uy < A)
                X, D, Y, E = 4 * x + c, 2 * ux + 1, 4 * y + c, 2 * uy + 1
            where = np.flatnonzero(valid)
            if op != 2:
                masks = letters(X[where], D[where], nlen[x[where]] + (op == 0))
                masks |= letters(Y[where], E[where], nlen[y[where]] + (op == 1))
                valid[where[masks == 15]] = False
            target = dst[rng, col]
            check(np.array_equal(valid, target != n))
            # Verify *simultaneous* relabeling of a pair of retained suffixes.
            tx, td, ty, te = unpack(keys[target[valid]])
            a = nlen[tx]
            b = nlen[ty]
            check(np.all(a <= nlen[x[valid]] + (op != 1)))
            check(np.all(b <= nlen[y[valid]] + (op != 0)))
            Xr = X[valid] % (1 << (2 * a)) + (1 << (2 * a))
            Yr = Y[valid] % (1 << (2 * b)) + (1 << (2 * b))
            check(np.all(D[valid] % (1 << a) == td))
            check(np.all(E[valid] % (1 << b) == te))
            perm = join[order[Xr], order[Yr]]
            check(np.all(translate[perm, Xr] == tx))
            check(np.all(translate[perm, Yr] == ty))
            # Independently read lag one and lag two from the source words.
            code = 5 * (op == 2)
            for mult, den in ((1, 1), (3, 4)):
                if op != 1:
                    code = code + mult * ((x[valid] // den) % 4 == c)
                if op != 0:
                    code = code + mult * ((y[valid] // den) % 4 == c)
            check(np.all(rep[rng, col][valid] == code))
    say(
        "checked all transitions",
        len(keys),
        "states",
        int(np.count_nonzero(rep != 14)),
        "edges",
    )


def certify(dst, rep, v):
    # Ceil each rational edge weight onto a common grid. A row with
    # these larger coefficients proves the desired inequality.
    scale = 10**9
    w = weights(Z, (R, T), ALPHA)
    coeff = [-(-int(q.numerator) * scale // int(q.denominator)) for q in w]
    check(all(0 <= q <= F(i, scale) for i, q in zip(coeff, w)))
    check(coeff[-1] == 0 and min(coeff[:-1]) > 0)
    check(len(v) == len(dst) + 1 and v.dtype == np.int64 and v[-1] == 0)
    lo, hi = int(v[:-1].min()), int(v.max())
    check(0 < lo <= hi <= 2**31)
    check(max(scale, 12 * max(coeff)) * hi < 2**63)
    table = np.array(coeff, np.int64)
    slack = 2**63
    for i in range(0, len(dst), NS):
        s = slice(i, min(i + NS, len(dst)))
        lhs = (table[rep[s]] * v[dst[s]]).sum(axis=1, dtype=np.int64)
        slack = min(slack, int((scale * v[s] - lhs).min()))
    check(slack > 0)
    say("integer checks passed: range", lo, hi, "minimum slack", slack, "scale", scale)
    check(
        0 < Z < 1 and R >= 1 and T >= 1 and Z * R * T <= 1 and ALPHA > 1 and 0 < U < 1
    )
    # (Z^2 ALPHA^U sqrt(R T))^(2q) > 1, only integer powers.
    q, p = U.denominator, U.numerator
    check(Z ** (4 * q) * ALPHA ** (2 * p) * (R * T) ** q > 1)
    check(U < F(67877819, 10**8))
    say("endpoint comparison passed", U)


def compute():
    tables()
    local_proof()
    keys = adapt(SIZE, 0.58, (1.125, 1.0625), 4.382, 2.1)
    dst, rep, miss = graph(keys)
    say("proposed graph", len(keys))
    z, w, a = float(Z), (float(R), float(T)), float(ALPHA)
    v, _ = perron(dst, rep, z, w, a, 40, False)
    better(keys, dst, miss, v)
    del miss
    inspect_graph(keys, dst, rep)
    v, _ = perron(dst, rep, z, w, a, 86, False)
    check(np.all(np.isfinite(v)) and v.max() > 0)
    vals = np.rint(v * (2**31 / v.max())).astype(np.int64)
    certify(dst, rep, vals)
    for name, obj in [
        ("keys", keys),
        ("edges", dst),
        ("weights", rep),
        ("vector", vals),
    ]:
        say(name, hashlib.sha256(memoryview(obj)).hexdigest())
    return keys, dst, rep, vals


if __name__ == "__main__":
    compute()
    print(json.dumps({"interval": ["0", str(U)]}))
