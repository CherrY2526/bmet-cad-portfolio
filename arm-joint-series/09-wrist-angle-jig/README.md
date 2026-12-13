# 09 · Wrist Angle Measurement Jig

Two-piece, tabletop CAD demonstrator of planar dummy wrist motion. It is not wearable and is not intended for patients, anatomical range-of-motion measurements, or loaded use.

## Demonstration

- Place the dummy pointer over the peg. Line up its tip with a mark while looking straight down. The long center mark is 0°, the outer long marks are −45° and +45°, and the intervening marks are 15° apart. Positive is counterclockwise from above.
- The marks are visual references, not detents or motion stops. The pointer lifts off the peg, which means it can disengage; keep the base flat on a tabletop.
- Next bench check: compare readings against an independent reference; record five reseats at 0° and at both ±30° reference marks from both sweep directions. This check has not been performed.

## Files

- **STEP and STL:** Separate parts in the nominal +30° assembly pose. For independent printing, import in millimeters and place each part on the build plate in the slicer before printing. PLA is a proposed prototyping material, not validated.
- **model.py:** Parametric CadQuery source. Run `python model.py` to regenerate STEP and STL and rerun digital checks.
- **geometry-checks.json:** STEP reimport and STL manifold checks, plus zero solid interference at the seven marked poses; this is not a physical tolerance or accuracy result.

## Project files

- [One-page project report](project-report.pdf)
- [Technical drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
