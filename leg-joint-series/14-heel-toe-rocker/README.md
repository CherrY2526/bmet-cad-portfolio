# 14 · Heel-to-Toe Rocker Demonstrator

Low-force tabletop comparison of a curved and flat contact profile. This is dummy geometry, not a footwear or mobility product. It must not be worn, used with a patient, or used to support a person.

## What is modeled

- **Comparison track:** 140 × 86 × 5 mm, with five recessed marks every 20 mm centered between the contact lanes.
- **Curved rocker:** 80 × 26 × 18 mm envelope. Its underside is a cylindrical R75 mm profile spanning an 80 mm longitudinal chord, with approximately 11.56 mm end rise from the neutral center contact plane. The radius is not a human measurement.
- **Flat control:** Equal outer dimensions and no cylindrical underside. The two blocks are not designed to have equal mass or inertia.

## Possible bench check

With gentle hand placement and a test angle checked independently, use clean transfer paper or removable marking film to compare contact positions at −15°, 0°, and +15°. Repeat three times per block with a fixed reference and record whether the sample slid. The marks between lanes do not register a block mechanically. This is not a physical test result, force measurement, or gait analysis.

## Files and CAD checks

STEP and STL are positioned in the nominal review scene. Import parts separately in millimeters and orient each part for printing if desired. The STL file units are implicit. Run `python model.py` with CadQuery to rebuild STEP, STL, and `geometry-checks.json`. Software verified STEP solid reimport, closed oriented STL meshes, and no solid penetration for sampled ideal rocker poses. PLA is a proposed material only.

## Project files

- [One-page project report](project-report.pdf)
- [Dimensioned drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
