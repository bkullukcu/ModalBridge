"""Regression: two references competing for one candidate must not look confident.

Before this fix, match_modes only compared a pair against alternatives in the
same reference row. When two nearly identical references (e.g. a repeated or
closely spaced mode pair of a symmetric plate) competed for a single
candidate, the winner was reported as 'matched' with a large row margin even
though the assignment could flip with a negligible cost change.
"""
import numpy as np
import pytest

from modalbridge.core import ModeSet, match_modes

IDS = ("P01|X", "P02|Y", "P03|Z", "P04|X")


def _shape(*values):
    return np.asarray(values, complex)


def test_two_references_competing_for_one_candidate_are_ambiguous():
    s = _shape(1.0, 0.5j, -0.3, 0.8)
    s_almost = s + _shape(0.0, 0.0, 0.0, 1e-3)
    reference = ModeSet([100.0, 100.2], np.column_stack([s, s_almost]), IDS)
    candidate = ModeSet([100.1], s[:, None], IDS)

    result = match_modes(reference, candidate)
    matched = [p for p in result["pairs"] if p["candidate"] is not None]

    assert len(matched) == 1
    pair = matched[0]
    # Row-local margin alone is large (the only row alternative is abstention) ...
    assert pair["margin"] > 0.5
    # ... but forbidding the pair lets the other reference take over almost for free.
    assert pair["global_margin"] == pytest.approx(0.0, abs=1e-2)
    assert pair["status"] == "ambiguous"


def test_unique_correspondence_keeps_matched_status_and_large_global_margin():
    s0 = _shape(1.0, 0.0, 0.0, 0.0)
    s1 = _shape(0.0, 1.0, 0.0, 0.0)
    reference = ModeSet([50.0, 120.0], np.column_stack([s0, s1]), IDS)
    candidate = ModeSet([51.0, 118.0], np.column_stack([2j * s0, -s1]), IDS)

    pairs = match_modes(reference, candidate)["pairs"]

    assert [p["status"] for p in pairs] == ["matched", "matched"]
    assert all(p["global_margin"] >= 0.5 for p in pairs)


def test_unmatched_pairs_report_no_global_margin():
    s0 = _shape(1.0, 0.0, 0.0, 0.0)
    s1 = _shape(0.0, 1.0, 0.0, 0.0)
    reference = ModeSet([50.0], s0[:, None], IDS)
    candidate = ModeSet([50.0], s1[:, None], IDS)

    pair = match_modes(reference, candidate)["pairs"][0]

    assert pair["status"] == "unmatched"
    assert pair["global_margin"] is None
