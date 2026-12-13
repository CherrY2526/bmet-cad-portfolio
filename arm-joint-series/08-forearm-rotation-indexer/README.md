# 08 · Forearm Rotation Indexer

A passive tabletop model of continuous axial rotation with four repeatable indexing positions. It illustrates one idea behind pronation/supination, not two-bone forearm anatomy. Educational, low-force, non-wearable and non-clinical.

## Files

- `indexer-stand.step` / `.stl`: base and both coaxial supports in one body
- `indexer-rotor.step` / `.stl`: shaft, index disk, and knob in one body
- `indexer-pin.step` / `.stl`: removable locating pin
- `model.py`: editable, named CadQuery dimensions; run with Python and CadQuery 2.7
- `geometry-checks.json`: digitally checked STEP and STL, with sampled clearance in nominal geometry

Files use their installed coordinates so they can be overlaid. CAD dimensions are in mm; select mm in an STL importer. For physical fabrication the parts would need independent positioning, print orientation, and fit trials.

## How it works

The stand establishes a common axis without a linkage or actuator. With the pin out, the rotor can be hand turned. At four nominal positions 90° apart, a disk hole aligns with the fixed support hole and accepts the pin from the knob side. This is a locating feature, not a load-rated lock or an end stop. The rotor is not restrained axially: first remove the pin, then the rotor can slide out toward the knob. Keep loose parts and pinch areas away from people and do not use on a body.

CAD checks do not establish manufactured fit. A first bench trial would record the angle after ten independent resets to the same index position and report the observed spread without claiming accuracy beyond the angle gauge.

## Project files

- [One-page project report](project-report.pdf)
- [Technical drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
