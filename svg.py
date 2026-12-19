"""Generate the Eria keyboard diagram with nix run .#generate."""

import sys
import xml.etree.ElementTree as ET

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen

from layout import LAYOUT, SHIFT

# Finger assignments follow physical positions. On the bottom row the left
# ring finger starts at z, leaving three keys for the left index finger.
FINGER_ROWS = (
    "PRMLLIIMRP",
    "PRMLLIIMRPP",
    "RMLLLIIMRP",
)

# Legend label, key face and lower edge.
FINGERS = {
    "P": ("Pinky", "#efa6b6", "#aa7c8c"),
    "R": ("Ring", "#bdb0ed", "#8883b1"),
    "M": ("Middle", "#eee192", "#aaa473"),
    "L": ("Left index", "#a3d8ae", "#779e86"),
    "I": ("Right index", "#98c4f3", "#6f90b5"),
}

US_SHIFT = dict(zip("`1234567890-=[]\\", "~!@#$%^&*()_+{}|", strict=True))
SHIFTED_SYMBOLS = US_SHIFT | SHIFT

STYLE = """
.background { fill: #21292d }
.edge { fill: #303c43 }
.face { fill: #435159 }
.label { fill: #faf9f2 }
.shift { fill: #c9d8da }
@media (prefers-color-scheme: light) {
  .background { fill: #e2e6e5 }
  .edge { fill: #b4bfbe }
  .face { fill: #fafbf8 }
  .label { fill: #203539 }
  .shift { fill: #53696b }
}
.colored .label { fill: #172434 }
.colored .shift { fill: #354555 }
"""

# One standard key occupies a 100 by 100 cell, including the gaps.
UNIT = 100
BOARD_WIDTH = 15 * UNIT
MARGIN = 30
WIDTH = BOARD_WIDTH + 2 * MARGIN
HEIGHT = 650


def rows():
    """Yield each row as (label, width in keyboard units, finger) triples."""
    yield [(char, 1, None) for char in "`1234567890-="] + [("Backspace", 2, None)]

    top, home, bottom = [
        [(char, 1, finger) for char, finger in zip(chars, fingers, strict=True)]
        for chars, fingers in zip(LAYOUT, FINGER_ROWS, strict=True)
    ]
    yield [
        ("Tab", 1.5, None),
        *top,
        ("[", 1, None),
        ("]", 1, None),
        ("\\", 1.5, None),
    ]
    yield [("Caps Lock", 1.75, None), *home, ("Enter", 2.25, None)]
    yield [("Shift", 2.25, None), *bottom, ("Shift", 2.75, None)]
    yield [
        ("Ctrl", 1.25, None),
        ("Super", 1.25, None),
        ("Alt", 1.25, None),
        ("", 6.25, None),
        ("Alt", 1.25, None),
        ("Super", 1.25, None),
        ("Menu", 1.25, None),
        ("Ctrl", 1.25, None),
    ]


def label(parent, font, text, size, x, baseline, *, centered=True, style="label"):
    """Draw a shaped line of text and return its advance in SVG units."""
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer)

    positions = buffer.glyph_positions
    scale = size / font.face.upem
    width = sum(pos.x_advance for pos in positions) * scale
    if centered:
        x -= width / 2

    # Font coordinates rise above the baseline. SVG coordinates grow downwards.
    group = ET.SubElement(
        parent,
        "g",
        {
            "class": style,
            "transform": f"translate({x:g} {baseline}) scale({scale} {-scale})",
        },
    )
    cursor = 0
    for glyph, pos in zip(buffer.glyph_infos, positions, strict=True):
        if glyph.codepoint == 0:
            raise ValueError(f"Missing glyph in {text!r}")
        pen = SVGPathPen(None, ntos=lambda n: f"{n:g}")
        font.draw_glyph_with_pen(glyph.codepoint, pen)
        path = pen.getCommands()
        if path:
            ET.SubElement(
                group,
                "path",
                d=path,
                transform=f"translate({cursor + pos.x_offset} {pos.y_offset})",
            )
        cursor += pos.x_advance
    return width


