"""Verify the measurable native-canvas contract for a pixel-art concept PNG."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image


def size_arg(value: str) -> tuple[int, int]:
    try:
        width, height = (int(part) for part in value.lower().split("x"))
        if width < 1 or height < 1:
            raise ValueError
        return width, height
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError("size must be WIDTHxHEIGHT")


def inspect(path: Path, size: tuple[int, int], max_colors: int | None,
            raw_image: Path | None = None, require_native_generation: bool = False) -> dict:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
    raw_pixels = rgba.tobytes()
    pixels = [tuple(raw_pixels[i:i+4]) for i in range(0, len(raw_pixels), 4)]
    alpha_values = {pixel[3] for pixel in pixels}
    colors = {pixel[:3] for pixel in pixels if pixel[3]}
    errors = []
    raw_size = None
    if raw_image is not None:
        with Image.open(raw_image) as raw:
            raw_size = raw.size
    if require_native_generation:
        if raw_size is None:
            errors.append('strict native generation requires the untouched --raw-image file')
        elif raw_size != size:
            errors.append(f'raw generator output {raw_size[0]}x{raw_size[1]} failed native generation '
                          f'{size[0]}x{size[1]}; resizing the candidate does not satisfy this requirement')
    if rgba.size != size:
        errors.append(f"encoded size {rgba.width}x{rgba.height} differs from {size[0]}x{size[1]}")
    if any(alpha not in (0, 255) for alpha in alpha_values):
        errors.append("alpha contains translucent edge pixels")
    if not colors:
        errors.append("image has no visible pixels")
    if max_colors is not None and len(colors) > max_colors:
        errors.append(f"{len(colors)} visible colors exceed budget of {max_colors}")
    return {"file": str(path), "size": list(rgba.size), "expected": list(size),
            "visible_colors": len(colors), "alpha_values": sorted(alpha_values)[:12],
            "alpha_value_count": len(alpha_values),
            "raw_file": str(raw_image) if raw_image is not None else None,
            "raw_size": list(raw_size) if raw_size is not None else None,
            "requires_native_generation": require_native_generation,
            "valid": not errors, "errors": errors,
            "note": "Dimensions, alpha and palette are measurable; silhouette, clusters and anatomy still need visual review."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--size", required=True, type=size_arg)
    parser.add_argument("--max-colors", type=int)
    parser.add_argument("--raw-image", type=Path, help="untouched output from the image generator")
    parser.add_argument("--require-native-generation", action="store_true",
                        help="fail if the supplied raw image is not the requested native size")
    args = parser.parse_args()
    report = inspect(args.image, args.size, args.max_colors,
                     args.raw_image, args.require_native_generation)
    print(json.dumps(report, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
