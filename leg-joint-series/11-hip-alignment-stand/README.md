# 11 · Hip Abduction Alignment Stand

A passive, single-axis bench demonstrator of lateral swing in a fixed frontal plane. A dummy thigh pointer swings left and right past a fixed five-mark arc. Use the larger center mark as the zero reference; the smaller pairs correspond to nominal ±15° and ±30°. The mark angles are fixture coordinates, not human range-of-motion values. This is not sized to any existing prosthetic prototype or patient.

## Files and intent

- Four placed STEP/STL pairs: stand and scale, pointer, spacer, and a headed pivot pin model. The files share neutral assembly coordinates; import unchanged to reconstruct the assembly. STEP is in millimeters and STL needs millimeter import units.
- Editable CadQuery source: `model.py`. Run `python model.py` with the shared CadQuery dependencies to regenerate exports and digital checks. The source’s optional angle parameter previews a static pose; it is not a limit or a fixture rating.
- The 110 × 80 × 8 mm base has four Ø4.5 mm bench mounting holes in a 94 × 64 mm pattern. Pivot center is 96 mm above the tabletop. Ø6.4 mm bores receive a nominal Ø6.0 mm shaft. A separate 4 mm spacer offsets the pointer from the fixed scale.
- Reference marks are shallow pockets centered on R63 mm. The pointer tip lies on R57 mm, leaving 6 mm to each aligned mark center in the front projection (not a 3D standoff). Read the scale head-on: the pointer and marks lie in different planes, so side viewing introduces parallax.
- PLA is a candidate for an unloaded FDM mockup, not a tested material specification. The proposed Ø6.40 ± 0.15 mm bore tolerance is unverified. The modeled pin has a head but no clip, cotter, nut or threads.

## Verification and next bench check

The four exported STEP files reimported as valid solids and matched source volumes. All four STL meshes have closed, consistently oriented edges. Exact solid intersections found no overlap at five marked angles; at each pose the modeled pointer aligns radially with the corresponding mark. No full travel sweep, physical test, strength analysis or calibration was performed.

For a supervised low-force bench trial, first confirm the bore/pin fit and add suitable positive pin retention. Compare each indicated angle with a separate angle gauge. Record repeated returns to zero from both directions and check whether axle play or parallax dominates the observed error. Never place this model on a person.

## Project files

- [One-page project report](project-report.pdf)
- [Dimensioned drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
