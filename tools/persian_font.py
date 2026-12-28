#!/usr/bin/env python3
"""Build a Persian-capable Mi Band 4 font (.ft) from Vazirmatn (OFL-1.1).

Two variants are produced, because we do not yet know how the band's
UTF-8 decoder treats three-byte characters:

  forms        glyphs are keyed under real Unicode Arabic Presentation
               Forms (U+FB50..U+FEFF, three bytes in UTF-8).
  fallback2byte the same glyphs are keyed under unused two-byte code points
               (Hebrew and Armenian blocks). Those code points are lost.

Both variants also carry Latin letters, Latin digits, Persian digits and the
base Persian/Arabic letters. A shared JSON map tells the phone app which
code point to send.

Usage:
  persian_font.py shapes FONT.ttf              # list resolved forms, no output
  persian_font.py build FONT.ttf --variant forms --out out/persian-fixed.ft
  persian_font.py build FONT.ttf --variant fallback2byte \
      --out out/persian-fallback.ft --map out/map_fallback.json
  persian_font.py build FONT.ttf --base stock.ft --variant forms --out out/x.ft

Without --base the font is built from scratch and contains only the glyphs
listed here. With --base a stock .ft is loaded and the new glyphs are added,
which keeps every other script intact.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import unicodedata

import freetype
import uharfbuzz as hb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mbfont  # noqa: E402

# ---------------------------------------------------------------- letters

# Persian letters plus the Arabic letters that appear in Persian text and in
# names. `joins_next` is False for letters that connect only to the previous
# letter (they have no initial or medial form).
PERSIAN = [
    ("\u0627", False), ("\u0622", False), ("\u0623", False), ("\u0625", False),
    ("\u0621", False), ("\u0624", False), ("\u0626", True), ("\u0629", False),
    ("\u0628", True), ("\u067e", True), ("\u062a", True), ("\u062b", True),
    ("\u062c", True), ("\u0686", True), ("\u062d", True), ("\u062e", True),
    ("\u062f", False), ("\u0630", False), ("\u0631", False), ("\u0632", False),
    ("\u0698", False), ("\u0633", True), ("\u0634", True), ("\u0635", True),
    ("\u0636", True), ("\u0637", True), ("\u0638", True), ("\u0639", True),
    ("\u063a", True), ("\u0641", True), ("\u0642", True), ("\u06a9", True),
    ("\u06af", True), ("\u0644", True), ("\u0645", True), ("\u0646", True),
    ("\u0648", False), ("\u0647", True), ("\u06cc", True), ("\u064a", True),
    ("\u0643", True),
]

FORMS = ("isolated", "final", "initial", "medial")

# Ligature: lam + alef. The phone shaper emits it before the two letters.
LIGATURES = [("\u0644\u0627", "lam_alef"), ("\u0644\u0622", "lam_alef_madda")]

# Characters that are drawn as-is in both variants. Latin letters and Latin
# digits are needed because the band's menus and times use them.
LATIN = [chr(c) for c in range(0x20, 0x7F)]
PERSIAN_DIGITS = [chr(c) for c in range(0x06F0, 0x06FA)]
EXTRA = ["\u060c", "\u061f", "\u06f0"]  # Arabic comma, Arabic question mark

# Two-byte pool for the fallback variant. Hebrew (U+0591..U+05F4) and
# Armenian (U+0531..U+058F) slots are reused; the custom font does not carry
# those languages, so nothing that is needed is lost.
FALLBACK_POOL = ([c for c in range(0x0591, 0x05F5)] + [c for c in range(0x0531, 0x0590)])


def presentation_codepoints() -> dict[str, dict[str, int]]:
    """Map letter -> form -> code point, read from the Unicode name table so
    nothing is typed by hand."""
    by_name: dict[tuple[str, str], int] = {}
    for cp in range(0xFB50, 0xFF00):
        name = unicodedata.name(chr(cp), "")
        if not name.startswith("ARABIC LETTER ") or not name.endswith(" FORM"):
            continue
        # "ARABIC LETTER PEH INITIAL FORM" -> ("PEH", "initial")
        body = name[len("ARABIC LETTER "):-len(" FORM")]
        letter, form = body.rsplit(" ", 1)
        by_name[(letter, form.lower())] = cp
    out: dict[str, dict[str, int]] = {}
    for ch, _joins in PERSIAN:
        name = unicodedata.name(ch, "").replace("ARABIC LETTER ", "")
        out[ch] = {}
        for form in FORMS:
            cp = by_name.get((name, form))
            if cp is not None:
                out[ch][form] = cp
    return out


# ---------------------------------------------------------------- rendering

class Rasterizer:
    def __init__(self, ttf: str):
        self.ttf = ttf
        blob = hb.Blob.from_file_path(ttf)
        self.hb_face = hb.Face(blob)
        self.hb_font = hb.Font(self.hb_face)
        self.ft = freetype.Face(ttf)

    def shape_glyphs(self, text: str) -> list[tuple[int, int]]:
        """Return (cluster, glyph id) pairs."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"liga": True, "calt": True})
        return [(i.cluster, i.codepoint) for i in buf.glyph_infos]

    def form_glyph(self, ch: str, form: str) -> int | None:
        """Shape a small context that forces the requested form."""
        ctx = {
            "isolated": ch,
            "final": "\u0628" + ch,
            "initial": ch + "\u0628",
            "medial": "\u0628" + ch + "\u0628",
        }[form]
        # isolated: the letter alone; initial: letter first; final and medial:
        # the letter after a joining letter, so cluster 1.
        target = 0 if form in ("isolated", "initial") else 1
        for cluster, gid in self.shape_glyphs(ctx):
            if cluster == target:
                return gid
        return None

    def ligature_glyph(self, text: str) -> int | None:
        glyphs = self.shape_glyphs(text)
        if glyphs and glyphs[0][0] == 0:
            return glyphs[0][1]
        return None

    def char_glyph(self, ch: str) -> int | None:
        glyphs = self.shape_glyphs(ch)
        return glyphs[0][1] if glyphs else None

    def bitmap(self, gid: int, px: int, cell_w: int, cell_h: int,
               baseline: int) -> tuple[bytes, bool, int]:
        """Render one glyph into a 1bpp cell of cell_w x cell_h.

        Also return the advance in whole pixels. The band moves the pen by
        this value after each glyph; the .ft format stores it as the extra
        byte of every big (24x24) glyph. A zero there makes the band draw
        every glyph on the same spot, which looks like empty text.
        """
        self.ft.set_pixel_sizes(0, px)
        self.ft.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_MONO)
        slot = self.ft.glyph
        advance = int(round(slot.advance.x / 64.0))
        bmp = slot.bitmap
        rows = [[0] * cell_w for _ in range(cell_h)]
        any_ink = False
        if bmp.width and bmp.rows:
            pitch = bmp.pitch
            data = bmp.buffer
            x0 = slot.bitmap_left
            y0 = baseline - slot.bitmap_top
            for y in range(bmp.rows):
                ty = y0 + y
                if not (0 <= ty < cell_h):
                    continue
                for x in range(bmp.width):
                    tx = x0 + x
                    if not (0 <= tx < cell_w):
                        continue
                    byte = data[y * pitch + (x // 8)]
                    if (byte >> (7 - (x % 8))) & 1:
                        rows[ty][tx] = 1
                        any_ink = True
        return mbfont.bitmap_to_bits(rows, cell_w, cell_h), any_ink, advance


# ---------------------------------------------------------------- build

def build(args: argparse.Namespace) -> int:
    ras = Rasterizer(args.font)
    forms = presentation_codepoints()

    # Decide the code point for every shaped glyph slot.
    slots: list[tuple[str, str]] = []  # (key, form) where key is a letter or "lig:<name>"
    for ch, joins in PERSIAN:
        # A letter that does not join to the next letter has no initial or
        # medial shape, so it gets only two slots.
        for form in (FORMS if joins else ("isolated", "final")):
            slots.append((ch, form))
    for text, name in LIGATURES:
        slots.append(("lig:" + name, "ligature"))

    pool = iter(FALLBACK_POOL)
    mapping: dict[str, dict[str, int]] = {}
    used: set[int] = set()
    for key, form in slots:
        if form == "ligature":
            text = dict((n, t) for t, n in LIGATURES)[key[4:]]
            gid = ras.ligature_glyph(text)
            default_cp = {"lam_alef": 0xFEFB, "lam_alef_madda": 0xFEFC}[key[4:]]
        else:
            gid = ras.form_glyph(key, form) if key in dict(PERSIAN) else None
            default_cp = forms.get(key, {}).get(form)
        if gid is None:
            continue
        if args.variant == "forms":
            cp = default_cp if default_cp is not None else next(pool)
        else:
            cp = next(pool)
        while cp in used:  # never key two glyphs to one slot
            cp = next(pool)
        used.add(cp)
        mapping.setdefault(key[4:] if key.startswith("lig:") else key, {})[form] = cp

    # Font parts to write.
    if args.base:
        with open(args.base, "rb") as f:
            base = f.read()
        part1, part2 = mbfont.read_font(base)
    else:
        part1 = mbfont.Part({}, {})
        part2 = mbfont.Part({}, {})

    def put(gid: int, cp: int, px: int, part: mbfont.Part, cell_w: int,
            cell_h: int, baseline: int) -> bool:
        bits, ink, advance = ras.bitmap(gid, px, cell_w, cell_h, baseline)
        part.codepoints[cp] = bits  # blank glyphs (space) are kept on purpose
        if part is part1:
            # Never 0: the band would not advance the pen.
            part.extra[cp] = max(1, min(cell_w, advance))
        return ink

    added = 0
    for key, form in slots:
        if form == "ligature":
            text = dict((n, t) for t, n in LIGATURES)[key[4:]]
            gid = ras.ligature_glyph(text)
        else:
            gid = ras.form_glyph(key, form)
        if gid is None:
            continue
        cp = mapping[key[4:] if key.startswith("lig:") else key][form]
        ok1 = put(gid, cp, args.big_px, part1, mbfont.BIG_W, mbfont.BIG_H, args.big_baseline)
        ok2 = put(gid, cp, args.small_px, part2, mbfont.SMALL_W, mbfont.SMALL_H,
                  args.small_baseline)
        added += 1 if (ok1 or ok2) else 0

    # Plain characters (base letters, Latin, digits) drawn as themselves.
    plain = [ch for ch, _j in PERSIAN] + LATIN + PERSIAN_DIGITS + EXTRA
    for ch in plain:
        if not ch.strip() and ch != " ":
            continue
        gid = ras.char_glyph(ch)
        if gid is None:
            continue
        cp = ord(ch)
        ok1 = put(gid, cp, args.big_px, part1, mbfont.BIG_W, mbfont.BIG_H, args.big_baseline)
        ok2 = put(gid, cp, args.small_px, part2, mbfont.SMALL_W, mbfont.SMALL_H,
                  args.small_baseline)
        added += 1 if (ok1 or ok2) else 0

    data = mbfont.write_font(part1, part2)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "wb") as f:
        f.write(data)

    # Shared map for the phone app.
    if args.map:
        doc = {
            "variant": args.variant,
            "note": "Generated by tools/persian_font.py. The phone app reads this.",
            "forms": {k: {f: f"{cp:04X}" for f, cp in v.items()} for k, v in mapping.items()
                      if k in dict(PERSIAN)},
            "ligatures": {n: {"cp": f"{mapping[n]['ligature']:04X}", "text": t}
                          for t, n in LIGATURES if n in mapping},
            "joins_next": {ch: joins for ch, joins in PERSIAN},
        }
        os.makedirs(os.path.dirname(os.path.abspath(args.map)), exist_ok=True)
        with open(args.map, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)

    print(f"{args.out}: {len(data)} bytes, {added} glyphs written "
          f"(big {len(part1.codepoints)}, latin {len(part2.codepoints)})")
    print(f"variant {args.variant}, map code points: {len(used)}")
    return 0


def cmd_shapes(args: argparse.Namespace) -> int:
    ras = Rasterizer(args.font)
    forms = presentation_codepoints()
    missing = []
    for ch, joins in PERSIAN:
        row = []
        for form in FORMS:
            gid = ras.form_glyph(ch, form)
            cp = forms.get(ch, {}).get(form)
            row.append(f"{form}={'-' if gid is None else gid}"
                       f"/{'U+%04X' % cp if cp else 'n/a'}")
            if gid is None and form in ("isolated", "final"):
                missing.append((ch, form))
        print(f"{ch} U+{ord(ch):04X} {unicodedata.name(ch)} joins_next={joins}: " + "  ".join(row))
    if missing:
        print(f"\nWARNING: {len(missing)} essential forms missing from the font: {missing}")
        return 1
    print("\nall isolated and final forms present")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("shapes")
    s.add_argument("font")
    s.set_defaults(func=cmd_shapes)
    b = sub.add_parser("build")
    b.add_argument("font")
    b.add_argument("--variant", choices=("forms", "fallback2byte"), required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--base", help="stock .ft to add glyphs to (recommended)")
    b.add_argument("--map", help="write the shared code point map here")
    b.add_argument("--big-px", type=int, default=19)
    b.add_argument("--small-px", type=int, default=15)
    b.add_argument("--big-baseline", type=int, default=18)
    b.add_argument("--small-baseline", type=int, default=15)
    b.set_defaults(func=build)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
