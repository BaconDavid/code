"""Check the first split of the 17-row PLMView example, using only local data.

Run python3 scut_scale_check.py. Uses NumPy, or the system LAPACK on macOS.
The input is the exported similarity matrix, after residue-level alignment.
"""
import csv
from math import sqrt
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None


def left_svd(matrix):
    if np is not None:
        u, s, _ = np.linalg.svd(matrix, full_matrices=False)
        return s.tolist(), u[:, 1].tolist()

    # Default macOS LAPACK interface, column-major, 32-bit integer indices.
    import ctypes as ct
    import ctypes.util

    lib = ct.CDLL(ct.util.find_library("lapack"))
    rows, cols = len(matrix), len(matrix[0])
    assert rows >= cols
    integer, real = ct.c_int, ct.c_double
    data = (real * (rows * cols))(*(n for col in zip(*matrix) for n in col))
    singular = (real * cols)()
    left = (real * (rows * cols))()
    info = integer()
    worksize = 8 * rows * cols
    ref = ct.byref
    lib.dgesvd_(b"S", b"N", ref(integer(rows)), ref(integer(cols)),
                data, ref(integer(rows)), singular, left, ref(integer(rows)),
                (real * 1)(), ref(integer(1)), (real * worksize)(),
                ref(integer(worksize)), ref(info))
    if info.value != 0:
        raise RuntimeError("LAPACK dgesvd failed", info.value)
    return list(singular), list(left[rows:2 * rows])


def first_split(rows, factor):
    if factor == "CS":
        features = [r[1::2] for r in rows]
    elif factor == "RBF":
        features = [r[::2] for r in rows]
    else:
        features = [[x if j % 2 else x * factor for j, x in enumerate(r)] for r in rows]
    columns = [sum(col) for col in zip(*features)]
    degrees = [sum(row) for row in features]
    m = [[x / sqrt(d * c) if d * c else 0 for x, c in zip(row, columns)]
         for d, row in zip(degrees, features)]
    s, u = left_svd(m)
    # For repeated top singular values, taking the second vector is ambiguous.
    if abs(s[0] - s[1]) < 1e-10:
        return s, None, degrees.count(0)
    ordered = sorted(u)
    a, b = max(zip(ordered, ordered[1:]), key=lambda pair: pair[1] - pair[0])
    threshold = (a + b) / 2
    group = [v < threshold for v in u]
    if sum(group) > len(group) / 2:
        group = [not entry for entry in group]
    return s, group, degrees.count(0)


def main():
    file = Path(__file__).parent / "official" / "R.csv"
    with file.open(newline="") as f:
        reader = csv.reader(f)
        assert next(reader) == ["sequence", "long_RBF", "long_CS", "short_RBF", "short_CS"]
        scores = {row[0]: [max(0., float(x)) for x in row[1:]] for row in reader}
    assert len(scores) == 17
    for drop in (False, True):
        names = [n for n in scores if not drop or n not in ("short", "long")]
        print("Rows", len(names))
        for k in ("RBF", "CS", .01, .05, .06, .065, .066, .07, .1, .5, 1., 2., 10.):
            s, group, zeros = first_split([scores[n] for n in names], k)
            label = k if isinstance(k, str) else f"RBF x{k:g} + CS"
            if group is None:
                desc = f"non-unique second vector, {zeros} zero rows"
            else:
                desc = ", ".join(n for n, yes in zip(names, group) if yes)
            print(f"{label:19s} sigma2 {s[1]:.6f}   {desc}")


if __name__ == "__main__":
    main()
