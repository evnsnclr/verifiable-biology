"""Rebuild the 1573/4000 certificate using an independent bitboard model."""

import ast
import hashlib
import json
import lzma
import sys
from base64 import b85decode
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path


COL0 = sum(1 << (16*x) for x in range(16))
P = 1573
Q = 4000


def cells(board):
    while board:
        low = board & -board
        yield low
        board ^= low


def normalized(board):
    if board == 0:
        return 0
    lowest_offset = (board & -board).bit_length() - 1
    board >>= lowest_offset & ~15
    while not (board & COL0):
        board >>= 1
    return board


def order_key(board):
    return tuple(bit.bit_length()-1 for bit in cells(board))


def rotate(board):
    # x -> -y, y -> x, staying within a 16x16 positive coordinate frame.
    result = 0
    for index in order_key(board):
        x, y = divmod(index, 16)
        result |= 1 << (16*(15-y) + x)
    return normalized(result)


def reflect(board):
    # Reflect in the y direction before removing the net translation.
    result = 0
    for index in order_key(board):
        result |= 1 << (index ^ 15)
    return normalized(result)


def images(board):
    board = normalized(board)
    if board.bit_count() <= 1:
        return {board}
    partner = reflect(board)
    result = {board, partner}
    for _ in range(3):
        board = rotate(board)
        partner = rotate(partner)
        result.update((board, partner))
    return result


def neighbors(board):
    # Ignore y-wraparound for cells on a frame edge.
    return ((board << 16) | (board >> 16)
            | ((board & ~(COL0 << 15)) << 1) | ((board & ~COL0) >> 1))


def make_family():
    # Construct translation classes first, leaving rotations and reflections distinct.
    fixed = {1}
    counts = [len(fixed)]
    for _ in range(9):
        expanded = set()
        for board in fixed:
            padded = board << 17
            for edge in cells(neighbors(padded) & ~padded):
                expanded.add(normalized(padded | edge))
        fixed = expanded
        counts.append(len(fixed))
    assert counts == [1, 2, 6, 19, 63, 216, 760, 2725, 9910, 36446], counts

    # Enumerate the raw submasks directly in a single representative window per orbit.
    free_windows = 0
    subset_boards = set()
    while fixed:
        board = fixed.pop()
        orbit = images(board)
        fixed.difference_update(orbit)
        free_windows += 1
        subset = board
        while subset:
            subset_boards.add(normalized(subset))
            subset = (subset - 1) & board
    assert free_windows == 4655, free_windows
    print(f"fixed={counts} free_windows={free_windows} distinct_submasks={len(subset_boards)}", flush=True)

    # Build a reverse lookup with every orientation, and recover the public witness order.
    orbit_representative = {0: 0}
    while subset_boards:
        board = subset_boards.pop()
        orbit = images(board)
        best = min(orbit, key=order_key)
        subset_boards.difference_update(orbit)
        orbit_representative.update(dict.fromkeys(orbit, best))
    shapes = sorted(set(orbit_representative.values()) - {0},
                    key=lambda board: (board.bit_count(), order_key(board)))
    assert len(shapes) == 147966, len(shapes)
    print(f"family={len(shapes)} orbit_orientations={len(orbit_representative)-1}", flush=True)
    return shapes, orbit_representative


