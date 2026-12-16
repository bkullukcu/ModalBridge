---
title: ModalBridge
emoji: 📐
colorFrom: blue
colorTo: gray
sdk: static
app_file: index.html
license: mit
short_description: Complex MAC and vibration response correspondence
---
# ModalBridge Interactive Explorer

A browser-based, synthetic demonstration of complex response-shape correspondence. It illustrates the methods in [ModalBridge v0.9.2](https://github.com/bkullukcu/ModalBridge), by Berkay Kullukcu and Dina Hannebauer.

## Use
Adjust shared physical DOF count, minimum MAC, frequency gate, frequency weight, unmatched cost and ambiguity margin. Inspect the MAC matrix, frequency correspondence and assignment audit. Export the current results as CSV. Candidate rows are permuted and aligned by physical identifiers. Default settings recover three matches and one unmatched reference.

## Scope
The synthetic QR fixture follows the repository example (seed 13); the JavaScript engine computes complex MAC and exhaustive global one-to-one assignment for this small fixture. The Python package uses SciPy linear assignment. Uniform weights only; no coordinate registration, arbitrary experimental input, CMIF or DOF-resampling uncertainty. A correspondence is not proof of eigenmode identity or damage. The row-local ambiguity margin is not a probability.

## Reproduction
Open `index.html` in a browser. To regenerate `data.js` and the reference cases, run `python generate_fixture.py` with NumPy and SciPy installed. Run `node test_engine.js` to compare against the generated reference cases. Exact ties may be resolved differently by enumeration and SciPy. The first n sorted shared DOFs are used for sensitivity demonstrations.

## Citation
- [GitHub](https://github.com/bkullukcu/ModalBridge)
- [CITATION.cff](https://github.com/bkullukcu/ModalBridge/blob/main/CITATION.cff)
- [Existing software archive DOI](https://doi.org/10.5281/zenodo.23661623) (not a DOI for this Space)

MIT license. Synthetic data only. Original experimental data and third-party documents retain their own rights.

## Maintenance
The Space payload is maintained in the linked GitHub repository under `huggingface/space/`. Changes are synchronized from the current `main` branch after successful CI. The Space contains only the explicitly documented synthetic demonstration assets.
