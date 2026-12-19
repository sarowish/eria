"""Generate the Eria XKB symbols file with nix run .#generate."""

from layout import LAYOUT, SHIFT

KEYSYMS = {
    "'": "apostrophe",
    '"': "quotedbl",
    ",": "comma",
    "<": "less",
    ".": "period",
    ">": "greater",
    ";": "semicolon",
    ":": "colon",
    "/": "slash",
    "?": "question",
}


def symbols():
    yield "// Eria — https://github.com/sarowish/eria"
    yield "// SPDX-FileCopyrightText: 2026 Berke Enercan"
    yield "// SPDX-License-Identifier: MIT"
    yield ""
    yield "default partial alphanumeric_keys"
    yield 'xkb_symbols "basic" {'
    yield '    include "us(basic)"'
    yield '    name[Group1] = "Eria";'

    for row, chars in zip(("AD", "AC", "AB"), LAYOUT, strict=True):
        yield ""
        for column, char in enumerate(chars, start=1):
            if char.isascii() and char.islower():
                base, shifted = char, char.upper()
            else:
                base, shifted = KEYSYMS[char], KEYSYMS[SHIFT[char]]
            yield f"    key <{row}{column:02}> {{ [ {base}, {shifted} ] }};"

    yield "};"


if __name__ == "__main__":
    print("\n".join(symbols()))
