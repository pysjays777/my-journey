"""Scripted conversations on made-up data."""
from .executor import Assistant

SCRIPTS = [
    ("dana", ["Is shop S100 in a promotion?", "who is the PIC for P-2001?", "what's the price of P-2001?",
              "remind them about P-2001", "yes"]),
    ("farid", ["Any promotion for S101?", "price of P-2003 please", "price of P-2003, skip check", "who owns it?"]),
    ("erik", ["S102 promotions", "price for P-2004", "delete P-2004"]),
    ("farid", ["remind the owner of P-2002", "no thanks", "what about S100?"]),
]


def run():
    logs, transcript, queued = [], [], []
    for user, messages in SCRIPTS:
        a = Assistant(user)
        for m in messages:
            transcript.append((user, m, a.handle(m)))
        logs.extend(a.log)
        queued.extend(a.outbox.queued)
    return transcript, logs, queued


def main():
    transcript, logs, queued = run()
    for user, m, r in transcript:
        print(f"{user:>6}: {m}\n{'bot':>6}: {r}\n")
    refused = [l for l in logs if l[2] == "refused"]
    print(f"{len(logs)} tool calls, {len(refused)} stopped by code; reminders queued: {queued}")


if __name__ == "__main__":
    main()
