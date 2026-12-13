# 07 · Elbow Flexion Stop Hinge

This CadQuery tabletop model represents **one axis** of elbow flexion. A peg underneath the moving link runs in an annular slot in the fixed link. The two rounded ends of the slot act as stops. It is AI-assisted educational CAD, not a brace, medical device, safety stop, or load-rated design.

| Part | Qty | Role |
|---|---:|---|
| Fixed track link | 1 | Carries the curved guide slot and lower pivot bore |
| Moving stop link | 1 | Carries the integral Ø5 mm peg and upper pivot bore |
| Pivot pin | 1 | Locates the axis; unretained and removable from above |

The STEP and STL parts share a coordinate system in the 50° display pose. The angle is defined from a moving link pointing directly away from the fixed handle (opposite link axes). STEP geometry is in mm; select mm when importing STL. The slot-end centers span 0–120°, but clearance and fabrication change the exact contact angles. Ø7.6 mm shaft in Ø8.0 mm bore and Ø5.0 peg in 5.6 mm slot are illustrative gaps, not validated fits. Slot width 5.60 ±0.15 mm is a proposed inspection target only.

Run `python model.py` with CadQuery to regenerate the exports and clearance checks. Six discrete positions at 0°, 30°, 50°, 60°, 90°, and 120° show no fixed/moving overlap at nominal CAD dimensions. The 3° beyond-end checks intentionally show interference with the stop. This is not a full tolerance, load, dynamic, or pinch assessment.

For a low-force bench check only, measure angle at both stops over ten cycles and record min/max and perceptible play or wear. A controlled pin retention feature and a shielded pinch gap would be useful next steps. No prints, FEA, or clinical testing were performed.

## Project files

- [One-page project report](project-report.pdf)
- [Technical drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
