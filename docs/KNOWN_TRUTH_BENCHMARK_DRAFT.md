# Independent known-truth benchmark (draft extraction from PR #4)

Run: python examples/validation_benchmark.py --output validation_output --seeds 40

The benchmark includes a deliberately absent counterpart and correlated distractor. Report coverage, false accepts, false rejections, correct rejections and error among accepted. Fixed default costs are not calibrated and do not guarantee abstention. Synthetic ground truth is distinct from physical modal truth; no real-data archive, new measurement or superiority claim is included. This extraction retains the benchmark and scaling scripts/tests from PR #4 exactly. Sensor frames and real-data/provenance are intentionally excluded for separate review. Re-run after decision-layer changes, using identical seeds and predeclared thresholds. AI-assisted integration; no local pytest in connector.
