/*  Gadgetbridge fork - accessibility fallback for answering calls.
 *
 *  Some phones block the telephony answer call, and VoIP apps (WhatsApp,
 *  Telegram, Signal) always need a different route. This service looks for a
 *  button whose text, description or resource id means "answer" and clicks it.
 *
 *  This is the last step on a Poco X7 Pro (HyperOS): it works on the Google
 *  phone app and on the Xiaomi in-call screen, because it only clicks a
 *  button that the phone already shows. It never starts an activity, which
 *  HyperOS would block.
 *
 *  The user must switch this service on in Android settings:
 *    Settings -> Accessibility -> Downloaded apps -> Gadgetbridge call answer
 *  A sideloaded APK needs "Allow restricted settings" first, see
 *  docs/fa/app-build.md.
 */
package nodomain.freeyourgadget.gadgetbridge.externalevents;

import android.accessibilityservice.AccessibilityService;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;

public class CallAnswerAccessibilityService extends AccessibilityService {
    private static final Logger LOG = LoggerFactory.getLogger(CallAnswerAccessibilityService.class);

    /** Words that an answer button carries. Add the words of your phone here. */
    private static final String[] ANSWER_LABELS = {
            "answer", "accept", "pick up", "pickup", "answ",
            "\u067E\u0627\u0633\u062E",       // پاسخ
            "\u062C\u0648\u0627\u0628",       // جواب
            "\u0642\u0628\u0648\u0644",       // قبول
            "annehmen", "contestador", "repondre", "rispondi", "contest", "atender",
    };

    /** Resource ids of the answer button, in the Google and Xiaomi phone apps. */
    private static final String[] ANSWER_IDS = {
            "answer", "answer_call", "answercall", "call_answer", "btn_answer",
            "accept_call", "incoming_call_answer",
    };

    /** Words that mean the other button. Never click these. */
    private static final String[] REJECT_LABELS = {
            "decline", "reject", "dismiss", "hang up", "hangup", "end call",
            "\u0631\u062F",                    // رد
            "\u0627\u062A\u0645\u0627\u0645",  // اتمام
    };

    private static volatile CallAnswerAccessibilityService instance;

    @Override
    protected void onServiceConnected() {
        instance = this;
        LOG.info("Call answer accessibility service connected");
    }

    @Override
    public void onDestroy() {
        instance = null;
        super.onDestroy();
    }

    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {
        // Nothing to do: the service acts only when the band asks for it.
    }

    @Override
    public void onInterrupt() {
    }

    /**
     * Click the first answer-like button on the screen.
     *
     * @return true when a button was found and clicked
     */
    public static boolean clickAnswerButton() {
        CallAnswerAccessibilityService service = instance;
        if (service == null) {
            LOG.info("Accessibility service is off, cannot click the answer button");
            return false;
        }
        try {
            boolean clicked = service.clickInWindow(service.getRootInActiveWindow());
            if (clicked) {
                return true;
            }
            // On the locked screen the incoming-call window is not always the
            // active one, so every window is tried.
            List<AccessibilityWindowInfo> windows = service.getWindows();
            if (windows != null) {
                for (AccessibilityWindowInfo window : windows) {
                    if (service.clickInWindow(window.getRoot())) {
                        return true;
                    }
                }
            }
        } catch (Throwable t) {
            LOG.warn("Accessibility click failed", t);
        }
        return false;
    }

    private boolean clickInWindow(AccessibilityNodeInfo root) {
        if (root == null) {
            return false;
        }
        AccessibilityNodeInfo node = findByLabel(root);
        if (node == null) {
            return false;
        }
        AccessibilityNodeInfo clickable = node;
        while (clickable != null && !clickable.isClickable()) {
            clickable = clickable.getParent();
        }
        if (clickable == null) {
            return false;
        }
        boolean ok = clickable.performAction(AccessibilityNodeInfo.ACTION_CLICK);
        LOG.info("Clicked the answer button: {}", ok);
        return ok;
    }

    private AccessibilityNodeInfo findByLabel(AccessibilityNodeInfo root) {
        if (root == null) {
            return null;
        }
        if (isAnswerNode(root)) {
            return root;
        }
        for (int i = 0; i < root.getChildCount(); i++) {
            AccessibilityNodeInfo found = findByLabel(root.getChild(i));
            if (found != null) {
                return found;
            }
        }
        return null;
    }

    private boolean isAnswerNode(AccessibilityNodeInfo node) {
        if (matches(node.getText()) || matches(node.getContentDescription())) {
            return true;
        }
        CharSequence id = node.getViewIdResourceName();
        if (id == null) {
            return false;
        }
        String lower = id.toString().toLowerCase();
        for (String part : ANSWER_IDS) {
            if (lower.contains(part) && !matchesReject(lower)) {
                return true;
            }
        }
        return false;
    }

    private boolean matches(CharSequence text) {
        if (text == null) {
            return false;
        }
        String lower = text.toString().toLowerCase();
        if (matchesReject(lower)) {
            return false;
        }
        for (String label : ANSWER_LABELS) {
            if (lower.contains(label)) {
                return true;
            }
        }
        return false;
    }

    private boolean matchesReject(String lower) {
        for (String label : REJECT_LABELS) {
            if (lower.contains(label)) {
                return true;
            }
        }
        return false;
    }
}
