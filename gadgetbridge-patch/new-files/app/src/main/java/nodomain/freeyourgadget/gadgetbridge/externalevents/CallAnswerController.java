/*  Gadgetbridge fork - answer an incoming call that the band asked for.
 *
 *  The Mi Band 4 has no speaker and no microphone, so the band cannot carry
 *  the call itself. It only sends a Bluetooth message. This class turns that
 *  message into "answer the ringing call" on the phone.
 *
 *  =====================================================================
 *  ADAPT HERE: if answering does not work on a specific phone, this is the
 *  only file to change. The steps below run in order and stop at the first
 *  one that really answered the call. Each step is checked against the real
 *  call state, because some phones accept the request and then do nothing.
 *  Add a step, remove a step, or reorder them.
 *  =====================================================================
 *
 *  Tuned for a Poco X7 Pro (Xiaomi HyperOS, Android 17):
 *    - HyperOS (like MIUI) blocks background activity starts, so no step
 *      here starts an activity. The accessibility step clicks the button
 *      that the phone already shows.
 *    - acceptRingingCall() is deprecated and HyperOS may ignore it without
 *      an error. The call state then stays "ringing", so the next step runs.
 *    - Keep the screen of the phone reachable: a locked screen still draws
 *      the incoming-call screen, and its answer button is clickable.
 */
