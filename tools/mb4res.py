#!/usr/bin/env python3
"""Minimal reader/packer helper for Mi Band 4 resource packs (.res, "NERES").

Unpacked deck layout (after QuickLZ decompression):
  0x00  36-byte header: "NERES" + version byte + unknown u32 + count u32 at 0x20
  0x24  count * int32 offsets (relative to end of the offset table)
  data  images: 'BM' + 2 bytes, u16 width, u16 height, u16 rowlen,
        u16 bpp, u16 paletteColors, u16 transparency, palette (4B each),
        then height rows of rowlen bytes.

Usage:
  mb4res.py list  FILE        print index, size, width, height, bpp
  mb4res.py dump  FILE DIR    write each image as PNG named <index>.png
  mb4res.py sheet FILE OUT    contact sheet of all images (index labels)
"""
import os
import struct
import sys

from PIL import Image


def read_deck(path):
    data = open(path, "rb").read()
    if data[:5] != b"NERES":
        raise SystemExit("not an unpacked NERES deck")
    version = data[5]
    count = struct.unpack_from("<I", data, 32)[0]
    base = 36 + 4 * count
    offsets = list(struct.unpack_from("<%di" % count, data, 36))
    items = []
    for i, off in enumerate(offsets):
        start = base + off
        end = base + offsets[i + 1] if i + 1 < count else len(data)
        items.append((start, end))
    return data, version, items


def decode_image(data, start, end):
    if data[start:start + 2] != b"BM":
        return None, None
    w, h, rowlen, bpp, ncolors, transp = struct.unpack_from("<6H", data, start + 4)
    pos = start + 16
    palette = []
    for _ in range(ncolors):
        r, g, b, a = data[pos:pos + 4]
        palette.append((r, g, b, 0 if (transp and _ == 0) else 255))
        pos += 4
    if w == 0 or h == 0 or rowlen == 0:
        return None, None
    rows = data[pos:pos + rowlen * h]
    if len(rows) < rowlen * h:
        return None, None
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    if ncolors:
        for y in range(h):
            row = rows[y * rowlen:(y + 1) * rowlen]
            for x in range(w):
                bit = x * bpp
                val = 0
                for k in range(bpp):
                    byte = row[(bit + k) // 8] if (bit + k) // 8 < len(row) else 0
                    bitval = (byte >> (7 - (bit + k) % 8)) & 1
                    val = (val << 1) | bitval
                if val < len(palette):
                    px[x, y] = palette[val]
    elif bpp == 16:
        for y in range(h):
            row = rows[y * rowlen:(y + 1) * rowlen]
            for x in range(w):
                v = row[2 * x] | (row[2 * x + 1] << 8)
                r = (v >> 11) & 0x1F
                g = (v >> 5) & 0x3F
                b = v & 0x1F
                px[x, y] = (r * 255 // 31, g * 255 // 63, b * 255 // 31, 255)
    elif bpp == 24:
        for y in range(h):
            row = rows[y * rowlen:(y + 1) * rowlen]
            for x in range(w):
                b, g, r = row[3 * x], row[3 * x + 1], row[3 * x + 2]
                px[x, y] = (r, g, b, 255)
    elif bpp == 32:
        for y in range(h):
            row = rows[y * rowlen:(y + 1) * rowlen]
            for x in range(w):
                b, g, r, a = row[4 * x:4 * x + 4]
                px[x, y] = (r, g, b, a)
    else:
        return None, None
    return img, (w, h, bpp, rowlen, ncolors, transp)


def cmd_list(path):
    data, version, items = read_deck(path)
    print("version", version, "count", len(items), "bytes", len(data))
    for i, (s, e) in enumerate(items):
        img, meta = decode_image(data, s, e)
        print(i, s, e - s, meta)


def cmd_dump(path, outdir):
    data, version, items = read_deck(path)
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for i, (s, e) in enumerate(items):
        img, meta = decode_image(data, s, e)
        if img is not None:
            img.save(os.path.join(outdir, "%04d.png" % i))
            n += 1
    print("dumped", n, "images to", outdir)


def cmd_sheet(path, out):
    data, version, items = read_deck(path)
    imgs = []
    for i, (s, e) in enumerate(items):
        img, meta = decode_image(data, s, e)
        if img is not None:
            imgs.append((i, img))
    cell = 48
    cols = 32
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (20, 20, 20))
    for k, (i, img) in enumerate(imgs):
        im = img.copy()
        im.thumbnail((cell - 2, cell - 2))
        x = (k % cols) * cell + (cell - im.width) // 2
        y = (k // cols) * cell + (cell - im.height) // 2
        sheet.paste(im, (x, y), im)
    sheet.save(out)
    print("sheet", out, len(imgs), "images")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "list":
        cmd_list(sys.argv[2])
    elif cmd == "dump":
        cmd_dump(sys.argv[2], sys.argv[3])
    elif cmd == "sheet":
        cmd_sheet(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
