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

def test_loser_of_column_competition_flagged_and_audit_agrees():
    from modalbridge.audit import global_assignment_margins
    s=_shape(1,.5j,-.3,.8)
    a=ModeSet([100,100.2],np.column_stack([s,s+_shape(0,0,0,1e-3)]),IDS)
    b=ModeSet([100.1],s[:,None],IDS)
    pairs=match_modes(a,b)["pairs"]
    loser=next(p for p in pairs if p["candidate"] is None)
    assert loser["status"]=="unmatched"  # preserve status contract
    assert loser["competing_candidate"]==0
    assert loser["competition_gap"]<.05
    gaps=global_assignment_margins(a,b)
    for p,g in zip(pairs,gaps):
        assert g["global_gap"]==pytest.approx(p["alternative_cost_gap"])


def test_shared_solver_against_exhaustive_partial_assignments():
    import itertools
    from modalbridge.core import _assignment_diagnostics
    rng=np.random.default_rng(20261208)
    for n,m in [(2,2),(3,2),(2,3),(4,4)]:
        for _ in range(50):
            cost=rng.integers(0,8,(n,m))/10
            valid=rng.random((n,m))>.25
            dummy=.6
            candidates=[]
            for p in itertools.product(range(-1,m),repeat=n):
                real=[j for j in p if j>=0]
                if len(real)!=len(set(real)):continue
                if any(j>=0 and (not valid[i,j] or cost[i,j]>=dummy) for i,j in enumerate(p)):continue
                value=sum(dummy if j<0 else cost[i,j] for i,j in enumerate(p))
                candidates.append((p,value))
            best=min(value for _,value in candidates)
            actual=_assignment_diagnostics(cost,valid,dummy)
            selected=tuple(-1 if j>=m else j for j,_,_ in actual)
            actual_value=sum(dummy if j<0 else cost[i,j] for i,j in enumerate(selected))
            assert actual_value==pytest.approx(best)
            for i,(j,gap,_) in enumerate(actual):
                alternatives=[value for p,value in candidates if p[i]!=selected[i]]
                if not alternatives:
                    assert gap is None
                else:
                    assert gap==pytest.approx(min(alternatives)-best,abs=1e-12)


def test_local_conflict_is_not_global_assignment_ambiguity():
    # Physical real-valued unit shapes embedded in four common DOFs.
    # Angles are known analytically: MAC = cos(angle difference)^2.
    def shapes(degrees):
        angle=np.deg2rad(degrees)
        return np.vstack([np.cos(angle),np.sin(angle),np.zeros((2,len(angle)))])
    reference=ModeSet([100.,100.],shapes([0.,-20.]),IDS)
    candidate=ModeSet([100.,100.],shapes([-5.,20.]),IDS)
    result=match_modes(reference,candidate)
    first,second=result['pairs']
    assert [first['candidate'],second['candidate']]==[1,0]
    cost00=np.sin(np.deg2rad(5))**2
    cost01=np.sin(np.deg2rad(20))**2
    cost10=np.sin(np.deg2rad(15))**2
    # Candidate 1 is inadmissible for reference 1 (40 degree difference).
    # If edge (0,1) is forbidden, the best alternative gives candidate 0 to
    # reference 0 and assigns reference 1 its private abstention dummy.
    assert first['margin']==pytest.approx(cost00-cost01)
    assert first['global_margin']==pytest.approx(cost00+.6-cost01-cost10)
    assert first['status']=='ambiguous'  # preserve conservative public status
    assert first['local_preference_conflict'] is True
    assert first['global_assignment_ambiguous'] is False
    assert second['local_preference_conflict'] is False


def test_global_ambiguity_flag_includes_both_competing_references():
    s=_shape(1,.5j,-.3,.8)
    a=ModeSet([100.,100.2],np.column_stack([s,s+_shape(0,0,0,1e-3)]),IDS)
    b=ModeSet([100.1],s[:,None],IDS)
    pairs=match_modes(a,b)['pairs']
    assert all(p['global_assignment_ambiguous'] for p in pairs)
    assert next(p for p in pairs if p['candidate'] is None)['local_preference_conflict'] is None