package nodomain.freeyourgadget.gadgetbridge.externalevents;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.media.AudioManager;
import android.os.Build;
import android.os.SystemClock;
import android.telecom.TelecomManager;
import android.telephony.TelephonyManager;
import android.view.KeyEvent;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class CallAnswerController {
    private static final Logger LOG = LoggerFactory.getLogger(CallAnswerController.class);

    /** How long one step may take before the next step starts. */
    private static final int STEP_TIMEOUT_MS = 1500;
    private static final int POLL_MS = 100;

    /** Returned by telephonyState() when Android does not give the call state. */
    private static final int UNKNOWN_STATE = -1;

    private CallAnswerController() {
    }

    /** Try to answer the ringing call. Returns true when the call is active. */
    public static boolean answer(Context context) {
        LOG.info("ANSWER: start on {} {} (Android {})",
                Build.MANUFACTURER, Build.MODEL, Build.VERSION.RELEASE);
        logRawState(context, "before any step");

        // The phone may have answered already, for example by the user. Only a
        // call that is really picked up counts as active. A ringing call is not
        // active: TelecomManager.isInCall() and AudioManager.MODE_IN_CALL are
        // both true while the phone rings, so they are not used any more.
        if (isCallActive(context)) {
            LOG.info("ANSWER: the call is active already, nothing to answer");
            return true;
        }
        if (!isCallRinging(context)) {
            LOG.warn("ANSWER: Android does not report a ringing call (see the raw "
                    + "state above), the steps below may not answer");
        }

        // Step 1: the normal telephony path. Needs ANSWER_PHONE_CALLS, which
        // the user grants in Android settings. Works on the Google phone app
        // on most phones. HyperOS sometimes ignores the request silently, so
        // the result is checked against the real call state.
        LOG.info("ANSWER: step 1/3 = TelecomManager.acceptRingingCall()");
        if (answerWithTelecom(context)) {
            LOG.info("ANSWER: step 1/3 answered the call");
            return true;
        }
        LOG.info("ANSWER: step 1/3 did not answer");

        // Step 2: a headset-style key event. Many VoIP apps (WhatsApp,
        // Telegram, Signal) answer on this, and the phone app usually does
        // too, because it treats it as a wired-headset button.
        LOG.info("ANSWER: step 2/3 = KEYCODE_HEADSETHOOK");
        if (sendHeadsetHook(context)) {
            LOG.info("ANSWER: step 2/3 answered the call");
            return true;
        }
        LOG.info("ANSWER: step 2/3 did not answer");

        // Step 3: click the answer button of whatever screen is showing.
        // Needs the accessibility service to be switched on by the user.
        LOG.info("ANSWER: step 3/3 = accessibility click on the answer button");
        if (CallAnswerAccessibilityService.clickAnswerButton()
                && waitForCallActive(context)) {
            LOG.info("ANSWER: step 3/3 answered the call");
            return true;
        }

        LOG.warn("ANSWER: every step failed, the call is still {}. Check the "
                + "permissions and the accessibility service, or edit "
                + "CallAnswerController.", stateName(context));
        return false;
    }

    private static boolean answerWithTelecom(Context context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
            return false;
        }
        if (context.checkSelfPermission(Manifest.permission.ANSWER_PHONE_CALLS)
                != PackageManager.PERMISSION_GRANTED) {
            LOG.info("No ANSWER_PHONE_CALLS permission, skipping the telephony path");
            return false;
        }
        try {
            TelecomManager telecom = (TelecomManager) context.getSystemService(Context.TELECOM_SERVICE);
            if (telecom == null) {
                return false;
            }
            // Deprecated since Android 10 but still implemented on most
            // phones. Google suggests InCallService for wearables, which
            // would mean becoming the default phone app. Too much for this job.
            // The method returns nothing, so success is read from the call state.
            @SuppressWarnings("deprecation")
            final TelecomManager manager = telecom;
            manager.acceptRingingCall();
            LOG.info("acceptRingingCall() called, waiting for the call state");
            return waitForCallActive(context);
        } catch (Throwable t) {
            LOG.warn("acceptRingingCall() failed", t);
            return false;
        }
    }

    private static boolean sendHeadsetHook(Context context) {
        try {
            AudioManager audio = (AudioManager) context.getSystemService(Context.AUDIO_SERVICE);
            if (audio == null) {
                return false;
            }
            long now = SystemClock.uptimeMillis();
            audio.dispatchMediaKeyEvent(new KeyEvent(now, now, KeyEvent.ACTION_DOWN,
                    KeyEvent.KEYCODE_HEADSETHOOK, 0));
            audio.dispatchMediaKeyEvent(new KeyEvent(now, now, KeyEvent.ACTION_UP,
                    KeyEvent.KEYCODE_HEADSETHOOK, 0));
            LOG.info("Sent KEYCODE_HEADSETHOOK, waiting for the call state");
            return waitForCallActive(context);
        } catch (Throwable t) {
            LOG.warn("Could not send the headset key", t);
            return false;
        }
    }

    /** A short text for the log. */
    private static String stateName(Context context) {
        if (isCallActive(context)) {
            return "in a call";
        }
        return isCallRinging(context) ? "ringing" : "not in a call";
    }

    /** Write the raw values of every state source, so one log line explains the rest. */
    private static void logRawState(Context context, String when) {
        LOG.info("ANSWER: raw state {}: telephony={}, audioMode={}, telecom.isInCall={}, "
                        + "telecom.isInManagedCall={}, -> {}",
                when, telephonyStateName(context), audioModeName(context),
                telecomInCall(context), telecomInManagedCall(context), stateName(context));
    }

    /** The TelephonyManager call state. This is the source that tells ringing from offhook. */
    private static int telephonyState(Context context) {
        try {
            if (context.checkSelfPermission(Manifest.permission.READ_PHONE_STATE)
                    != PackageManager.PERMISSION_GRANTED) {
                return UNKNOWN_STATE;
            }
            TelephonyManager tm = (TelephonyManager) context.getSystemService(Context.TELEPHONY_SERVICE);
            return tm == null ? UNKNOWN_STATE : tm.getCallState();
        } catch (Throwable t) {
            return UNKNOWN_STATE;
        }
    }

    private static String telephonyStateName(Context context) {
        switch (telephonyState(context)) {
            case TelephonyManager.CALL_STATE_IDLE:
                return "idle";
            case TelephonyManager.CALL_STATE_RINGING:
                return "ringing";
            case TelephonyManager.CALL_STATE_OFFHOOK:
                return "offhook";
            default:
                return "unknown (no READ_PHONE_STATE permission?)";
        }
    }

    private static int audioMode(Context context) {
        try {
            AudioManager audio = (AudioManager) context.getSystemService(Context.AUDIO_SERVICE);
            return audio == null ? -1 : audio.getMode();
        } catch (Throwable t) {
            return -1;
        }
    }

    private static String audioModeName(Context context) {
        switch (audioMode(context)) {
            case AudioManager.MODE_NORMAL:
                return "normal";
            case AudioManager.MODE_RINGTONE:
                return "ringtone";
            case AudioManager.MODE_IN_CALL:
                return "in_call";
            case AudioManager.MODE_IN_COMMUNICATION:
                return "in_communication";
            default:
                return "other";
        }
    }

    private static boolean telecomInCall(Context context) {
        try {
            TelecomManager telecom = (TelecomManager) context.getSystemService(Context.TELECOM_SERVICE);
            return telecom != null && telecom.isInCall();
        } catch (Throwable t) {
            return false;
        }
    }

    private static boolean telecomInManagedCall(Context context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) {
            return false;
        }
        try {
            TelecomManager telecom = (TelecomManager) context.getSystemService(Context.TELECOM_SERVICE);
            return telecom != null && telecom.isInManagedCall();
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * True only for a call that is really picked up.
     *
     * The telephony state is used first, because it reports "ringing" and
     * "offhook" apart. TelecomManager.isInCall() is true for a ringing call too
     * (it is true on HyperOS while the phone rings), so it is only a last resort.
     */
    private static boolean isCallActive(Context context) {
        int state = telephonyState(context);
        if (state != UNKNOWN_STATE) {
            return state == TelephonyManager.CALL_STATE_OFFHOOK;
        }
        // Without READ_PHONE_STATE only a VoIP call can be seen. MODE_IN_CALL is
        // left out on purpose: some phones set it while ringing.
        return audioMode(context) == AudioManager.MODE_IN_COMMUNICATION;
    }

    /** True when Android reports a ringing call. */
    private static boolean isCallRinging(Context context) {
        int state = telephonyState(context);
        if (state != UNKNOWN_STATE) {
            return state == TelephonyManager.CALL_STATE_RINGING;
        }
        return telecomInCall(context);
    }

    private static boolean waitForCallActive(Context context) {
        final long end = SystemClock.uptimeMillis() + STEP_TIMEOUT_MS;
        while (SystemClock.uptimeMillis() < end) {
            if (isCallActive(context)) {
                LOG.info("ANSWER: the call state changed to in a call");
                return true;
            }
            SystemClock.sleep(POLL_MS);
        }
        LOG.info("ANSWER: no change after this step, the call is still not in a call");
        return false;
    }
}
