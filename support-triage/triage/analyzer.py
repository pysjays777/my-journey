"""Analyzers turn a batch of customer messages into issues.

KeywordAnalyzer is deterministic and needs no key, so the demo and tests give the same
result every run. A model-backed analyzer (in production, an LLM such as Claude) sits behind
the same `analyze(messages) -> list[Issue]` interface; `build_prompt` and `parse_reply`
show the contract it follows. Whatever the model returns is validated by code before use.
"""
import json
from dataclasses import dataclass

CATEGORIES = {
    "payment": ["refund", "charged", "payment", "paid twice", "double charge"],
    "delivery": ["late", "not arrived", "where is my", "tracking", "delivery"],
    "wrong_item": ["wrong item", "wrong size", "broken", "damaged", "missing part"],
    "account": ["login", "password", "can't sign in", "otp", "locked"],
}
URGENT = ["charged twice", "paid twice", "double charge", "urgent", "today", "scam", "locked"]
SMALL_TALK = {"hi", "hello", "ok", "okay", "thanks", "thank you", "tq", "👍"}


@dataclass
class Issue:
    category: str
    urgency: str          # "high" or "normal"
    evidence: str         # the message text that supports it


def is_small_talk(messages):
    return all(m.strip().lower() in SMALL_TALK for m in messages)


class KeywordAnalyzer:
    def analyze(self, messages):
        text = " ".join(messages).lower()
        found = []
        for cat, words in CATEGORIES.items():
            hit = next((w for w in words if w in text), None)
            if hit:
                ev = next(m for m in messages if hit in m.lower())
                urgency = "high" if any(u in text for u in URGENT) else "normal"
                found.append(Issue(cat, urgency, ev))
        return found


def build_prompt(open_issues, new_messages):
    return ("Open issues: " + json.dumps(open_issues) + "\nNew messages:\n" + "\n".join(new_messages) +
            '\nReply as JSON: {"issues":[{"category":..., "urgency":"high|normal", "evidence":"<exact message>"}]}')


def parse_reply(text, new_messages):
    """Keep only issues that name a known category and quote a real message."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    out = []
    for i in data.get("issues", []):
        if i.get("category") in CATEGORIES and i.get("evidence") in new_messages:
            out.append(Issue(i["category"], "high" if i.get("urgency") == "high" else "normal", i["evidence"]))
    return out
