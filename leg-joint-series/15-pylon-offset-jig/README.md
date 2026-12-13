# Pylon Offset Measurement Jig

An FDM bench demonstrator for comparing the **lateral edge position of an unloaded dummy tube** outside the device. It complements a locator or cradle; it does not cradle, center, clamp, support, or load any tube or limb. It has not been fit to a real prosthesis. Use only as an educational concept.

- **Station base:** 120 × 58 × 6 mm, two Ø4.5 mm mounting holes at 106 mm pitch, a 100 × 10 × 5 mm guide rail, and 0.6 mm-deep markings from −40 to +40 mm at 10 mm intervals.
- **Dual-pointer cursor:** Open, lift-off channel 10.6 mm wide and 5.5 mm high. Its nominal total side clearance is 0.6 mm. The two indicator tips share the same lateral centerline. The longer tip is the sight reference; the shorter marks the station.

## Proposed first bench check

1. Secure the base and position an independent fixture holding a dummy tube, with one identifiable lateral edge just beyond the long sight tip.
2. Look straight down. Align the long tip to the same edge and height/projected line each time, and note the short tip’s station. Keep the base fixed. Compare against known offsets before attempting to interpret any reading.
3. Re-seat the dummy ten times. Record station readings and the observed spread. To assess changes smaller than station spacing, compare with a suitable calibrated instrument. The engraved ticks are coarse references, not a way to infer accuracy or precision.

**Limitations:** The cursor can lift off or slide beyond the marked stations; it has no end stops. Backlash, printing variation, and parallax can affect results. A finer shop version could use a finer calibrated scale, a lower index height or adjustable guide clearance, and measured agreement to a reference. A first-print rail and opening target of ±0.20 mm is proposed only.

## Files

- STEP solids for CAD import and STL meshes for an optional prototype; select millimeters on import. The model exports both parts in the nominal centered pose.
- Edit source dimensions in `model.py` and run `python model.py` with CadQuery 2.7 to regenerate the files. If prototyping, consider placing the cursor on its flat top so the rail channel faces up.
- `geometry-checks.json` records digital geometry checks. No printing, measurement calibration, or physical testing was performed.

## Project files

- [One-page project report](project-report.pdf)
- [Dimensioned drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
