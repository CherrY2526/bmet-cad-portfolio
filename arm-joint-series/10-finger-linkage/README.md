# Finger Linkage Demonstrator

An enlarged finger model uses two independent pin hinges to show how changing a proximal or distal joint angle moves the tip. The stand and links are sized for an FDM prototype in PLA on a bench, not for wearing or patient use.

A block-out set the link lengths. Rounded slot profiles then formed the links, with Ø6.4 mm bores on the pivot centers. Stacking the links on separate planes let them overlap without the rounded ends colliding. A recessed first seat keeps its pin above the table.

The loose pins are not retained, and the model omits tendon coupling and anatomical stops. A future revision could add captured pins and replaceable bushings. Print a clearance coupon first; then return both links to reference marks ten times and record the fingertip’s position spread.

Run python model.py with CadQuery to regenerate the models. No physical testing was performed.

## Project files

- [One-page project report](project-report.pdf)
- [Technical drawing and parts list](technical-drawing.pdf)
- [Isometric render](hero.png) and [design iterations](design-process.png)
- [Editable CadQuery source](model.py) and [digital geometry checks](geometry-checks.json)
