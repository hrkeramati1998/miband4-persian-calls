#!/usr/bin/env python3
"""Emit the Java glyph map that the Gadgetbridge fork uses.

The phone app and the font must agree on one code point per shaped glyph.
This reads the JSON maps written by `persian_font.py build` and produces one
ASCII-only Java file that carries both variants.

Usage:
  javamap.py --forms out/map_forms.json --fallback out/map_fallback.json \
      --out phone/gadgetbridge/app/src/main/java/.../PersianGlyphMap.java
"""
from __future__ import annotations

import argparse
import json
import os

FORMS = ("isolated", "final", "initial", "medial")


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def esc(ch: str) -> str:
    cp = ord(ch)
    if cp < 0x80:
        return "'\\u%04x'" % cp if ch in "'\\" else "'%s'" % ch
    return "'\\u%04x'" % cp


def table(doc: dict, letters: list[str]) -> list[list[int]]:
    rows = []
    for ch in letters:
        forms = doc.get("forms", {}).get(ch, {})
        rows.append([int(forms.get(f, "0"), 16) for f in FORMS])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--forms", required=True)
    ap.add_argument("--fallback", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--package", default="nodomain.freeyourgadget.gadgetbridge.util.persian")
    a = ap.parse_args()

    forms_doc, fallback_doc = load(a.forms), load(a.fallback)
    letters = sorted(forms_doc["joins_next"], key=ord)
    joins = [forms_doc["joins_next"][ch] for ch in letters]

    def rows_to_java(rows: list[list[int]]) -> str:
        lines = []
        for ch, r in zip(letters, rows):
            lines.append("        /* %s */ {%s}," % (
                "U+%04X" % ord(ch), ", ".join("0x%04X" % v for v in r)))
        return "\n".join(lines)

    lig_names = list(forms_doc.get("ligatures", {}))
    lig_texts = [forms_doc["ligatures"][n]["text"] for n in lig_names]
    lig_forms = [int(forms_doc["ligatures"][n]["cp"], 16) for n in lig_names]
    lig_fb = [int(fallback_doc.get("ligatures", {}).get(n, {}).get("cp", "0"), 16)
              for n in lig_names]

    src = f"""package {a.package};

/* GENERATED FILE - do not edit. Made by tools/javamap.py from the font build.
 *
 * One table for the font variant that uses real Arabic Presentation Forms
 * (U+FB50..U+FEFF) and one for the 2-byte fallback variant.
 */

public final class PersianGlyphMap {{
    public static final String VARIANT_FORMS = "forms";
    public static final String VARIANT_FALLBACK = "fallback2byte";

    public static final int FORM_ISOLATED = 0;
    public static final int FORM_FINAL = 1;
    public static final int FORM_INITIAL = 2;
    public static final int FORM_MEDIAL = 3;

    /** Letters this map knows, in table order. */
    public static final char[] LETTERS = {{
{chr(10).join('        ' + esc(ch) + ',' for ch in letters)}
    }};

    /** True when the letter connects to the following letter. */
    private static final boolean[] JOINS = {{
        {", ".join("true" if j else "false" for j in joins)}
    }};

    /** isolated, final, initial, medial code point per letter. 0 means absent. */
    private static final int[][] FORMS_TABLE = {{
{rows_to_java(table(forms_doc, letters))}
    }};

    private static final int[][] FALLBACK_TABLE = {{
{rows_to_java(table(fallback_doc, letters))}
    }};

    /** First and second letter of each ligature, plus its code point. */
    private static final char[][] LIGATURE_PAIRS = {{
{chr(10).join('        {%s, %s},' % (esc(t[0]), esc(t[1])) for t in lig_texts)}
    }};

    private static final int[] LIGATURE_FORMS = {{{", ".join("0x%04X" % v for v in lig_forms)}}};
    private static final int[] LIGATURE_FALLBACK = {{{", ".join("0x%04X" % v for v in lig_fb)}}};

    private PersianGlyphMap() {{
    }}

    /** @return index into LETTERS, or -1 */
    public static int indexOf(char c) {{
        for (int i = 0; i < LETTERS.length; i++) {{
            if (LETTERS[i] == c) {{
                return i;
            }}
        }}
        return -1;
    }}

    public static boolean isLetter(char c) {{
        return indexOf(c) >= 0;
    }}

    public static boolean joinsNext(char c) {{
        int i = indexOf(c);
        return i >= 0 && JOINS[i];
    }}

    /** @return code point for letter in the given form, or 0 */
    public static int form(String variant, char letter, int form) {{
        int i = indexOf(letter);
        if (i < 0 || form < 0 || form > 3) {{
            return 0;
        }}
        return variant.equals(VARIANT_FALLBACK) ? FALLBACK_TABLE[i][form] : FORMS_TABLE[i][form];
    }}

    /** @return code point for the lam-alef style ligature, or 0 */
    public static int ligature(String variant, char first, char second) {{
        for (int i = 0; i < LIGATURE_PAIRS.length; i++) {{
            if (LIGATURE_PAIRS[i][0] == first && LIGATURE_PAIRS[i][1] == second) {{
                return variant.equals(VARIANT_FALLBACK) ? LIGATURE_FALLBACK[i] : LIGATURE_FORMS[i];
            }}
        }}
        return 0;
    }}
}}
"""
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="ascii") as f:
        f.write(src)
    print(f"wrote {a.out}: {len(letters)} letters, {len(lig_names)} ligatures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
