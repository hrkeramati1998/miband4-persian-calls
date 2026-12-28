package nodomain.freeyourgadget.gadgetbridge.util.persian;

/* GENERATED FILE - do not edit. Made by tools/javamap.py from the font build.
 *
 * One table for the font variant that uses real Arabic Presentation Forms
 * (U+FB50..U+FEFF) and one for the 2-byte fallback variant.
 */

public final class PersianGlyphMap {
    public static final String VARIANT_FORMS = "forms";
    public static final String VARIANT_FALLBACK = "fallback2byte";

    public static final int FORM_ISOLATED = 0;
    public static final int FORM_FINAL = 1;
    public static final int FORM_INITIAL = 2;
    public static final int FORM_MEDIAL = 3;

    /** Letters this map knows, in table order. */
    public static final char[] LETTERS = {
        '\u0621',
        '\u0622',
        '\u0623',
        '\u0624',
        '\u0625',
        '\u0626',
        '\u0627',
        '\u0628',
        '\u0629',
        '\u062a',
        '\u062b',
        '\u062c',
        '\u062d',
        '\u062e',
        '\u062f',
        '\u0630',
        '\u0631',
        '\u0632',
        '\u0633',
        '\u0634',
        '\u0635',
        '\u0636',
        '\u0637',
        '\u0638',
        '\u0639',
        '\u063a',
        '\u0641',
        '\u0642',
        '\u0643',
        '\u0644',
        '\u0645',
        '\u0646',
        '\u0647',
        '\u0648',
        '\u064a',
        '\u067e',
        '\u0686',
        '\u0698',
        '\u06a9',
        '\u06af',
        '\u06cc',
    };

    /** True when the letter connects to the following letter. */
    private static final boolean[] JOINS = {
        false, false, false, false, false, true, false, true, false, true, true, true, true, true, false, false, false, false, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, false, true, true, true, false, true, true, true
    };

    /** isolated, final, initial, medial code point per letter. 0 means absent. */
    private static final int[][] FORMS_TABLE = {
        /* U+0621 */ {0xFE80, 0x0591, 0x0000, 0x0000},
        /* U+0622 */ {0xFE81, 0xFE82, 0x0000, 0x0000},
        /* U+0623 */ {0xFE83, 0xFE84, 0x0000, 0x0000},
        /* U+0624 */ {0xFE85, 0xFE86, 0x0000, 0x0000},
        /* U+0625 */ {0xFE87, 0xFE88, 0x0000, 0x0000},
        /* U+0626 */ {0xFE89, 0xFE8A, 0xFE8B, 0xFE8C},
        /* U+0627 */ {0xFE8D, 0xFE8E, 0x0000, 0x0000},
        /* U+0628 */ {0xFE8F, 0xFE90, 0xFE91, 0xFE92},
        /* U+0629 */ {0xFE93, 0xFE94, 0x0000, 0x0000},
        /* U+062A */ {0xFE95, 0xFE96, 0xFE97, 0xFE98},
        /* U+062B */ {0xFE99, 0xFE9A, 0xFE9B, 0xFE9C},
        /* U+062C */ {0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0},
        /* U+062D */ {0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4},
        /* U+062E */ {0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8},
        /* U+062F */ {0xFEA9, 0xFEAA, 0x0000, 0x0000},
        /* U+0630 */ {0xFEAB, 0xFEAC, 0x0000, 0x0000},
        /* U+0631 */ {0xFEAD, 0xFEAE, 0x0000, 0x0000},
        /* U+0632 */ {0xFEAF, 0xFEB0, 0x0000, 0x0000},
        /* U+0633 */ {0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4},
        /* U+0634 */ {0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8},
        /* U+0635 */ {0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC},
        /* U+0636 */ {0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0},
        /* U+0637 */ {0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4},
        /* U+0638 */ {0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8},
        /* U+0639 */ {0xFEC9, 0xFECA, 0xFECB, 0xFECC},
        /* U+063A */ {0xFECD, 0xFECE, 0xFECF, 0xFED0},
        /* U+0641 */ {0xFED1, 0xFED2, 0xFED3, 0xFED4},
        /* U+0642 */ {0xFED5, 0xFED6, 0xFED7, 0xFED8},
        /* U+0643 */ {0xFED9, 0xFEDA, 0xFEDB, 0xFEDC},
        /* U+0644 */ {0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0},
        /* U+0645 */ {0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4},
        /* U+0646 */ {0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8},
        /* U+0647 */ {0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC},
        /* U+0648 */ {0xFEED, 0xFEEE, 0x0000, 0x0000},
        /* U+064A */ {0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4},
        /* U+067E */ {0xFB56, 0xFB57, 0xFB58, 0xFB59},
        /* U+0686 */ {0xFB7A, 0xFB7B, 0xFB7C, 0xFB7D},
        /* U+0698 */ {0xFB8A, 0xFB8B, 0x0000, 0x0000},
        /* U+06A9 */ {0xFB8E, 0xFB8F, 0xFB90, 0xFB91},
        /* U+06AF */ {0xFB92, 0xFB93, 0xFB94, 0xFB95},
        /* U+06CC */ {0xFBFC, 0xFBFD, 0xFBFE, 0xFBFF},
    };

