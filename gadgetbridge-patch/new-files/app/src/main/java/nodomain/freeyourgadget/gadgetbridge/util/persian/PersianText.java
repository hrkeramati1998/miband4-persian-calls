/*  Gadgetbridge fork - Persian text for Mi Band 4.
 *
 *  The band draws every glyph from left to right and does no Arabic
 *  shaping. So the phone must do two jobs before it sends the text:
 *    1. shape: replace each letter with the joined form (isolated, final,
 *       initial or medial) that the band's font carries
 *    2. reorder: put the result in visual order and wrap each line
 *
 *  This class is plain Java with no Android dependency, so it can be tested
 *  on a desktop JVM. See phone/test/PersianTextTest.java in the original
 *  project.
 */
package nodomain.freeyourgadget.gadgetbridge.util.persian;

public final class PersianText {
    private static final char ZWNJ = '\u200C';
    private static final char ZWJ = '\u200D';
    private static final char TATWEEL = '\u0640';
    private static final char LAM = '\u0644';
    private static final char ALEF = '\u0627';
    private static final char ALEF_MADDA = '\u0622';
    /** Latin text and numbers stay in reading order inside Persian text. */
    private static final int MAX_SANE_LINE = 200;

    private PersianText() {
    }

    /**
     * Prepare text for the band.
     *
     * @param text      notification body or caller name
     * @param variant   {@link PersianGlyphMap#VARIANT_FORMS} or
     *                  {@link PersianGlyphMap#VARIANT_FALLBACK}; must match the
     *                  font that is installed on the band
     * @param maxChars  characters per line, 0 for no wrapping
     * @return text that the band draws correctly, or the input if it has no
     *         Persian letters
     */
    public static String forBand(String text, String variant, int maxChars) {
        if (text == null || text.isEmpty() || !hasRtl(text)) {
            return text;
        }
        // A NUL separates the sender, subject and body fields on the band, so
        // process every segment on its own and keep the field order.
        StringBuilder out = new StringBuilder(text.length() + 16);
        int start = 0;
        for (int i = 0; i <= text.length(); i++) {
            if (i == text.length() || text.charAt(i) == '\0') {
                String segment = text.substring(start, i);
                String shaped = shape(segment, variant);
                String wrapped = maxChars > 0 && maxChars < MAX_SANE_LINE
                        ? wrap(shaped, maxChars) : shaped;
                out.append(bidi(wrapped));
                if (i < text.length()) {
                    out.append('\0');
                }
                start = i + 1;
            }
        }
        return out.toString();
    }

    // ------------------------------------------------------------ shaping

    /** Shape only, no reordering. Public so a test can check it directly. */
    public static String shape(String in, String variant) {
        StringBuilder out = new StringBuilder(in.length() + 8);
        int n = in.length();
        for (int i = 0; i < n; i++) {
            char c = in.charAt(i);
            if (c == ZWNJ || c == ZWJ || c == TATWEEL) {
                continue;
            }
            if (c == LAM && i + 1 < n && (in.charAt(i + 1) == ALEF || in.charAt(i + 1) == ALEF_MADDA)) {
                int lig = PersianGlyphMap.ligature(variant, LAM, in.charAt(i + 1));
                if (lig != 0) {
                    out.appendCodePoint(lig);
                    i++;
                    continue;
                }
            }
            if (!PersianGlyphMap.isLetter(c)) {
                out.append(c);
                continue;
            }
            boolean joinPrev = joinsPrevious(in, i);
            boolean joinNext = joinsNext(in, i);
            int form;
            if (joinPrev && joinNext) {
                form = PersianGlyphMap.FORM_MEDIAL;
            } else if (joinPrev) {
                form = PersianGlyphMap.FORM_FINAL;
            } else if (joinNext) {
                form = PersianGlyphMap.FORM_INITIAL;
            } else {
                form = PersianGlyphMap.FORM_ISOLATED;
            }
            int cp = PersianGlyphMap.form(variant, c, form);
            if (cp == 0) {
                // The font has no such shape; fall back to the plain letter,
                // which the font does carry, so the text stays readable.
                out.append(c);
            } else {
                out.appendCodePoint(cp);
            }
        }
        return out.toString();
    }

    /** True when the letter at i connects to the letter before it. */
    private static boolean joinsPrevious(String s, int i) {
        int j = i - 1;
        if (j >= 0 && s.charAt(j) == ZWNJ) {
            return false;
        }
        return j >= 0 && PersianGlyphMap.joinsNext(s.charAt(j));
    }

