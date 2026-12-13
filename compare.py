"""Calculate attainable McNemar tests for binary outcomes from aggregate counts."""

import argparse
from fractions import Fraction

from paired_audit import exact, fmt, spans


def bounds(strata, alpha=Fraction(1, 20)):
    """Each triple is (group size, A successes, B successes) on disjoint groups."""
    alpha = Fraction(str(alpha))
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie strictly between zero and one")
    n = gap = lower = upper = 0
    for size, a, b in strata:
        if not all(type(x) is int for x in (size, a, b)):
            raise ValueError("all counts must be integers")
        if not (0 <= a <= size and 0 <= b <= size):
            raise ValueError("each success count must lie between zero and group size")
        n += size
        gap += a - b
        low, high = spans(size, a, b)
        lower += low
        upper += high
    if not n:
        raise ValueError("at least one item is required")
    g = abs(gap)
    p_lo, p_hi = exact(g, lower), exact(g, upper)
    answer = {
        "items": n,
        "difference_A_minus_B": gap,
        "H_min": lower,
        "H_max": upper,
        "p_min": fmt(p_lo),
        "p_max": fmt(p_hi),
    }
    if p_hi < alpha:
        answer["decision"] = "always below alpha"
    elif p_lo >= alpha:
        answer["decision"] = "never below alpha"
    else:
        left, right = 0, (upper - lower) // 2
        while left + 1 < right:
            mid = (left + right) // 2
            if exact(g, lower + 2 * mid) < alpha:
                left = mid
            else:
                right = mid
        answer.update(
            decision="depends on overlap",
            last_H_below=lower + 2 * left,
            first_H_at_or_above=lower + 2 * right,
        )
    return answer


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--group",
        action="append",
        type=int,
        nargs=3,
        required=True,
        metavar=("N", "A", "B"),
        help="repeat for disjoint strata, using final correct counts",
    )
    ap.add_argument(
        "--alpha", default="0.05", help="strict threshold, decimal or fraction"
    )
    args = ap.parse_args()
    try:
        for key, value in bounds(args.group, args.alpha).items():
            print(f"{key} = {value}")
    except (ValueError, ZeroDivisionError) as e:
        ap.error(str(e))
