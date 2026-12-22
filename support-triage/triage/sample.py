"""A made-up day of customer chat traffic."""
import random

OPENERS = ["hi", "hello", "hi there"]
PROBLEMS = [
    ["order 5521", "it's not arrived yet", "where is my parcel"],
    ["I was charged twice for one order", "please refund today"],
    ["payment went through but order shows unpaid"],
    ["got the wrong size", "can exchange?"],
    ["can't sign in", "otp never comes", "account locked now"],
    ["forgot my password", "reset link not working"],
    ["delivery is late again", "tracking shows nothing"],
    ["item came broken", "photo attached"],
    ["thanks", "ok"],
]


def day(seed=3, conversations=160):
    rnd = random.Random(seed)
    events = []
    for c in range(conversations):
        hour = rnd.choices(range(8, 23), weights=[2, 4, 6, 7, 6, 5, 5, 6, 7, 6, 5, 6, 7, 5, 3])[0]
        t = hour * 3600 + rnd.randint(0, 3500)
        msgs = [rnd.choice(OPENERS)] if rnd.random() < 0.7 else []
        msgs += rnd.choice(PROBLEMS)
        if rnd.random() < 0.25:
            msgs += ["hello??", "anyone?"]
        if rnd.random() < 0.12:
            msgs += ["urgent pls"]
        for m in msgs:
            events.append((t, f"C{c:03d}", m))
            t += rnd.randint(3, 25)
    return sorted(events)
