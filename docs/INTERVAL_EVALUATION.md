# Evaluating partial matches against archive identifiers

Use the same physical measurement directions and a common coordinate frame
on both sides. The following small example uses synthetic vectors.

```python
import numpy as np
from modalbridge import ModeSet, match_modes
from modalbridge.evaluation import evaluate_interval, summarize_intervals

ids = ("A|Z", "B|Z", "C|Z")
x = np.eye(3, 2, dtype=complex)
a = ModeSet([10, 20], x, ids)
b = ModeSet([20, 10], x[:, ::-1], ids)
result = match_modes(a, b)
counts = evaluate_interval(["a", "b"], ["b", "c"], result["pairs"])
assert counts["links"] == 2 and counts["continuing"] == 1
assert counts["floor"] == 1 and counts["excess"] == 0
print(summarize_intervals([counts]))
```

Pass labels in the order of each record's mode columns. Use unique integer
or nonblank string identifiers within each record. Keep the same type for a
given identifier across records. Supply explicit None candidates when
rejecting a reference. An accepted ambiguous link still counts as a link.

For K links, L shared identifiers and A equal-label links, the link
disagreement count K-A and the missed continuation count L-A have floors
max(K-L,0) and max(L-K,0). The shared excess is min(K,L)-A. Gates can
prevent reaching these unrestricted floors. Sum per-interval counts before
computing pooled fractions. With no links the disagreement fraction is
undefined (None). The archive supplies a comparison convention, not proof
of physical identity. This diagnostic never chooses links or sets thresholds.