def read_witness(candidate, shape_count):
    # Parse two literal assignments from the verifier; none of its code runs here.
    payload = {}
    for statement in ast.parse(candidate.read_text()).body:
        if isinstance(statement, ast.Assign) and isinstance(statement.targets[0], ast.Name):
            name = statement.targets[0].id
            if name in {"WITNESS", "WITNESS_SHA256"}:
                payload[name] = ast.literal_eval(statement.value)
    raw = lzma.decompress(b85decode("".join(payload["WITNESS"].split())))
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == payload["WITNESS_SHA256"], digest
    values = []
    cursor = 0
    while cursor < len(raw):
        unsigned = shift = 0
        while True:
            octet = raw[cursor]
            cursor += 1
            unsigned += (octet % 128) << shift
            if octet < 128:
                break
            shift += 7
        values.append(-(unsigned + 1)//2 if unsigned % 2 else unsigned//2)

    assert values[0] == shape_count
    equality = values[1:shape_count+1]
    row_count = values[shape_count+1]
    first = shape_count + 2
    assert len(values) == first + 3*row_count
    deltas = values[first:first+row_count]
    sites = values[first+row_count:first+2*row_count]
    weights = values[first+2*row_count:]
    print(f"decoded_digest={digest} bytes={len(raw)} inequality_count={row_count}", flush=True)
    return equality, zip(deltas, sites, weights, strict=True)


def generator_terms(board):
    # In the vacancy basis chi_D, for the drift of f = 1-chi_board.
    for cell in cells(board):
        yield board, Q
        yield board ^ cell, -Q
        for outside in cells(neighbors(cell) & ~board):
            yield board, P
            yield board | outside, -P


def cylinder_terms(board, prescribed):
    # chi_H times product(1-chi_{t}) over prescribed occupied cells t.
    vacant = board ^ prescribed
    occupied_subset = prescribed
    while True:
        yield vacant | occupied_subset, (-1)**occupied_subset.bit_count()
        if not occupied_subset:
            break
        occupied_subset = (occupied_subset - 1) & prescribed


def crosses(board):
    # Saturate each component using bitboard dilation.
    remaining = board
    components = 0
    while remaining:
        cluster = remaining & -remaining
        while True:
            enlarged = cluster | (neighbors(cluster) & remaining)
            if enlarged == cluster:
                break
            cluster = enlarged
        remaining ^= cluster
        components += 1
    return components


def rebuild(shapes, lookup, candidate):
    equality, cylinders = read_witness(candidate, len(shapes))
    vacancy = Counter()
    extra = set()

    def representative(board):
        board = normalized(board)
        if board not in lookup:
            extra.add(board)
            lookup[board] = min(images(board), key=order_key)
        return lookup[board]

    for board, weight in zip(shapes, equality, strict=True):
        if weight:
            padded = board << 17
            row = Counter()
            for window, coefficient in generator_terms(padded):
                row[window] += coefficient
            for window, coefficient in row.items():
                vacancy[representative(window)] += weight * coefficient

    cumulative = inequality_count = 0
    for delta, code, weight in cylinders:
        cumulative += delta
        assert delta >= 0 and 0 <= cumulative < len(shapes)
        assert weight >= 0
        board = shapes[cumulative]
        window = tuple(cells(board))
        first, second = divmod(code, 17)
        assert 1 <= first <= len(window) and 0 <= second <= len(window) and first != second
        occupied = window[first-1]
        if second:
            occupied |= window[second-1]
        if weight:
            inequality_count += 1
            for subset, coefficient in cylinder_terms(board, occupied):
                vacancy[representative(subset)] -= Q * weight * coefficient

    # chi_D = 1 - f_D; every row vanishes at the all-vacant state.
    assert sum(vacancy.values()) == 0
    residual = {board: -weight for board, weight in vacancy.items() if board and weight}
    print(f"nonzero_equalities={sum(bool(weight) for weight in equality)} "
          f"nonzero_cylinders={inequality_count} extra_orientations={len(extra)} "
          f"nonzero_coefficients={len(residual)}", flush=True)
    return residual


def calculate_margin(residual):
    edge = Fraction(Q, 4*P)
    pair = Fraction(Q, Q + 4*P)
    margin = Fraction(0)
    for board, coeff in residual.items():
        size = board.bit_count()
        components = crosses(board)
        if size == 1:
            bound = 1
        elif coeff < 0:
            bound = components + (size - components)*edge
        elif size > components:
            bound = 1 + edge
        else:
            bound = 1 + pair
        margin += coeff*bound
    return margin


def submasks(board):
    subset = board
    while True:
        yield subset
        if not subset:
            break
        subset = (subset - 1) & board


def truth_table():
    # Cases include disconnected A, boundaries with multiple arrows entering A,
    # a cycle, and sites appearing in both original window and internal neighbor lists.
    shapes = (
        [(2, 2)],
        [(2, 2), (2, 3)],
        [(2, 2), (2, 4)],
        [(2, 2), (3, 3)],
        [(2, 2), (2, 3), (3, 2), (3, 3)],
        [(1, 2), (2, 1), (2, 3), (3, 2)],
        [(2, 2), (2, 3), (2, 4), (3, 2), (2, 1)],
    )
    generator_checks = cylinder_checks = 0
    for shape in shapes:
        board = sum(1 << (16*x+y) for x, y in shape)
        shape_cells = tuple(cells(board))
        neighborhood = board | neighbors(board)
        g_terms = list(generator_terms(board))
        for occupied in submasks(neighborhood):
            before = bool(occupied & board)
            direct = 0
            for x, y in shape:
                center = 1 << (16*x+y)
                after = bool((occupied ^ center) & board)
                if occupied & center:
                    rate = Q
                else:
                    adjacent_count = sum(bool(occupied & (1 << (16*u+v))) for u, v in
                                         ((x-1, y), (x+1, y), (x, y-1), (x, y+1)))
                    rate = P * adjacent_count
                direct += rate * (after - before)
            symbolic = sum(value for window, value in g_terms if not (window & occupied))
            assert direct == symbolic, (shape, occupied, direct, symbolic)
            generator_checks += 1
        for size in (1, 2):
            for selected in combinations(shape_cells, size):
                prescribed = sum(selected)
                c_terms = list(cylinder_terms(board, prescribed))
                for occupied in submasks(board):
                    symbolic = sum(value for window, value in c_terms if not (window & occupied))
                    assert symbolic == (occupied == prescribed), (shape, occupied, prescribed)
                    cylinder_checks += 1
    print(f"truth_table_generator={generator_checks} truth_table_cylinders={cylinder_checks}", flush=True)


def main(candidate):
    truth_table()
    shapes, lookup = make_family()
    coefficients = rebuild(shapes, lookup, candidate)
    normalized = [(order_key(shape), coefficient) for shape, coefficient in coefficients.items()]
    matrix_bytes = json.dumps(sorted(normalized), separators=(",", ":")).encode()
    margin = calculate_margin(coefficients)
    print(f"residual_sha256={hashlib.sha256(matrix_bytes).hexdigest()} margin={margin}")
    assert margin == Fraction(896666596375180, 4047329) and margin > 0


if __name__ == "__main__":
    main(Path(sys.argv[1]))
