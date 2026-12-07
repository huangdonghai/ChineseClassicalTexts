#!/usr/bin/env python3
"""Build a compact ten-glyph circled-Hanzi font from Zhaohua Mincho B.

The source font is read-only. The output maps each requested Han character
directly to a circular glyph. Use --knockout for a filled circle with the
character removed.
"""

from __future__ import annotations

import argparse
import base64
import math
from pathlib import Path

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen


TEXT = "經傳註音疏校考釋賞評"
GLYPH_OUTER_RADIUS = 480
GLYPH_INNER_RADIUS = 420
GLYPH_TARGET_RADIUS = 382
KNOCKOUT_TARGET_RADIUS = 447
EM_CENTER = (500, 300)
DEFAULT_SOURCE = Path(
    r"D:\_git1\aifonts\zhaohua-title-b\zhaohuaB.ttf"
)


class OutlineRadiusPen(BasePen):
    """Estimate the farthest point on a quadratic/cubic outline from a center."""

    def __init__(self, glyph_set, center):
        super().__init__(glyph_set)
        self.center = center
        self.max_radius = 0.0

    def _include(self, point):
        dx = point[0] - self.center[0]
        dy = point[1] - self.center[1]
        self.max_radius = max(self.max_radius, math.hypot(dx, dy))

    def _moveTo(self, point):
        self._include(point)

    def _lineTo(self, point):
        self._include(point)

    def _qCurveToOne(self, control, end):
        start = self._getCurrentPoint()
        for step in range(1, 33):
            t = step / 32
            u = 1 - t
            self._include(
                (
                    u * u * start[0] + 2 * u * t * control[0] + t * t * end[0],
                    u * u * start[1] + 2 * u * t * control[1] + t * t * end[1],
                )
            )

    def _curveToOne(self, control1, control2, end):
        start = self._getCurrentPoint()
        for step in range(1, 33):
            t = step / 32
            u = 1 - t
            self._include(
                (
                    u**3 * start[0]
                    + 3 * u * u * t * control1[0]
                    + 3 * u * t * t * control2[0]
                    + t**3 * end[0],
                    u**3 * start[1]
                    + 3 * u * u * t * control1[1]
                    + 3 * u * t * t * control2[1]
                    + t**3 * end[1],
                )
            )

    def _closePath(self):
        pass

    def _endPath(self):
        pass


def draw_circle(pen, center, radius, direction):
    """Draw a smooth circle as eight quadratic Bezier arcs."""
    cx, cy = center
    segments = 8
    step = 2 * math.pi / segments
    control_radius = radius / math.cos(step / 2)
    pen.moveTo((cx + radius, cy))
    for index in range(1, segments + 1):
        middle_angle = direction * (index - 0.5) * step
        end_angle = direction * index * step
        control = (
            cx + control_radius * math.cos(middle_angle),
            cy + control_radius * math.sin(middle_angle),
        )
        end = (cx + radius * math.cos(end_angle), cy + radius * math.sin(end_angle))
        pen.qCurveTo(control, end)
    pen.closePath()


def clear_name_ids(name_table, ids):
    for name_id in ids:
        name_table.names = [record for record in name_table.names if record.nameID != name_id]


def set_localized_name(name_table, name_id, values):
    for language_id, value in values.items():
        name_table.setName(value, name_id, 3, 1, language_id)


