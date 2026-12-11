"""Measure visible bounds, dominant colors, and an optional head ratio.

Example: python measure_reference.py sprite.png --head-box 21,12,17,14
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--head-box', help='x,y,width,height in image pixels')
    parser.add_argument('--colors', type=int, default=8)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    image = Image.open(args.image).convert('RGBA')
    bounds = image.getchannel('A').getbbox()
    if bounds is None:
        parser.error('image has no opaque pixels')
    colors = Counter(image.getpixel((x, y))[:3]
                     for y in range(image.height) for x in range(image.width)
                     if image.getpixel((x, y))[3])
    report = {
        'image': str(args.image), 'canvas': [image.width, image.height],
        'visible_bounds_xyxy': list(bounds),
        'visible_size': [bounds[2]-bounds[0], bounds[3]-bounds[1]],
        'opaque_pixels': sum(colors.values()),
        'identity_color_candidates': [
            {'hex': '#%02X%02X%02X' % rgb, 'pixels': count}
            for rgb, count in colors.most_common(args.colors)
        ],
    }
    if args.head_box:
        try:
            x, y, w, h = (int(value) for value in args.head_box.split(','))
        except ValueError:
            parser.error('--head-box must be x,y,width,height')
        if w < 1 or h < 1 or x < 0 or y < 0 or x+w > image.width or y+h > image.height:
            parser.error('head box is outside image')
        report['head_box_xywh'] = [x, y, w, h]
        report['head_height_fraction'] = round(h/(bounds[3]-bounds[1]), 3)
    payload = json.dumps(report, indent=2)
    if args.output:
        args.output.write_text(payload+'\n', encoding='utf-8')
    print(payload)


if __name__ == '__main__':
    main()
