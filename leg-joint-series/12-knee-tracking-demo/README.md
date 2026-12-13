# 12 · Knee Tracking Demonstrator

A hand-operated tabletop model for comparing a planar four-bar mechanism with a single-pivot hinge. It is **not a model of knee anatomy, a prosthesis, a patient aid, or a load-rated part**. CAD was AI-assisted; only nominal digital checks have been done.

## Parts

| Part | Count | Function |
|---|---:|---|
| Two-pivot base | 1 | Holds the two fixed axes A and D, 55 mm apart |
| Input and output links | 1 each | Guide moving pivots B and C with unequal pitches: 30 and 36 mm |
| Trace coupler | 1 | Connects B–C at 45 mm pitch and carries a Ø3 mm witness hole |
| Base and upper pivot pins | 2 each | Locate the stacking axes and can be removed; not captive |

STEP and STL parts share the same reference frame in a 63° demonstration pose. Use mm when importing an STL. Use CadQuery to run `python model.py` and regenerate exports and the QA JSON. Four separate pin meshes denote their respective assembled positions; paired pins share geometry. The two plate stages have a nominal 1 mm gap. Proposed base pitch inspection target: 55.00 ±0.20 mm, unverified.

## How to compare the paths

The left pivot A defines the reference origin. A point riding on a fixed-axis hinge centered at A would keep a constant radius from A. The witness point on this coupler changes its distance from A as both upper pivots move. To check the difference physically, fix a camera directly over a reference grid, use only slow hand motion, and track the witness center over repeat trials. Log spread and differences from a reference arc. Keep fingers clear of closing gaps. The model's pins are not retained; a future revision could investigate captive hardware and guards.

The movement checks are eight **discrete nominal CAD poses** at input angles between 35° and 105°. They do not set travel limits and do not substitute for a continuous clearance check, a print fit test, or physical validation.

## Project files

- [One-page project report](project-report.pdf)
- [Dimensioned drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
