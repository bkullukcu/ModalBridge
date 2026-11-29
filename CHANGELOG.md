# Changelog

## Unreleased — ambiguity under column competition

- `match_modes` now also flags a pair as `ambiguous` when another reference competes for the
  same candidate. Each matched pair reports a new `global_margin` (increase of the optimal
  assignment cost when the pair is forbidden) next to the existing row-local `margin`.
  Previously, two nearly identical references (e.g. repeated modes of a symmetric structure)
  competing for one candidate produced a confident `matched` status.
- Behaviour change: some pairs previously reported as `matched` are now `ambiguous`.

## Unreleased — README figures and documentation

- Added a synthetic complex-MAC matrix and a correspondence plot with an explicitly unmatched reference.
- Added a standalone figure regeneration script, a short FAQ and figure validation tests.
- Matching and DOF audit algorithms retained.


## 0.9.2 — release candidate

- Standardized CSV and NumPy input conversion with explicit schemas.
- Added validation of input units, identifiers and output provenance.
- Prepared a standalone repository with installation examples and tests.

Earlier development revisions were maintained privately; this is the first proposed GitHub release.
