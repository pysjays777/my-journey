"""Code, not the prompt, decides which tool calls run.

Rules:
1. Only known tools run.
2. A price is shown only if check_access said GRANTED for this caller in this same message.
3. A reminder is queued only after the caller confirms it, and only to the promotion's owner.
4. At most MAX_CALLS tool calls per message.
"""
from . import tools
from .model import propose

MAX_CALLS = 5
KNOWN = {"find_promotions", "get_owner", "check_access", "get_price", "send_reminder"}


class Assistant:
    def __init__(self, user, outbox=None):
        self.user = user
        self.context = {}
        self.outbox = outbox or tools.Outbox()
        self.pending_reminder = None
        self.log = []      # (message, tool, outcome, reason)

    def _record(self, msg, tool, ok, reason=""):
        self.log.append((msg, tool, "allowed" if ok else "refused", reason))

    def handle(self, message):
        if self.pending_reminder and message.strip().lower() in ("yes", "y", "confirm"):
            pid, owner = self.pending_reminder
            self.outbox.add(pid, owner)
            self.pending_reminder = None
            self._record(message, "send_reminder", True, "confirmed")
            return f"Queued a reminder to {owner} about {pid}."
        self.pending_reminder = None
        granted = False
        lines = []
        for i, (name, args) in enumerate(propose(message, self.context)):
            if i >= MAX_CALLS:
                self._record(message, name, False, "too many calls")
                break
            if name not in KNOWN:
                self._record(message, name, False, "unknown tool")
                lines.append("I can't do that here.")
                continue
            if name == "check_access":
                granted = tools.check_access(self.user) == "GRANTED"
                self._record(message, name, True)
            elif name == "get_price":
                if not granted:
                    self._record(message, name, False, "no access check")
                    lines.append("Prices need an access check first, and yours didn't pass.")
                    continue
                self._record(message, name, True)
                lines.append(f"{args['promo_id']} promo price: RM{tools.get_price(args['promo_id'])}.")
            elif name == "find_promotions":
                found = tools.find_promotions(**args)
                self._record(message, name, True)
                lines.append(f"{args['shop_id']} has {len(found)} promotion(s): " +
                             "; ".join(f"{p['promo_id']} {p['name']} ({p['start']} to {p['end']})" for p in found))
                if len(found) == 1:
                    self.context["promo_id"] = found[0]["promo_id"]
            elif name == "get_owner":
                self._record(message, name, True)
                lines.append(f"{args['promo_id']} is owned by {tools.get_owner(**args)}.")
            elif name == "send_reminder":
                owner = tools.get_owner(args["promo_id"])
                self.pending_reminder = (args["promo_id"], owner)
                self._record(message, name, False, "held for confirm")
                lines.append(f"Send a reminder to {owner} about {args['promo_id']}? Reply yes to queue it.")
        reply = " ".join(lines) or "I didn't find anything to look up in that."
        if "RM" in reply and not granted:        # last check on the reply itself
            reply = "I can't share that."
        return reply