def build(source_path: Path, output_dir: Path, knockout: bool):
    if not source_path.is_file():
        raise FileNotFoundError(
            f"Source font not found: {source_path}\n"
            "Pass --source with the 朝华标题B TTF path."
        )
    output_dir.mkdir(parents=True, exist_ok=True)

    font = TTFont(source_path)
    glyph_set = font.getGlyphSet()
    best_cmap = font.getBestCmap()
    glyph_order = font.getGlyphOrder()
    requested_codepoints = [ord(character) for character in TEXT]
    new_glyph_names = {}
    target_radius = KNOCKOUT_TARGET_RADIUS if knockout else GLYPH_TARGET_RADIUS
    label = "Circled Knockout" if knockout else "Circled Hanzi"
    chinese_label = "镂空墨圆" if knockout else "圈字"
    traditional_label = "鏤空墨圓" if knockout else "圈字"
    stem = f"ZhaohuaB-{label.replace(' ', '-')}"
    family = f"ZhaohuaB {label}"
    postscript_name = f"ZhaohuaB-{label.replace(' ', '')}"

    for character in TEXT:
        codepoint = ord(character)
        source_name = best_cmap.get(codepoint)
        if not source_name:
            raise ValueError(f"Source font is missing {character} U+{codepoint:04X}.")

        recording = DecomposingRecordingPen(glyph_set)
        glyph_set[source_name].draw(recording)

        bounds = BoundsPen(None)
        recording.replay(bounds)
        if bounds.bounds is None:
            raise ValueError(f"Source glyph {character} U+{codepoint:04X} is empty.")
        x_min, y_min, x_max, y_max = bounds.bounds
        source_center = ((x_min + x_max) / 2, (y_min + y_max) / 2)

        radius_pen = OutlineRadiusPen(None, source_center)
        recording.replay(radius_pen)
        if radius_pen.max_radius <= 0:
            raise ValueError(f"Could not measure the outline for {character}.")

        scale = target_radius / radius_pen.max_radius
        translate_x = EM_CENTER[0] - source_center[0] * scale
        translate_y = EM_CENTER[1] - source_center[1] * scale
        transform = (scale, 0, 0, scale, translate_x, translate_y)

        area = AreaPen(None)
        recording.replay(area)
        direction = -1 if area.value < 0 else 1

        output_pen = TTGlyphPen(None)
        rounded_output = RoundingPen(output_pen)
        draw_circle(rounded_output, EM_CENTER, GLYPH_OUTER_RADIUS, direction)
        if knockout:
            text_pen = ReverseContourPen(rounded_output)
        else:
            draw_circle(rounded_output, EM_CENTER, GLYPH_INNER_RADIUS, -direction)
            text_pen = rounded_output
        recording.replay(TransformPen(text_pen, transform))
        new_glyph = output_pen.glyph()

        new_name = f"ck_{codepoint:04X}"
        glyph_order.append(new_name)
        font["glyf"][new_name] = new_glyph
        font["hmtx"][new_name] = (1000, 20)
        new_glyph_names[codepoint] = new_name

    font.setGlyphOrder(glyph_order)
    for cmap_table in font["cmap"].tables:
        if cmap_table.isUnicode():
            for codepoint, glyph_name in new_glyph_names.items():
                if codepoint in cmap_table.cmap:
                    cmap_table.cmap[codepoint] = glyph_name

    names = font["name"]
    clear_name_ids(names, {1, 2, 3, 4, 5, 6, 10, 13, 14, 16, 17})
    full_names = {
        0x0409: family,
        0x0804: f"朝华标题B {chinese_label}",
        0x0404: f"朝華標題B {traditional_label}",
    }
    version = "1.1" if knockout else "1.0"
    set_localized_name(names, 1, full_names)
    set_localized_name(names, 2, {lang: "Regular" for lang in full_names})
    set_localized_name(
        names,
        3,
        {lang: f"{postscript_name}-{version}-20261207" for lang in full_names},
    )
    set_localized_name(names, 4, full_names)
    set_localized_name(
        names,
        5,
        {lang: f"Version {version}; December 7, 2026" for lang in full_names},
    )
    set_localized_name(
        names,
        6,
        {lang: postscript_name for lang in full_names},
    )
    set_localized_name(
        names,
        10,
        {
            lang: "Ten circled glyphs derived from ZhaohuaMinB Black."
            for lang in full_names
        },
    )
    set_localized_name(
        names,
        13,
        {
            lang: "Derivative font. Original author's notice permits derivatives and sharing; do not sell font files."
            for lang in full_names
        },
    )
    set_localized_name(
        names,
        14,
        {
            lang: "https://huozi.cool/article/1780107571976.html"
            for lang in full_names
        },
    )
    set_localized_name(names, 16, full_names)
    names.setName("Regular", 17, 3, 1, 0x0409)
    font["OS/2"].usWeightClass = 400
    font["OS/2"].fsSelection &= ~0x01
    font.recalcBBoxes = True
    font.recalcTimestamp = True

    options = Options()
    options.glyph_names = True
    options.name_IDs = list(range(0, 15)) + [16, 17]
    options.name_legacy = True
    options.name_languages = [0x0409, 0x0804, 0x0404]
    options.notdef_glyph = True
    options.notdef_outline = True
    options.recommended_glyphs = False
    options.layout_features = []
    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes=requested_codepoints)
    subsetter.subset(font)

    ttf_path = output_dir / f"{stem}.ttf"
    woff2_path = output_dir / f"{stem}.woff2"
    font.flavor = None
    font.save(ttf_path)
    font.flavor = "woff2"
    font.save(woff2_path)
    font.close()

    check = TTFont(ttf_path)
    generated_cmap = check.getBestCmap()
    missing = [character for character in TEXT if ord(character) not in generated_cmap]
    if missing:
        raise RuntimeError(f"Output font is missing characters: {''.join(missing)}")
    if len(generated_cmap) != len(TEXT):
        raise RuntimeError(
            f"Expected {len(TEXT)} Unicode characters, found {len(generated_cmap)}."
        )
    check.close()

    print(f"Source: {source_path}")
    print(f"Characters: {TEXT}")
    print(f"TTF: {ttf_path} ({ttf_path.stat().st_size:,} bytes)")
    print(f"WOFF2: {woff2_path} ({woff2_path.stat().st_size:,} bytes)")
    return woff2_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help="path to 朝华标题B / ZhaohuaMinB Black TTF",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="directory for the generated TTF and WOFF2",
    )
    parser.add_argument(
        "--knockout", action="store_true", help="cut the characters out of solid circles"
    )
    parser.add_argument(
        "--preview-template",
        type=Path,
        help="HTML template with an @EMBEDDED_FONT@ marker for the base64 WOFF2",
    )
    args = parser.parse_args()
    woff2_path = build(args.source, args.out_dir, args.knockout)
    if args.preview_template is not None:
        template = args.preview_template.read_text(encoding="utf-8")
        font_data = base64.b64encode(woff2_path.read_bytes()).decode("ascii")
        preview_path = args.out_dir / f"{woff2_path.stem}-Preview.html"
        preview_path.write_text(
            template.replace("@EMBEDDED_FONT@", font_data), encoding="utf-8"
        )
        print(f"Preview: {preview_path}")


if __name__ == "__main__":
    main()
