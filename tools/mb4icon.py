#!/usr/bin/env python3
"""Replace Mi Band 4 call-screen 'silent' glyph (image 142) with a green phone.

Input : unpacked NERES deck (v97_unpacked.res)
Output: same-size deck with image 142 rewritten (34x34, 4bpp, 8 colours, transparent bg)

Usage: mb4icon.py DECK OUT
"""
import struct
import sys

from PIL import Image

import mb4res

SIZE = 34
ROW = SIZE // 2  # 4bpp -> 17 bytes per row


def decode(deck, index):
    data, _, items = mb4res.read_deck(deck)
    s, e = items[index]
    w, h, rowlen, bpp, ncolors, transp = struct.unpack_from("<6H", data, s + 4)
    return data, s, e, (w, h, rowlen, bpp, ncolors, transp)


def mask_from(deck, index):
    """Alpha mask of an existing glyph (used for the phone shape)."""
    data, s, e, meta = decode(deck, index)
    w, h, rowlen, bpp, ncolors, transp = meta
    pal = []
    pos = s + 16
    for i in range(ncolors):
        r, g, b, _a = data[pos:pos + 4]
        pal.append((r, g, b, 0 if (transp and i == 0) else 255))
        pos += 4
    rows = data[pos:pos + rowlen * h]
    m = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            bit = x * bpp
            val = 0
            for k in range(bpp):
                byte = rows[y * rowlen + (bit + k) // 8]
                val = (val << 1) | ((byte >> (7 - (bit + k) % 8)) & 1)
            m[y][x] = 1 if pal[val][3] else 0
    return m


def dilate(m, w, h):
    out = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not m[y][x]:
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h:
                        out[ny][nx] = 1
    return out


def build_pixels(deck):
    """Return 34x34 list of palette indexes: 0 clear, 1 green, 2 white."""
    m = mask_from(deck, 143)          # red phone handset on the same screen
    w = h = SIZE
    outer = dilate(m, w, h)           # 1px white edge for contrast on blue
    px = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if m[y][x]:
                px[y][x] = 1
            elif outer[y][x]:
                px[y][x] = 2
    return px


def encode(px, old_header):
    """BM header + 8 colour RGBA palette + 4bpp rows."""
    out = bytearray(old_header[:16])
    pal = [(0, 0, 0, 0), (34, 197, 94, 0), (255, 255, 255, 0), (0, 0, 0, 0),
           (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0)]
    for r, g, b, a in pal:
        out += bytes((r, g, b, a))
    for y in range(SIZE):
        row = bytearray(ROW)
        for x in range(SIZE):
            v = px[y][x] & 0x0F
            i = x // 2
            row[i] |= v << 4 if x % 2 == 0 else v
        out += row
    return bytes(out)


def main(deck, out):
    data, s, e, meta = decode(deck, 142)
    old = data[s:e]
    print("old block", len(old), meta)
    new = encode(build_pixels(deck), old)
    print("new block", len(new), struct.unpack_from("<6H", new, 4))
    assert len(new) == len(old), "size must not change"
    patched = data[:s] + new + data[e:]
    open(out, "wb").write(patched)
    print("wrote", out, len(patched))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
