"""Estimate radial pin clearance from planar extrusion segments in millimetres."""

import argparse
import json
import math
from pathlib import Path


def _numbers(values, size, name):
    if not isinstance(values, (list, tuple)) or len(values) != size or not all(
        type(value) in (int, float) and math.isfinite(value) for value in values
    ):
        raise ValueError(f"{name} must contain {size} finite numbers")
    return values


def _radii(part, name):
    if not isinstance(part, dict):
        raise ValueError(f"expected a {name} object")
    cx, cy = _numbers(part.get("center_mm"), 2, f"{name}.center_mm")
    lines = part.get("segments_mm")
    if not isinstance(lines, list) or not lines:
        raise ValueError(f"{name}.segments_mm must be a nonempty array")
    for i, line in enumerate(lines):
        label = f"{name}.segments_mm[{i}]"
        z, x0, y0, x1, y1, width = _numbers(line, 6, label)
        if width <= 0:
            raise ValueError(f"{label} needs a positive extrusion width")
        if name == "pin":
            radius = max(math.hypot(x0 - cx, y0 - cy), math.hypot(x1 - cx, y1 - cy)) + width / 2
        else:
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy)
            x, y = cx - x0, cy - y0
            if length:
                ux, uy = dx / length, dy / length
                along = min(length, max(0, x * ux + y * uy))
                x, y = x - along * ux, y - along * uy
            radius = max(0.0, math.hypot(x, y) - width / 2)
        yield radius, z


def measure(pin, bore):
    """Return the tightest coaxial envelope across all supplied layers."""
    pin_r, pin_z = max(_radii(pin, "pin"), key=lambda pair: pair[0])
    bore_r, bore_z = min(_radii(bore, "bore"), key=lambda pair: pair[0])
    return {
        "pin_radius_mm": pin_r,
        "pin_z_mm": pin_z,
        "bore_radius_mm": bore_r,
        "bore_z_mm": bore_z,
        "radial_clearance_mm": bore_r - pin_r,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path, help="JSON with pin and bore segments")
    args = parser.parse_args()
    try:
        data = json.loads(args.geometry.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object with pin and bore")
        result = measure(data.get("pin"), data.get("bore"))
        print(json.dumps(result, allow_nan=False))
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
