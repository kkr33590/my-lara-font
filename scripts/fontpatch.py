#!/usr/bin/env python3
"""
fontpatch.py
Patches .ttf fonts so they can be used with lara's Font Overwrite feature:
- Rescales the font to 2048 units-per-em (the value iOS system fonts use)
- Renames the internal font name to "SFUI"
Usage: python fontpatch.py <input_dir> <output_dir>
"""

import sys
import os
import traceback
from fontTools.ttLib import TTFont

TARGET_UPM = 2048
SYSTEM_FONT_NAME = "SFUI"
NAME_IDS_TO_RENAME = (1, 2, 4, 6, 16, 17)  # family, subfamily, full name, postscript, typographic family/subfamily


def scale_font(font, scale):
    """Scale all glyph outlines, metrics and bearings by `scale`."""
    glyf = font["glyf"]
    hmtx = font["hmtx"]

    # fontTools expects a 2x2 matrix as ((a, b), (c, d)), not a flat tuple
    matrix = ((scale, 0), (0, scale))

    for glyph_name in font.getGlyphOrder():
        glyph = glyf[glyph_name]

        if glyph.numberOfContours > 0:
            coords, end_pts, flags = glyph.getCoordinates(glyf)
            coords.transform(matrix)
            glyph.coordinates = coords
        elif glyph.isComposite():
            for component in glyph.components:
                component.x = round(component.x * scale)
                component.y = round(component.y * scale)

        glyph.recalcBounds(glyf)

        advance_width, left_side_bearing = hmtx[glyph_name]
        hmtx[glyph_name] = (round(advance_width * scale), round(left_side_bearing * scale))

    hhea = font["hhea"]
    hhea.ascent = round(hhea.ascent * scale)
    hhea.descent = round(hhea.descent * scale)
    hhea.lineGap = round(hhea.lineGap * scale)
    hhea.advanceWidthMax = round(hhea.advanceWidthMax * scale)

    if "OS/2" in font:
        os2 = font["OS/2"]
        os2.sTypoAscender = round(os2.sTypoAscender * scale)
        os2.sTypoDescender = round(os2.sTypoDescender * scale)
        os2.sTypoLineGap = round(os2.sTypoLineGap * scale)
        os2.usWinAscent = round(os2.usWinAscent * scale)
        os2.usWinDescent = round(os2.usWinDescent * scale)

    if "post" in font:
        post = font["post"]
        if hasattr(post, "underlinePosition"):
            post.underlinePosition = round(post.underlinePosition * scale)
        if hasattr(post, "underlineThickness"):
            post.underlineThickness = round(post.underlineThickness * scale)


def rename_font(font, new_name):
    name_table = font["name"]
    for record in name_table.names:
        if record.nameID in NAME_IDS_TO_RENAME:
            record.string = new_name


def patch_font(input_path, output_path):
    font = TTFont(input_path)

    if "glyf" not in font:
        raise ValueError("Only TrueType (glyf-based) .ttf fonts are supported, not .otf/CFF fonts.")

    head = font["head"]
    old_upm = head.unitsPerEm

    if old_upm != TARGET_UPM:
        scale = TARGET_UPM / old_upm
        scale_font(font, scale)
        head.unitsPerEm = TARGET_UPM

    rename_font(font, SYSTEM_FONT_NAME)

    font.save(output_path)
    print(f"OK: {os.path.basename(input_path)} -> {os.path.basename(output_path)} (UPM {old_upm} -> {TARGET_UPM})")


def main():
    input_dir = sys.argv[1] if len(sys.argv) > 1 else "input"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "fonts"
    os.makedirs(output_dir, exist_ok=True)

    if not os.path.isdir(input_dir):
        print(f"No input directory found at '{input_dir}', nothing to patch.")
        return

    any_errors = False
    for fname in sorted(os.listdir(input_dir)):
        if not fname.lower().endswith(".ttf"):
            continue
        in_path = os.path.join(input_dir, fname)
        base = os.path.splitext(fname)[0]
        out_name = f"{base}-SFUI.ttf"
        out_path = os.path.join(output_dir, out_name)
        try:
            patch_font(in_path, out_path)
        except Exception as e:
            any_errors = True
            print(f"FAILED: {fname}: {e}")
            traceback.print_exc()

    if any_errors:
        sys.exit(1)


if __name__ == "__main__":
    main()