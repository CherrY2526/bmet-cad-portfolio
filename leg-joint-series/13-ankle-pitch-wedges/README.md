# 13 · Ankle Pitch Wedge Set

A simple tabletop fixture for presenting a flat, unloaded dummy foot at three defined toe-up pitch angles. Pitch runs along the length of the part, in the sagittal plane of the dummy model. This is not a wearable, anatomical joint simulator, patient tool, or load-rated part.

## Files

| Part | Quantity | Purpose |
|---|---:|---|
| `locator-base.step` / `.stl` | 1 | Recess locates the selected wedge; side scoops give a finger gap for removal. |
| `wedge-00deg.step` / `.stl` | 1 | Flat reference. |
| `wedge-05deg.step` / `.stl` | 1 | Intermediate toe-up position. |
| `wedge-10deg.step` / `.stl` | 1 | Steepest toe-up position, shown in assembled views. |
| `dummy-plate.step` / `.stl` | 1 | Flat rectangular dummy-foot sample in the +10° displayed pose. |

The three inserts are alternatives: seat only one at a time. The positive X end is the toe. The display uses the base, +10° insert, and dummy plate only; the other two inserts intentionally share the same base coordinates. To generate other dummy plate poses, use `sample(0)` or `sample(5)` from `model.py`. STEP uses millimeters; select mm in an STL importer. Run `python model.py` with CadQuery 2.7 to regenerate the models and digital geometry checks.

## Design and limits

The recess is 0.60 mm larger than the insert footprint along each plan axis, or 0.30 mm clearance per side when centered. The planar wedge gives full nominal face contact under the centered dummy sample. No clamp retains the sample; the setup assumes a stationary horizontal bench and an unloaded sample that does not slide. None of the files use dimensions from a physical prosthesis or a human foot.

Before any claim about fit or positioning repeatability, measure the printed pitch with an independent zeroed angle gauge. Remove and replace the selected insert ten times, record each result, and report spread and worst deviation from nominal. The proposed pitch inspection target is ±0.30°, not a measured tolerance.

## Project files

- [One-page project report](project-report.pdf)
- [Dimensioned drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
