"""Apply the four-contact improvement to a local copy of TheBeems' PR #208.

Usage: python3 -I reconstruct.py PATH_TO_ORIGINAL PATH_FOR_NEW_FILE
Only the replacement lines are included. Ranges count from zero, stop excluded.
No downloads, imports of the input program, or execution of that program.
"""
from hashlib import sha256
from pathlib import Path
import sys

BASE = "d61e9b30de16f7790f4e4dbe46531e67d872860a13aa0c4a25f08234821894d8"
RESULT = "298bf6e41b3bd2883e434922128b23a020fb386b5a8989e2e1aa449008f09837"
EDITS = [
    (0, 1, '"""Four-contact middle-gap lower bound on the axial exponential first-passage metric.\n\nTransfer and rational row certification adapted from TheBeems (PR #208),\nwith credit to the earlier PR #179 and the transfer work cited there."""\n'),
    (5, 6, ''),
    (8, 9, ''),
    (16, 17, """THETA = Fraction(1506339, 500000)
"""),
    (19, 20, """FEE_PAIRS = ((8, 0), (8, 1), (9, 0), (9, 1), (10, 0), (10, 1), (12, 1), (14, 1),
             (12, 0), (14, 0))
"""),
    (69, 71, '    """Count rational exponent rates, fees and remaining K(t) factors."""\n    n = len(vertices)\n    original = np.zeros(n, dtype=np.int16)\n'),
    (72, 73, """    fees = np.zeros((n, len(FEE_PAIRS)), dtype=np.int8)
"""),
    (84, 86, """            combined = np.zeros(len(rows), dtype=np.bool_)
            # In a four-contact middle gap the constraint pays a second penalty.
"""),
    (87, 88, """                cross = np.flatnonzero(crosses)
                cross_rows = rows[cross]
"""),
    (92, 94, """                is_middle = has_two_left & has_two_right
                four = cross[is_middle]
                four_rows = rows[four]
                all_four = neighbors[is_middle]
                a = np.argmax(all_four, axis=1)
                b = LENGTH - np.argmax(all_four[:, ::-1], axis=1)
                span = j[four] - i
                # Within this intersection every edge charged for the ordinary
                # long gap sees all four contacts, and can pay a single K(2S).
                joint = ((span >= 4) & (span <= 9) &
                         (a >= j[four] - (mid+1)) & (b <= i + (mid+1)))
                combined[four[joint]] = True
                half_rate = np.where(span[joint] == 4, 12, 14)
                enveloped[four_rows[joint]] += 2 * half_rate
                ordinary_anchor = ((i == mid) | (j[four] == LENGTH))[joint]
                fees[four_rows[joint][ordinary_anchor], FEE_SLOT[half_rate[ordinary_anchor], 0]] += 1

                # Otherwise cover the extra K(S) by an envelope if at least
                # three straddling rows normally see all four contacts.
                visible_first = np.maximum(i, b - (mid+1))
                visible_last = np.minimum(j[four]-1, a + mid)
                retained = visible_last - visible_first + 1
                assert retained.min(initial=1) >= 1
                use_fee = ~joint & (retained >= 3)
                bonus_slope = np.select([retained == 3, retained <= 5], [8, 9], default=10)
                enveloped[four_rows[use_fee]] += bonus_slope[use_fee]
                bonus_anchor = use_fee & (visible_first == mid)
                fees[four_rows[bonus_anchor], FEE_SLOT[bonus_slope[bonus_anchor], 0]] += 1
                original[four_rows[~joint & ~use_fee]] += 1
            valid = crosses & ~combined & (j-i >= 4)
"""),
    (166, 167, """        assert np.all((0 <= scaled_rate) & (scaled_rate < 512))
"""),
    (168, 169, """        keys = (keys << 9) + scaled_rate
"""),
    (171, 173, """            assert np.all((0 <= fee) & (fee < 8))
            keys = (keys << 3) + fee
"""),
    (286, 288, """            counts.append(item & 7)
            item >>= 3
"""),
    (290, 292, """        scaled_rate = item & 511
        item >>= 9
"""),
    (323, 324, """        v[:n] += 1e-09
"""),
    (377, 378, """def lower_endpoint():
"""),
    (383, 656, """    t = (X - 1)/(X + 1)
    log_lower = sum(2*t**(2*j+1)/(2*j+1) for j in range(48))
    log_upper = log_lower + 2*t**97/(97*(1-t*t))
    unrounded_baseline_upper = log_upper / Fraction("3.0127")
    scale = 10**10
    scaled = log_lower * scale / THETA
    endpoint = Fraction(scaled.numerator // scaled.denominator, scale)
    if endpoint <= unrounded_baseline_upper:
        raise ArithmeticError("claimed endpoint must improve on the unrounded PR #208 bound")
    return str(endpoint)
"""),
    (659, 662, """    print(json.dumps({"interval": [lower_endpoint(), "0.503"]}))
"""),
]


def rebuild(source):
    if sha256(source).hexdigest() != BASE:
        raise ValueError("Expected the original run.py from PR #208, commit a2526d6")
    lines = source.splitlines(keepends=True)
    for start, stop, replacement in reversed(EDITS):
        lines[start:stop] = [replacement.encode("utf-8")]
    result = b"".join(lines)
    if sha256(result).hexdigest() != RESULT:
        raise ValueError("Reconstruction differs from the tested program")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: reconstruct.py ORIGINAL NEW")
    contents = rebuild(Path(sys.argv[1]).read_bytes())
    with Path(sys.argv[2]).open("xb") as dest:
        dest.write(contents)
    print(RESULT, sys.argv[2])