    /** True when the letter at i connects to the letter after it. */
    private static boolean joinsNext(String s, int i) {
        if (!PersianGlyphMap.joinsNext(s.charAt(i))) {
            return false;
        }
        int j = i + 1;
        while (j < s.length() && (s.charAt(j) == ZWJ || s.charAt(j) == TATWEEL)) {
            j++;
        }
        return j < s.length() && PersianGlyphMap.isLetter(s.charAt(j)) && s.charAt(j) != ZWNJ;
    }

    // ------------------------------------------------------------- wrapping

    private static String wrap(String text, int maxChars) {
        StringBuilder out = new StringBuilder(text.length() + 16);
        for (String line : text.split("\n", -1)) {
            int start = 0;
            while (start < line.length()) {
                int end = Math.min(line.length(), start + maxChars);
                if (end < line.length()) {
                    int space = line.lastIndexOf(' ', end);
                    if (space > start) {
                        end = space;
                    }
                }
                if (out.length() > 0) {
                    out.append('\n');
                }
                out.append(line, start, end);
                start = end;
                while (start < line.length() && line.charAt(start) == ' ') {
                    start++;
                }
            }
            if (line.isEmpty()) {
                out.append('\n');
            }
        }
        return out.toString();
    }

    // ----------------------------------------------------------------- bidi

    public static boolean hasRtl(String s) {
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (PersianGlyphMap.isLetter(c) || (c >= 0xFB50 && c <= 0xFEFF)) {
                return true;
            }
        }
        return false;
    }

    private static String bidi(String text) {
        String[] lines = text.split("\n", -1);
        StringBuilder out = new StringBuilder(text.length() + 8);
        for (int i = 0; i < lines.length; i++) {
            if (i > 0) {
                out.append('\n');
            }
            out.append(bidiLine(lines[i]));
        }
        return out.toString();
    }

    /** Reorder one line: right-to-left letters, but numbers and Latin stay
     *  in reading order. */
    static String bidiLine(String line) {
        if (!hasRtl(line)) {
            return line;
        }
        java.util.List<String> runs = new java.util.ArrayList<>();
        java.util.List<Boolean> ltr = new java.util.ArrayList<>();
        int i = 0;
        while (i < line.length()) {
            int start = i;
            boolean isLtr;
            if (isNumberStart(line, i)) {
                isLtr = true;
                i = digitsEnd(line, i);
            } else if (isLatinLetter(line.charAt(i))) {
                isLtr = true;
                i++;
                while (i < line.length() && isLatinWordChar(line.charAt(i))) {
                    i++;
                }
            } else {
                isLtr = false;
                i++;
                while (i < line.length() && !isNumberStart(line, i)
                        && !isLatinLetter(line.charAt(i))) {
                    i++;
                }
            }
            runs.add(line.substring(start, i));
            ltr.add(isLtr);
        }
        StringBuilder out = new StringBuilder(line.length());
        for (int r = runs.size() - 1; r >= 0; r--) {
            String run = runs.get(r);
            if (ltr.get(r)) {
                out.append(run);
            } else {
                out.append(reverseAndMirror(run));
            }
        }
        return out.toString();
    }

    private static boolean isLatinLetter(char c) {
        return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
    }

    private static boolean isLatinWordChar(char c) {
        return isLatinLetter(c) || isDigit(c) || c == '_' || c == '\'' || c == '-'
                || c == '.' || c == '#' || c == '+' || c == '&';
    }

    private static boolean isDigit(char c) {
        return (c >= '0' && c <= '9') || (c >= 0x06F0 && c <= 0x06F9)
                || (c >= 0x0660 && c <= 0x0669);
    }

    private static boolean isNumberStart(String s, int i) {
        return isDigit(s.charAt(i));
    }

    /** End of a number such as 1234, 3.5, 12:30 or 2026-12-25. */
    private static int digitsEnd(String s, int i) {
        int j = i;
        while (j < s.length()) {
            char c = s.charAt(j);
            if (isDigit(c)) {
                j++;
            } else if ((c == '.' || c == ':' || c == '/' || c == '-' || c == ',')
                    && j + 1 < s.length() && isDigit(s.charAt(j + 1))) {
                j++;
            } else {
                break;
            }
        }
        return j;
    }

    private static String reverseAndMirror(String run) {
        StringBuilder out = new StringBuilder(run.length());
        for (int i = run.length() - 1; i >= 0; i--) {
            out.append(mirror(run.charAt(i)));
        }
        return out.toString();
    }

    private static char mirror(char c) {
        switch (c) {
            case '(':
                return ')';
            case ')':
                return '(';
            case '[':
                return ']';
            case ']':
                return '[';
            case '{':
                return '}';
            case '}':
                return '{';
            case '<':
                return '>';
            case '>':
                return '<';
            default:
                return c;
        }
    }
}