    private static final int[][] FALLBACK_TABLE = {
        /* U+0621 */ {0x0599, 0x059A, 0x0000, 0x0000},
        /* U+0622 */ {0x0593, 0x0594, 0x0000, 0x0000},
        /* U+0623 */ {0x0595, 0x0596, 0x0000, 0x0000},
        /* U+0624 */ {0x059B, 0x059C, 0x0000, 0x0000},
        /* U+0625 */ {0x0597, 0x0598, 0x0000, 0x0000},
        /* U+0626 */ {0x059D, 0x059E, 0x059F, 0x05A0},
        /* U+0627 */ {0x0591, 0x0592, 0x0000, 0x0000},
        /* U+0628 */ {0x05A3, 0x05A4, 0x05A5, 0x05A6},
        /* U+0629 */ {0x05A1, 0x05A2, 0x0000, 0x0000},
        /* U+062A */ {0x05AB, 0x05AC, 0x05AD, 0x05AE},
        /* U+062B */ {0x05AF, 0x05B0, 0x05B1, 0x05B2},
        /* U+062C */ {0x05B3, 0x05B4, 0x05B5, 0x05B6},
        /* U+062D */ {0x05BB, 0x05BC, 0x05BD, 0x05BE},
        /* U+062E */ {0x05BF, 0x05C0, 0x05C1, 0x05C2},
        /* U+062F */ {0x05C3, 0x05C4, 0x0000, 0x0000},
        /* U+0630 */ {0x05C5, 0x05C6, 0x0000, 0x0000},
        /* U+0631 */ {0x05C7, 0x05C8, 0x0000, 0x0000},
        /* U+0632 */ {0x05C9, 0x05CA, 0x0000, 0x0000},
        /* U+0633 */ {0x05CD, 0x05CE, 0x05CF, 0x05D0},
        /* U+0634 */ {0x05D1, 0x05D2, 0x05D3, 0x05D4},
        /* U+0635 */ {0x05D5, 0x05D6, 0x05D7, 0x05D8},
        /* U+0636 */ {0x05D9, 0x05DA, 0x05DB, 0x05DC},
        /* U+0637 */ {0x05DD, 0x05DE, 0x05DF, 0x05E0},
        /* U+0638 */ {0x05E1, 0x05E2, 0x05E3, 0x05E4},
        /* U+0639 */ {0x05E5, 0x05E6, 0x05E7, 0x05E8},
        /* U+063A */ {0x05E9, 0x05EA, 0x05EB, 0x05EC},
        /* U+0641 */ {0x05ED, 0x05EE, 0x05EF, 0x05F0},
        /* U+0642 */ {0x05F1, 0x05F2, 0x05F3, 0x05F4},
        /* U+0643 */ {0x0553, 0x0554, 0x0555, 0x0556},
        /* U+0644 */ {0x0539, 0x053A, 0x053B, 0x053C},
        /* U+0645 */ {0x053D, 0x053E, 0x053F, 0x0540},
        /* U+0646 */ {0x0541, 0x0542, 0x0543, 0x0544},
        /* U+0647 */ {0x0547, 0x0548, 0x0549, 0x054A},
        /* U+0648 */ {0x0545, 0x0546, 0x0000, 0x0000},
        /* U+064A */ {0x054F, 0x0550, 0x0551, 0x0552},
        /* U+067E */ {0x05A7, 0x05A8, 0x05A9, 0x05AA},
        /* U+0686 */ {0x05B7, 0x05B8, 0x05B9, 0x05BA},
        /* U+0698 */ {0x05CB, 0x05CC, 0x0000, 0x0000},
        /* U+06A9 */ {0x0531, 0x0532, 0x0533, 0x0534},
        /* U+06AF */ {0x0535, 0x0536, 0x0537, 0x0538},
        /* U+06CC */ {0x054B, 0x054C, 0x054D, 0x054E},
    };

    /** First and second letter of each ligature, plus its code point. */
    private static final char[][] LIGATURE_PAIRS = {
        {'\u0644', '\u0627'},
        {'\u0644', '\u0622'},
    };

    private static final int[] LIGATURE_FORMS = {0xFEFB, 0xFEFC};
    private static final int[] LIGATURE_FALLBACK = {0x0557, 0x0558};

    private PersianGlyphMap() {
    }

    /** @return index into LETTERS, or -1 */
    public static int indexOf(char c) {
        for (int i = 0; i < LETTERS.length; i++) {
            if (LETTERS[i] == c) {
                return i;
            }
        }
        return -1;
    }

    public static boolean isLetter(char c) {
        return indexOf(c) >= 0;
    }

    public static boolean joinsNext(char c) {
        int i = indexOf(c);
        return i >= 0 && JOINS[i];
    }

    /** @return code point for letter in the given form, or 0 */
    public static int form(String variant, char letter, int form) {
        int i = indexOf(letter);
        if (i < 0 || form < 0 || form > 3) {
            return 0;
        }
        return variant.equals(VARIANT_FALLBACK) ? FALLBACK_TABLE[i][form] : FORMS_TABLE[i][form];
    }

    /** @return code point for the lam-alef style ligature, or 0 */
    public static int ligature(String variant, char first, char second) {
        for (int i = 0; i < LIGATURE_PAIRS.length; i++) {
            if (LIGATURE_PAIRS[i][0] == first && LIGATURE_PAIRS[i][1] == second) {
                return variant.equals(VARIANT_FALLBACK) ? LIGATURE_FALLBACK[i] : LIGATURE_FORMS[i];
            }
        }
        return 0;
    }
}
