#!/usr/bin/env python3
"""Mi Band 4 font (.ft) reader and writer.

Format (reverse engineered by the Gadgetbridge / Amazfit Bip community,
re-implemented here from the published description):

  part 1  "big" font, 24x24 pixels, 1 bit per pixel
    header   0x22 bytes: magic "NEZK", version 0x01, u32 at 0x1c = part 2
             offset (see QUIRK below), u16 at 0x20 = number of ranges
    ranges   n * 6 bytes: start(u16 LE), end(u16 LE), seq(u16 LE)
    glyphs   for every codepoint in every range, in order:
             72 bytes of 24x24 1bpp bitmap + 1 byte extra (advance, see below)
  part 2  "latin" font, 16x20 pixels, 1 bit per pixel
    count    u16 LE
    ranges   n * 6 bytes as above
    glyphs   40 bytes of 16x20 1bpp bitmap, no extra byte

Bitmap bit order: most significant bit first, rows of `width` pixels
padded to whole bytes, top row first.

The extra byte of every big glyph is the pen advance the band uses after
drawing the glyph. It must not be 0, or every glyph is drawn on the same
spot and the text looks empty.

QUIRK: the field at 0x1c holds `ranges*6 + glyphs*73 + 2`, not the real
part 2 offset (which is 0x22 + ranges*6 + glyphs*73), and it is stored
little-endian. Stock Xiaomi fonts have exactly this value, so we copy it.

Usage:
  mbfont.py info FILE.ft
  mbfont.py unpack FILE.ft DIR
  mbfont.py pack DIR FILE.ft
  mbfont.py roundtrip FILE.ft
"""
from __future__ import annotations

import json
import os
import struct
import sys

HEADER_LEN = 0x22
BIG_W, BIG_H, BIG_EXTRA = 24, 24, True
SMALL_W, SMALL_H, SMALL_EXTRA = 16, 20, False
MAGIC = b"NEZK"


def big_glyph_bytes() -> int:
    return BIG_W * BIG_H // 8 + (1 if BIG_EXTRA else 0)


def small_glyph_bytes() -> int:
    return SMALL_W * SMALL_H // 8 + (1 if SMALL_EXTRA else 0)


def blank_header() -> bytearray:
    h = bytearray(HEADER_LEN)
    h[0:4] = MAGIC
    h[4] = 0x01
    for i in range(5, 10):
        h[i] = 0xFF
    struct.pack_into("<I", h, 0x0A, 0x03)
    for i in range(0x0E, 0x20):
        h[i] = 0xFF
    h[0x20] = 0
    h[0x21] = 0
    return h


