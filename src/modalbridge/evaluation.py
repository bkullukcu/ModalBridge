"""Offline agreement with unique archive labels for one-to-one assignments.

Use evaluate_interval(left_ids, right_ids, match_modes(left, right)["pairs"])
once per interval. Pass the resulting counts to summarize_intervals. Labels
describe archive continuity, which need not represent physical identity.
"""
from collections import Counter
from numbers import Integral

__all__ = ["evaluate_interval", "summarize_intervals"]


def _labels(values):
    values = tuple(values)
    for item in values:
        if isinstance(item, bool) or not (
            isinstance(item, Integral) or isinstance(item, str) and item.strip()
        ):
            raise ValueError("Use integer or nonblank string labels")
    if len(set(values)) != len(values):
        raise ValueError("Labels must be unique within each record")
    return values


def _index(i, n):
    if isinstance(i, bool) or not isinstance(i, Integral) or not 0 <= i < n:
        raise ValueError("Expected a valid zero-based index")
    return int(i)


def evaluate_interval(reference_labels, candidate_labels, pairs):
    """Return additive counts. Include every reference, with None for rejection.

    Input pairs are mappings with reference and candidate indices. Ambiguous
    accepted pairs count as links. Reorder the mappings freely, keeping the
    original indices. Label types must be consistent across both records.
    """
    left, right = _labels(reference_labels), _labels(candidate_labels)
    refs, used = set(), set()
    agreements = 0
    for pair in pairs:
        i = _index(pair["reference"], len(left))
        if i in refs:
            raise ValueError("Repeated reference")
        refs.add(i)
        if pair["candidate"] is None:
            continue
        j = _index(pair["candidate"], len(right))
        if j in used:
            raise ValueError("Repeated candidate")
        used.add(j)
        agreements += int(left[i] == right[j])
    if len(refs) != len(left):
        raise ValueError("Provide an explicit decision for every reference")
    k = len(used)
    continuing = len(set(left).intersection(right))
    return dict(references=len(left), links=k, continuing=continuing,
                agreements=agreements, disagreements=k-agreements,
                missed=continuing-agreements, floor=max(k-continuing, 0),
                missed_floor=max(continuing-k, 0),
                excess=min(k, continuing)-agreements)


def summarize_intervals(intervals):
    """Sum evaluate_interval results before computing pooled fractions.

    Undefined fractions are None. Opposing count differences in two intervals
    must not cancel each other when accumulating the floors.
    """
    total = Counter()
    keys = evaluate_interval([], [], [])
    for counts in intervals:
        if counts.keys() != keys.keys():
            raise ValueError("Expected counts from evaluate_interval")
        total.update(counts)
    if not total:
        raise ValueError("At least one interval is required")
    n, k = total["references"], total["links"]
    return dict(total, coverage=k/n if n else None,
                disagreement_fraction=total["disagreements"]/k if k else None)
