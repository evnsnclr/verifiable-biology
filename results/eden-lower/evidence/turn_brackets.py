"""Check the six-flag bracket expansion with independent exact scalar products."""
from fractions import Fraction
from itertools import product
from math import prod
import random
import runpy
import sys


def verify(candidate, centers, mark, times, exp):
    turn_count = len(centers)

    def active(k):
        return 0 <= k < turn_count and centers[k] is not None

    def link(k, j):
        return active(k) and active(j) and centers[k] == centers[j]

    def endpoint(k):
        if not active(k):
            return False
        left, right = link(k - 2, k), link(k, k + 2)
        return (left != right) or (not left and not right and mark[k])

    def explicit_brackets():
        for k in range(turn_count):
            if not active(k) or link(k - 2, k):
                continue
            j = k
            factor = Fraction(1)
            while True:
                if endpoint(j):
                    factor += 1 - exp[j] * exp[j + 1]
                else:
                    factor += times[j] + times[j + 1]
                if not link(j, j + 2):
                    break
                j += 2
            yield factor

    maps_to = candidate["options"]
    pending = [1, 0, 0, 0, 0, 0]
    for h in range(turn_count + 1):
        values = (1, times[h], 1 - exp[h], exp[h])
        weights = [0] * 6
        for state, weight in enumerate(pending):
            previous, current = state % 3, state // 3
            if not weight or (current and not link(h - 2, h)):
                continue
            older = maps_to(True, previous, active(h - 1), endpoint(h - 1))
            newer = maps_to(False, current, active(h), endpoint(h))
            for (old_out, left), (new_out, right) in product(older, newer):
                following = new_out + (3 * old_out if link(h - 1, h + 1) else 0)
                weights[following] += weight * values[left] * values[right]
        pending = weights
    assert pending[1:] == [0] * 5
    assert pending[0] == prod(explicit_brackets()), (centers, mark, pending, list(explicit_brackets()))


def main():
    candidate = runpy.run_path(sys.argv[1], run_name="lower_candidate")
    rng = random.Random(20261211)
    profiles = [
        [0], [0, None, 0], [0, None, 0, None, 0], [0, 1, 0, 1, 0, 1],
        [None, 1, 0, 1, 0, 1], [0, 1, 0, None, 0, 1, 0], [None, 1, None, 1, None, 1]
    ]
    for _ in range(1000):
        profiles.append([rng.choice((None, None, 0, 1, 2)) for _ in range(rng.randint(1, 30))])
    for centers in profiles:
        mark = [bool(rng.randrange(2)) for _ in centers]
        times = [Fraction(rng.randint(1, 40), rng.randint(1, 10)) for _ in range(len(centers) + 1)]
        exp = [Fraction(rng.randint(1, 19), 20) for _ in times]
        verify(candidate, centers, mark, times, exp)
    print(f"Exact six-flag weights matched scalar chain products on {len(profiles)} profiles.")


if __name__ == "__main__":
    main()
