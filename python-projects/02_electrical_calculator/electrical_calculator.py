"""Electrical measurement arithmetic for simulated BMET training circuits."""
import argparse
import math


def valid_number(label, value, positive=False):
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise ValueError(f"{label} must be finite and {'positive' if positive else 'nonnegative'}.")
    return value


def circuit_measurements(voltage, current_ma, reference_resistance=None):
    voltage = valid_number("Voltage", voltage)
    current_a = valid_number("Current", current_ma, positive=True) / 1000
    resistance = voltage / current_a
    power = voltage * current_a
    result = {"resistance_ohm": resistance, "power_w": power}
    if reference_resistance is not None:
        reference = valid_number("Reference resistance", reference_resistance, positive=True)
        result["percent_difference"] = abs(resistance - reference) / reference * 100
    if not all(math.isfinite(value) for value in result.values()):
        raise ValueError("Calculated result is outside a representable range.")
    return result


def convert_current(current_ua):
    valid_number("Current", current_ua)
    return {"milliamps": current_ua / 1000, "amps": current_ua / 1_000_000}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    circuit = sub.add_parser("circuit", help="Calculate resistance and power from simulated readings")
    circuit.add_argument("--volts", type=float, required=True)
    circuit.add_argument("--milliamps", type=float, required=True)
    circuit.add_argument("--reference-ohms", type=float)
    current = sub.add_parser("current", help="Convert a simulated microampere reading")
    current.add_argument("--microamps", type=float, required=True)
    args = parser.parse_args()
    try:
        print("Training calculation only — not a device safety assessment.")
        if args.command == "circuit":
            result = circuit_measurements(args.volts, args.milliamps, args.reference_ohms)
            print(f"Calculated resistance: {result['resistance_ohm']:.4g} ohm")
            print(f"Calculated power: {result['power_w']:.4g} W")
            if "percent_difference" in result:
                print(f"Difference from reference: {result['percent_difference']:.2f}%")
        else:
            result = convert_current(args.microamps)
            print(f"Current: {result['milliamps']:.6g} mA")
            print(f"Current: {result['amps']:.6g} A")
    except (ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
