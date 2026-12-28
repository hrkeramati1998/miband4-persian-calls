/*  Gadgetbridge fork - the three switches for the Mi Band 4 Persian build.
 *
 *  Edit this one file, then rebuild the APK. No settings screen is added, so
 *  there is nothing to get lost in.
 */
package nodomain.freeyourgadget.gadgetbridge.util.persian;

public final class PersianPrefs {
    /** Turn the Persian shaping and reordering on for outgoing text. */
    public static final boolean RTL_ENABLED = true;

    /**
     * Which font is installed on the band. Must match the .ft file:
     *   PersianGlyphMap.VARIANT_FORMS       for files/persian-fixed.ft
     *   PersianGlyphMap.VARIANT_FALLBACK    for the two-byte font variant
     * If text shows as empty boxes or wrong letters, try the other variant.
     */
    public static final String FONT_VARIANT = PersianGlyphMap.VARIANT_FORMS;

    /** Characters per line. The band's screen fits about 15 to 16 small characters. */
    public static final int MAX_CHARS_PER_LINE = 15;

    /** When true, the band's "mute" button answers the call instead of
     *  silencing the ring. Keep the reject button as it is.
     *
     *  On since the test log of 2026-12-25 showed the mute button on the
     *  Mi Band 4 sends 0x09 (CALL_IGNORE) while the phone is ringing. The red
     *  button sends 0x07 (CALL_REJECT), which still ends the call.
     *  See docs/fa/measure-mute-event.md. */
    public static final boolean ANSWER_ON_MUTE = true;

    private PersianPrefs() {
    }
}