def bits_to_bitmap(data: bytes, width: int, height: int) -> list[list[int]]:
    rows = []
    stride = (width + 7) // 8
    for y in range(height):
        row = []
        for x in range(width):
            byte = data[y * stride + (x // 8)]
            row.append((byte >> (7 - (x % 8))) & 1)
        rows.append(row)
    return rows


def bitmap_to_bits(rows: list[list[int]], width: int, height: int) -> bytes:
    stride = (width + 7) // 8
    out = bytearray(stride * height)
    for y in range(height):
        for x in range(width):
            if rows[y][x]:
                out[y * stride + (x // 8)] |= 1 << (7 - (x % 8))
    return bytes(out)


class Part:
    """One font part: a set of ranges plus glyph payloads."""

    def __init__(self, codepoints: dict[int, bytes], extra: dict[int, int]):
        self.codepoints = codepoints  # cp -> bitmap bytes
        self.extra = extra  # cp -> extra byte (part 1 only)

    def ranges(self) -> list[tuple[int, int]]:
        cps = sorted(self.codepoints)
        out: list[tuple[int, int]] = []
        for cp in cps:
            if out and cp == out[-1][1] + 1:
                out[-1] = (out[-1][0], cp)
            else:
                out.append((cp, cp))
        return out


def read_part(buf: bytes, pos: int, width: int, height: int, has_extra: bool,
              ranges_header_len: int) -> tuple[Part, int]:
    """Read one font part. ranges_header_len is 0 for part 1 (count is in the
    main header) and 2 for part 2 (count precedes the range table)."""
    if ranges_header_len:
        (num_ranges,) = struct.unpack_from("<H", buf, pos)
        pos += 2
    else:
        num_ranges = struct.unpack_from("<H", buf, 0x20)[0]
    ranges = []
    for _ in range(num_ranges):
        start, end, _seq = struct.unpack_from("<HHH", buf, pos)
        pos += 6
        ranges.append((start, end))
    glyph_len = width * height // 8 + (1 if has_extra else 0)
    codepoints: dict[int, bytes] = {}
    extra: dict[int, int] = {}
    for start, end in ranges:
        for cp in range(start, end + 1):
            chunk = buf[pos:pos + glyph_len]
            if len(chunk) != glyph_len:
                raise ValueError(f"truncated glyph at U+{cp:04X}")
            pos += glyph_len
            if has_extra:
                codepoints[cp] = chunk[:-1]
                extra[cp] = chunk[-1]
            else:
                codepoints[cp] = chunk
    return Part(codepoints, extra), pos


def read_font(buf: bytes) -> tuple[Part, Part]:
    if buf[0:4] != MAGIC:
        raise ValueError("not a Mi Band 4 font (bad magic)")
    part1, pos = read_part(buf, HEADER_LEN, BIG_W, BIG_H, BIG_EXTRA, 0)
    part2, _ = read_part(buf, pos, SMALL_W, SMALL_H, SMALL_EXTRA, 2)
    return part1, part2


def write_part(part: Part, width: int, height: int, has_extra: bool) -> tuple[bytes, bytes]:
    ranges = part.ranges()
    table = bytearray()
    seq = 0
    for start, end in ranges:
        table += struct.pack("<HHH", start, end, seq)
        seq += end - start + 1
    payload = bytearray()
    for start, end in ranges:
        for cp in range(start, end + 1):
            payload += part.codepoints[cp]
            if has_extra:
                payload.append(part.extra.get(cp, 0))
    return bytes(table), bytes(payload)


def write_font(part1: Part, part2: Part) -> bytes:
    header = blank_header()
    table1, payload1 = write_part(part1, BIG_W, BIG_H, BIG_EXTRA)
    ranges1 = len(part1.ranges())
    struct.pack_into("<H", header, 0x20, ranges1)
    # See QUIRK in the module docstring.
    quirk = len(table1) + len(payload1) + 2
    struct.pack_into("<I", header, 0x1C, quirk)

    table2, payload2 = write_part(part2, SMALL_W, SMALL_H, SMALL_EXTRA)
    ranges2 = len(part2.ranges())
    count2 = struct.pack("<H", ranges2)
    return bytes(header) + table1 + payload1 + count2 + table2 + payload2


def save_png(path: str, bits: list[list[int]], width: int, height: int) -> None:
    from PIL import Image
    img = Image.new("1", (width, height), 0)
    px = img.load()
    for y in range(height):
        for x in range(width):
            px[x, y] = bits[y][x]
    img.save(path)


def load_png(path: str, width: int, height: int) -> list[list[int]]:
    from PIL import Image
    img = Image.open(path).convert("1")
    if img.size != (width, height):
        raise ValueError(f"{path}: expected {width}x{height}, got {img.size}")
    px = img.load()
    return [[1 if px[x, y] else 0 for x in range(width)] for y in range(height)]


def cmd_info(path: str) -> None:
    with open(path, "rb") as f:
        buf = f.read()
    p1, p2 = read_font(buf)
    print(f"{path}: {len(buf)} bytes")
    for name, part, w, h, extra in (("big 24x24", p1, BIG_W, BIG_H, BIG_EXTRA),
                                    ("latin 16x20", p2, SMALL_W, SMALL_H, SMALL_EXTRA)):
        ranges = part.ranges()
        print(f"  {name}: {len(part.codepoints)} glyphs in {len(ranges)} ranges, extra byte: {extra}")
        print(f"    ranges: " + ", ".join(f"U+{a:04X}-U+{b:04X}" for a, b in ranges[:12])
              + (" ..." if len(ranges) > 12 else ""))


def cmd_unpack(path: str, outdir: str) -> None:
    with open(path, "rb") as f:
        buf = f.read()
    p1, p2 = read_font(buf)
    os.makedirs(outdir, exist_ok=True)
    manifest = {"source": os.path.basename(path), "parts": {}}
    for name, part, w, h, has_extra in (("big", p1, BIG_W, BIG_H, BIG_EXTRA),
                                       ("latin", p2, SMALL_W, SMALL_H, SMALL_EXTRA)):
        d = os.path.join(outdir, name)
        os.makedirs(d, exist_ok=True)
        entries = []
        for cp, bits in sorted(part.codepoints.items()):
            fn = f"{cp:04x}.png"
            save_png(os.path.join(d, fn), bits_to_bitmap(bits, w, h), w, h)
            e = {"cp": cp, "file": f"{name}/{fn}"}
            if has_extra:
                e["extra"] = part.extra.get(cp, 0)
            entries.append(e)
        manifest["parts"][name] = {"width": w, "height": h, "extra": has_extra,
                                   "glyphs": entries}
    with open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1)


def cmd_pack(indir: str, path: str) -> None:
    with open(os.path.join(indir, "manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    parts = {}
    for name, has_extra in (("big", BIG_EXTRA), ("latin", SMALL_EXTRA)):
        info = manifest["parts"][name]
        w, h = info["width"], info["height"]
        cps: dict[int, bytes] = {}
        extra: dict[int, int] = {}
        for e in info["glyphs"]:
            rows = load_png(os.path.join(indir, e["file"]), w, h)
            cps[e["cp"]] = bitmap_to_bits(rows, w, h)
            if has_extra:
                extra[e["cp"]] = int(e.get("extra", 0))
        parts[name] = Part(cps, extra)
    data = write_font(parts["big"], parts["latin"])
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes")


def cmd_roundtrip(path: str) -> None:
    """Unpack, repack and compare. Proves the reader and writer agree."""
    import tempfile
    with open(path, "rb") as f:
        original = f.read()
    p1, p2 = read_font(original)
    with tempfile.TemporaryDirectory() as tmp:
        cmd_unpack(path, tmp)
        out = os.path.join(tmp, "repacked.ft")
        cmd_pack(tmp, out)
        with open(out, "rb") as f:
            rebuilt = f.read()
    if rebuilt == original:
        print("roundtrip: identical")
        return
    diff = next((i for i in range(min(len(original), len(rebuilt)))
                 if original[i] != rebuilt[i]), None)
    print(f"roundtrip: DIFFERENT (len {len(original)} -> {len(rebuilt)}, first diff at {diff})")
    sys.exit(1)


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[1] == "info":
        cmd_info(argv[2])
    elif len(argv) == 4 and argv[1] == "unpack":
        cmd_unpack(argv[2], argv[3])
    elif len(argv) == 4 and argv[1] == "pack":
        cmd_pack(argv[2], argv[3])
    elif len(argv) == 3 and argv[1] == "roundtrip":
        cmd_roundtrip(argv[2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