def keycap(parent, width, finger):
    key = ET.SubElement(parent, "g")
    shape = {"x": "5", "width": str(width - 10), "height": "82", "rx": "13"}
    edge = ET.SubElement(key, "rect", y="13", **shape)
    face = ET.SubElement(key, "rect", y="5", **shape)
    if finger:
        _, color, shadow = FINGERS[finger]
        key.set("class", "colored")
        edge.set("fill", shadow)
        face.set("fill", color)
    else:
        edge.set("class", "edge")
        face.set("class", "face")
    return key


def keyboard(svg, mono, sans):
    for index, keys in enumerate(rows()):
        row = ET.SubElement(
            svg, "g", transform=f"translate({MARGIN} {MARGIN + UNIT * index})"
        )
        x = 0
        for text, units, finger in keys:
            width = int(units * UNIT)
            key = keycap(row, width, finger)
            key.set("transform", f"translate({x} 0)")
            center = width / 2
            if text in SHIFTED_SYMBOLS:
                label(key, mono, text, 42, center - 19, 74)
                label(
                    key, mono, SHIFTED_SYMBOLS[text], 31, center + 19, 37, style="shift"
                )
            elif len(text) == 1:
                label(key, mono, text, 46, center, 58)
            elif text:
                label(key, sans, text, 27, center, 55)
            x += width
        if x != BOARD_WIDTH:
            raise ValueError(f"Row {index + 1} spans {x / UNIT} units instead of 15")


def legend(svg, sans):
    group = ET.SubElement(svg, "g")
    x = 0
    gap = 48
    for name, color, shadow in FINGERS.values():
        swatch = ET.SubElement(group, "g", transform=f"translate({x:g} 0)")
        ET.SubElement(
            swatch, "rect", y="4", width="30", height="26", rx="7", fill=shadow
        )
        ET.SubElement(swatch, "rect", width="30", height="26", rx="7", fill=color)
        x += 42
        x += label(group, sans, name, 31, x, 25, centered=False) + gap
    left = (WIDTH - (x - gap)) / 2
    group.set("transform", f"translate({left:g} 575)")


def description():
    # Screen readers may skip punctuation even when it names a key.
    names = {
        "'": "apostrophe",
        ",": "comma",
        ".": "period",
        ";": "semicolon",
        "/": "slash",
    }
    sentences = [
        "Eria on a 60% ANSI keyboard. Shifted symbols appear at the upper right."
    ]
    assignments = {finger: [] for finger in FINGERS}
    for row_name, chars, fingers in zip(
        ("Top letter row", "Home row", "Bottom letter row"),
        LAYOUT,
        FINGER_ROWS,
        strict=True,
    ):
        keys = [names.get(char, char) for char in chars]
        sentences.append(f"{row_name} from left to right is {', '.join(keys)}.")
        for key, finger in zip(keys, fingers, strict=True):
            assignments[finger].append(key)
    for finger, keys in assignments.items():
        name = FINGERS[finger][0]
        sentences.append(f"{name} keys are {', '.join(keys)}.")
    return " ".join(sentences)


def diagram(mono, sans):
    svg = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(WIDTH),
            "height": str(HEIGHT),
            "viewBox": f"0 0 {WIDTH} {HEIGHT}",
            "role": "img",
            "aria-labelledby": "title",
            "aria-describedby": "description",
        },
    )
    ET.SubElement(svg, "title", id="title").text = "Eria keyboard layout"
    ET.SubElement(svg, "desc", id="description").text = description()
    ET.SubElement(svg, "style").text = STYLE
    ET.SubElement(
        svg,
        "rect",
        width=str(WIDTH),
        height=str(HEIGHT),
        rx="26",
        attrib={"class": "background"},
    )
    keyboard(svg, mono, sans)
    legend(svg, sans)
    ET.indent(svg)
    return ET.tostring(svg, encoding="unicode")


if __name__ == "__main__":
    mono = hb.Font(hb.Face(hb.Blob.from_file_path(sys.argv[1])))
    sans = hb.Font(hb.Face(hb.Blob.from_file_path(sys.argv[2])))
    sans.set_variations({"wght": 500})
    print(diagram(mono, sans))
