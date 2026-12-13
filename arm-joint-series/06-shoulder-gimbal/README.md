# 06 · Shoulder Two-Axis Gimbal Demonstrator

An unloaded, shoulder-inspired tabletop mechanism with a fixed base yoke, a nested ring and a pointer. Two perpendicular pivot axes intersect 39 mm above the tabletop. The outer axis is fixed to the base; the inner axis moves with the gimbal ring. The linkage is not an anatomical shoulder model, patient device or load-rated mount.

## Contents and nominal fit

- The base, ring and pointer each export as one STEP solid and one closed STL mesh.
- Four individually placed pin files show the same nominal headed pin design at the four pivot locations. Pin shafts are Ø5.00 × 14 mm, with Ø8.50 × 3 mm heads. Treat them as hardware placeholders: no threads, grooves or retention clips are modeled.
- The nominal bore diameter is Ø5.40 mm, giving 0.40 mm nominal diametral clearance around a Ø5.00 mm shaft. The ring has a nominal 1 mm side gap to each yoke cheek; the pointer has a nominal 1 mm gap to each front/rear ring rail.
- All part files use common neutral assembly coordinates; import with transforms unchanged to reconstruct the assembly. STEP is specified in millimeters; import STL coordinates as millimeters. Reorient separate STL files as needed when planning a print.
- `model.py` is editable CadQuery source. Run `python model.py` from this folder with the shared CadQuery dependencies to regenerate the geometry and digital checks. `parts(outer_deg, inner_deg)` returns a static CAD pose. This function does not enforce a safe range.

## Verification and limitations

The STEP solids were reimported and compared against their original volumes. The STL surfaces were checked for closed, consistently oriented edges. The nominal geometry was checked for solid overlap for all nine combinations of −20°, 0° and +20° about each pivot. This is a discrete geometric check, not a continuous interference sweep, a structural simulation or measured range of motion.

If prototyped, first verify actual pin and bore diameters with gauges. Check ±20° poses on the unloaded bench and record where motion binds or where play is noticeable. Validate a positive pin-retention solution and mechanical stops before relying on repeated demonstrations. Do not use this design on a person.

## Project files

- [One-page project report](project-report.pdf)
- [Technical drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
