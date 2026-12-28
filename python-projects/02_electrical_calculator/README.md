# Medical Device Electrical Measurement Calculator

[Read the one-page project report](02_Electrical_Calculator_Report.pdf).

A command-line tool for arithmetic using simulated resistive training-circuit readings. It does not assess electrical safety or specify clinical limits.

## Resistance, power and reference comparison

```bash
python3 electrical_calculator.py circuit --volts 5 --milliamps 10 --reference-ohms 510
```

Expected: 500 ohms, 0.05 W, and 1.96% difference from the hypothetical reference value.

## Current conversion

```bash
python3 electrical_calculator.py current --microamps 125
```

Expected: 0.125 mA and 0.000125 A.

The program treats the input as nonnegative DC magnitudes for a simple resistive training circuit. It is not a leakage-current tester, equipment safety analyzer, calibration system, or pass/fail tool.

## Test

```bash
python3 -m unittest -v
```
