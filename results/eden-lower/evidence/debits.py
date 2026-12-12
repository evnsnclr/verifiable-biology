"""Coordinate oracle for four-contact rates and full-path chord-time conflicts."""
import collections
import random
import runpy
import sys
from pathlib import Path

import numpy as np


STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))
FEE_PAIRS = ((8, 0), (8, 1), (9, 0), (9, 1), (10, 0), (10, 1), (12, 1), (14, 1), (12, 0), (14, 0))
COUNTS = collections.Counter()


def add(point, step):
    return (point[0] + step[0], point[1] + step[1])


def is_adjacent(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def opposite(a, b, c):
    if a[0] == c[0] or a[1] == c[1]:
        return None
    return (a[0] + c[0] - b[0], a[1] + c[1] - b[1])


def analyze(path):
    index = {p: i for i, p in enumerate(path)}
    assert len(index) == len(path) and all(is_adjacent(a, b) for a, b in zip(path, path[1:]))
    contacts = collections.defaultdict(list)
    for i, coordinate in enumerate(path):
        for step in STEPS:
            contacts[add(coordinate, step)].append(i)
    for h in range(8, len(path) - 9):
        lower, upper = h - 8, h + 9
        window = path[lower:upper + 1]
        assert len(window) == 18
        fees = collections.Counter()
        exponent = 0
        product = 0
        assignment = {}

        def debit(x, y, why):
            assert x <= h < y and y - x >= 3 and is_adjacent(path[x], path[y]), (path, h, x, y, why)
            edge = (x, y)
            assert edge not in assignment, (path, h, edge, assignment, why)
            assignment[edge] = why
            COUNTS[why] += 1

        for x in range(lower, h + 1):
            for y in range(h + 1, upper + 1):
                if y - x < 3 or not is_adjacent(path[x], path[y]):
                    continue
                if y - x > 7:
                    if h < x + 2 and opposite(*path[x:x + 3]) == path[y]:
                        continue
                    if h >= y - 2 and opposite(*path[y - 2:y + 1]) == path[x]:
                        continue
                debit(x, y, "direct")

        for k in (h - 1, h):
            center = opposite(*path[k:k + 3])
            w = index.get(center)
            if w is None or k - 5 <= w <= k + 7:
                continue
            if w > k + 7:
                debit(k, w, "turn")
            else:
                debit(w, k + 2, "turn")

        neighborhood = {add(a, step) for a in window for step in STEPS}
        for center in neighborhood:
            full_index = index.get(center)
            if full_index is not None and lower <= full_index <= upper:
                continue
            present = [i for i in contacts[center] if lower <= i <= upper]
            left, right = [i for i in present if i <= h], [i for i in present if i > h]
            if not left or not right:
                continue
            i, j = left[-1], right[0]
            assert not any(i < k < j for k in contacts[center])
            span = j - i
            middle = len(left) == len(right) == 2
            joint = False
            if middle:
                a, b = left[0], right[1]
                common_low, common_high = j - 9, i + 9
                joint = 4 <= span <= 9 and a >= common_low and b <= common_high
                if joint:
                    assert span in (4, 6) and lower < a < b < upper
                    assert full_index is None, (path, h, center, present)
                    exponent += 2 * (12 if span == 4 else 14)
                    if h == max(i, j - 9):
                        fees[(12 if span == 4 else 14, 0)] += 1
                    COUNTS[f"joint external {span}"] += 1
                else:
                    first = max(i, b - 9)
                    last = min(j - 1, a + 8)
                    width = last - first + 1
                    assert first <= h <= last
                    if width < 3:
                        product += 1
                    else:
                        rate = 8 if width == 3 else 9 if width in (4, 5) else 10
                        exponent += rate
                        if h == first:
                            fees[(rate, 0)] += 1
                    if full_index is not None:
                        if full_index > upper:
                            assert b == upper and full_index == b + 1
                            debit(a, full_index, "bonus chord unseen terminal")
                        else:
                            assert a == lower and full_index == a - 1
                            debit(full_index, b, "bonus chord unseen initial")
                    else:
                        COUNTS["nonjoint external"] += 1
            if not joint and span >= 4:
                if full_index is not None:
                    if full_index > upper:
                        debit(i, full_index, "ordinary chord")
                    else:
                        debit(full_index, j, "ordinary chord")
                if span == 16:
                    product += 1
                    continue
                assert span <= 14
                width = min(span, 18 - span)
                third_common = span <= 9 and sum(j - 9 <= k <= i + 9 for k in present) >= 3
                if width == 4:
                    rate = 12 if third_common else 8
                elif width == 6:
                    rate = 14 if third_common else 9
                else:
                    rate = 10
                exponent += rate
                if h == max(i, j - 9):
                    fees[(rate, int(len(present) >= 3))] += 1

        yield [x + 64*y for x, y in window], (product, exponent, tuple(fees[key] for key in FEE_PAIRS))


def examples():
    prefix = [(0, y) for y in range(14, 0, -1)]
    at_i = [(1, 1), (1, 0)]
    d4_to_j = [(2, 0), (2, -1), (1, -1), (0, -1)]
    d6_to_j = [(2, 0), (3, 0), (3, -1), (2, -1), (1, -1), (0, -1)]
    short_to_b = [(-1, -1), (-1, 0)]
    long_to_b = [(0, -2), (-1, -2), (-2, -2), (-2, -1), (-2, 0), (-1, 0)]
    suffix = [(-1, y) for y in range(1, 13)]
    for movement in (d4_to_j, d6_to_j):
        yield prefix + at_i + movement + short_to_b + suffix
    external = prefix + at_i + d4_to_j + long_to_b + suffix
    yield external
    endpoint_center = prefix + at_i + d4_to_j + long_to_b + [(0, 0)]
    yield endpoint_center
    yield list(reversed(endpoint_center))


def random_walk(rng):
    path = [(0, 0)]
    used = set(path)
    for _ in range(rng.randrange(20, 45)):
        permitted = [add(path[-1], step) for step in STEPS if add(path[-1], step) not in used]
        if not permitted:
            break
        nxt = rng.choice(permitted)
        path.append(nxt)
        used.add(nxt)
    return path


def main():
    module = runpy.run_path(sys.argv[1], run_name="lower_candidate")
    feature = module["extra_detours"]
    rng = random.Random(20261211)
    all_paths = list(examples()) + [random_walk(rng) for _ in range(1700)]
    rows = [row for path in all_paths for row in analyze(path)]
    windows, expected = zip(*rows)
    vec = np.asarray(windows, dtype=np.int16)
    vec -= vec[:, :1]
    product, exponent, fees = feature(vec, 8)
    got = [(int(k), int(a), tuple(map(int, fs))) for k, a, fs in zip(product, exponent, fees)]
    for idx, (lhs, rhs) in enumerate(zip(got, expected)):
        assert lhs == rhs, (idx, windows[idx], lhs, rhs)
    assert all(COUNTS[key] for key in ("joint external 4", "joint external 6", "turn",
                                      "bonus chord unseen terminal", "bonus chord unseen initial"))
    print(f"agreed on {len(rows):,} rows from {len(all_paths):,} full paths")
    for key, value in sorted(COUNTS.items()):
        print(f"{key}: {value:,}")


if __name__ == "__main__":
    main()
