"""Output guards applied to every generated reply before it reaches a customer.

Phase 8 showed two failure modes that more training data did not remove:
  * inventing figures when the context lacks them ("30-45 days", "2 USD/CBM")
  * calculating quotations ("20 x 25 kg = 500 kg ... USD 6500")
Both produce numbers that appear neither in the retrieved context nor in the
conversation, so one check catches both. A guarded reply is replaced by a
safe, language-matched answer; the raw reply is logged for review.
"""

from training.language import detect_language
from training.validate_dataset import numbers_in

SAFE_REPLIES = {
    "en": ("I don't have confirmed information to answer that accurately here. Please ask the AB Store team "
           "to confirm, or use the human support option if your question is about an order or a payment."),
    "sw": ("Sina taarifa zilizothibitishwa za kujibu hilo kwa usahihi hapa. Tafadhali iulize timu ya AB Store "
           "ithibitishe, au tumia chaguo la msaada wa mhudumu ikiwa swali lako linahusu oda au malipo."),
}


def check_reply(reply: str, stopped: bool, context: str, conversation: str, language: str | None = None) -> dict:
    """Return {"ok": bool, "reason": str|None, "ungrounded": [..]}.

    language: the requested reply language. A reply detected as the OTHER
    language fails (user testing: an English question after Kiswahili turns
    was answered in Kiswahili). Short/ambiguous replies ("unknown") pass."""
    if not stopped:
        return {"ok": False, "reason": "truncated", "ungrounded": []}
    if not reply.strip():
        return {"ok": False, "reason": "empty", "ungrounded": []}
    detected = detect_language(reply)
    if language and detected not in ("unknown", language):
        return {"ok": False, "reason": "wrong_language", "ungrounded": [], "detected_language": detected}
    ungrounded = sorted(numbers_in(reply) - numbers_in(context) - numbers_in(conversation))
    if ungrounded:
        return {"ok": False, "reason": "ungrounded_numbers", "ungrounded": [f"{n:g}" for n in ungrounded]}
    return {"ok": True, "reason": None, "ungrounded": []}
