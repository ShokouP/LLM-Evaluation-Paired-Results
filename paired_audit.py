"""Reproduce all numerical claims from the listed cells, with exact integer counts.
Requires only Python 3.9+ and its standard library. No external files, network or models.
"""

import csv
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb
from pathlib import Path

OUT = Path(__file__).resolve().parent / "results"


def save(fn, headers, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / fn).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def classif(lo, hi):
    return (
        "all below 0.05"
        if hi < F(1, 20)
        else "none below 0.05"
        if lo >= F(1, 20)
        else "depends on overlap"
    )


def counts(n, tick, scale):
    """Allow rounding in either direction at an exact midpoint."""
    return range(
        max(0, -(-(2 * tick - 1) * n // (2 * scale))),
        min(n, (2 * tick + 1) * n // (2 * scale)) + 1,
    )


def spans(n, a, b):
    assert 0 <= a <= n and 0 <= b <= n
    return abs(a - b), min(a + b, 2 * n - a - b)


@cache
def exact(g, h):
    """Exact two-sided equal-tail McNemar value. H is the number of discordant observations."""
    g = abs(g)
    assert h >= g and (h - g) % 2 == 0
    if g <= 1:
        return F(1)
    return F(sum(comb(h, i) for i in range((h - g) // 2 + 1)), 1 << (h - 1))


def increasing(g, h0, h1):
    """All reachable two-sided p's as H increases in steps of 2."""
    if g <= 1:
        for h in range(h0, h1 + 1, 2):
            yield h, F(1)
        return
    p = exact(g, h0)
    for h in range(h0, h1 + 1, 2):
        yield h, p
        k = (h - g) // 2
        p += F(comb(h, k + 1) - comb(h, k), 1 << (h + 1))


def fmt(p):
    return f"{float(p):.12g}"


def disc():
    # DISC v1, Appendix J, Table 13. See README.md. Counts of repaired and damaged items.
    n = 198
    (correct,) = counts(n, 753, 1000)
    assert correct == 149
    wrong = n - correct
    arms = {
        "DISC": (18, 10),
        "Self-Refine": (13, 13),
        "CoVe": (17, 28),
        "CoVe+DISC prompts": (19, 35),
    }
    cells = []
    possible = []
    for (a, (u, v)), (b, (x, y)) in combinations(arms.items(), 2):
        aa = correct + u - v
        bb = correct + x - y
        g = abs(aa - bb)
        h0, h1 = map(sum, zip(spans(wrong, u, x), spans(correct, v, y)))
        hlo, hhi = spans(n, aa, bb)
        pmin, pmax = exact(g, h0), exact(g, h1)
        qmin, qmax = exact(g, hlo), exact(g, hhi)
        vals = list(increasing(g, h0, h1))
        assert all(exact(g, h) == p for h, p in vals)
        assert {h for h, p in vals} == {
            u + x - 2 * i + v + y - 2 * j
            for i in range(max(0, u + x - wrong), min(u, x) + 1)
            for j in range(max(0, v + y - correct), min(v, y) + 1)
        }
        for h, p in vals:
            possible.append(
                [
                    a,
                    b,
                    h,
                    (h + aa - bb) // 2,
                    (h - aa + bb) // 2,
                    str(p),
                    fmt(p),
                    p < F(1, 20),
                ]
            )
        cells.append(
            [
                a,
                b,
                u,
                v,
                x,
                y,
                aa,
                bb,
                aa - bb,
                h0,
                h1,
                fmt(pmin),
                fmt(pmax),
                classif(pmin, pmax),
                hlo,
                hhi,
                fmt(qmin),
                fmt(qmax),
                classif(qmin, qmax),
            ]
        )
    save(
        "shared_initial.csv",
        [
            "A",
            "B",
            "repair_A",
            "damage_A",
            "repair_B",
            "damage_B",
            "final_A",
            "final_B",
            "difference",
            "H_min",
            "H_max",
            "p_min",
            "p_max",
            "status",
            "unstratified_H_min",
            "unstratified_H_max",
            "unstratified_p_min",
            "unstratified_p_max",
            "unstratified_status",
        ],
        cells,
    )
    save(
        "possible_pairs.csv",
        ["A", "B", "H", "A_only", "B_only", "p_fraction", "p_decimal", "p_below_0.05"],
        possible,
    )
    for cell in cells:
        print(*cell[:2], *cell[8:14], cell[17])
    # Two explicit reconstructions with identical per-method counts.
    toys = []
    for label, fix, damage in [
        ("nested", set(range(1, 14)), set(range(50, 63))),
        ("disjoint", set(range(19, 32)), set(range(60, 73))),
    ]:
        base = set(range(50, 199))
        a = (base - set(range(50, 60))) | set(range(1, 19))
        b = (base - damage) | fix
        assert (len(base), len(a), len(b)) == (149, 157, 149)
        assert (len(a - base), len(base - a), len(b - base), len(base - b)) == (
            18,
            10,
            13,
            13,
        )
        for key in range(1, 199):
            toys.append([label, key, int(key in base), int(key in a), int(key in b)])
    save(
        "synthetic_witnesses.csv",
        ["scenario", "synthetic_id", "initial", "DISC", "Self-Refine"],
        toys,
    )
    # Independent sanity check of possible disagreements by brute force on small binary strings.
    for m in range(1, 8):
        observed = {}
        for x, y in product(range(2**m), repeat=2):
            observed.setdefault((bin(x).count("1"), bin(y).count("1")), set()).add(
                bin(x ^ y).count("1")
            )
        for pair, values in observed.items():
            l, h = spans(m, *pair)
            assert set(range(l, h + 1, 2)) == values


def blinded():
    # Beam Search ... Text-to-SQL v1, Table 2. Two accuracies (in thousandths),
    # then two win counts reserved for rechecking. No other column used.
    series = [
        (139, 113, 73, 46),
        (203, 159, 103, 57),
        (238, 201, 115, 77),
        (245, 248, 95, 98),
        (351, 299, 116, 62),
        (482, 348, 204, 66),
        (502, 403, 183, 81),
        (505, 450, 154, 97),
        (445, 441, 57, 53),
        (516, 469, 104, 55),
        (549, 489, 113, 51),
        (562, 513, 122, 71),
        (600, 601, 32, 33),
        (648, 615, 67, 33),
        (662, 628, 73, 37),
        (654, 640, 65, 51),
    ]
    n = 1034
    out = []
    for i, (a, b, win, loss) in enumerate(series):
        feasible = []
        for x, y in product(counts(n, a, 1000), counts(n, b, 1000)):
            g = abs(x - y)
            l, h = spans(n, x, y)
            feasible.append((exact(g, l), exact(g, h), x - y, l, h))
        lo = min(t[0] for t in feasible)
        hi = max(t[1] for t in feasible)
        p = exact(abs(win - loss), win + loss)
        assert any(
            diff == win - loss and l <= win + loss <= h
            for _, __, diff, l, h in feasible
        )
        assert lo <= p <= hi
        out.append(
            [
                ["0.5B", "1.5B", "3B", "7B"][i // 4],
                2 ** (i % 4),
                fmt(lo),
                fmt(hi),
                classif(lo, hi),
                win,
                loss,
                fmt(p),
                p < F(1, 20),
            ]
        )
    save(
        "hidden_columns_check.csv",
        [
            "model_size",
            "budget",
            "p_min",
            "p_max",
            "from_rounded_accuracies",
            "beam_only",
            "sampling_only",
            "restored_p",
            "restored_p_below_0.05",
        ],
        out,
    )
    print(
        "Text-to-SQL",
        len(out),
        sum(t[-1] for t in out),
        sum(t[4] == "depends on overlap" for t in out),
        sum(t[4] == "all below 0.05" for t in out),
        sum(t[4] == "none below 0.05" for t in out),
    )


def multimodal():
    # MI-MMSearch v1, Table 3, single-position omissions. Only the displayed margins.
    out = []
    for n, full, masked in [(144, 7013, [3400, 3070]), (97, 6391, [2870, 3470, 2970])]:
        lower = max(0, full - sum(masked))
        upper = min(full, 10000 - max(masked))
        out.append(
            [
                n,
                full / 100,
                " | ".join(str(x / 100) for x in masked),
                lower / 100,
                upper / 100,
                fmt(F(lower, full)),
                fmt(F(upper, full)),
            ]
        )
    save(
        "margins_only.csv",
        [
            "n_label",
            "full_percent",
            "masked_percent",
            "lower_joint_pp",
            "upper_joint_pp",
            "lower_conditional",
            "upper_conditional",
        ],
        out,
    )
    print(out)


if __name__ == "__main__":
    disc()
    blinded()
    multimodal()
