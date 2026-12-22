"""Make messy, made-up request records like the ones a shared inbox produces."""
import random
from datetime import datetime, timedelta

OWNERS = ["Amira", "Ben", "Chloe", "Dev"]
ALIASES = {"Amira": ["Amira", "amira ", "AMIRA", "Amira K."], "Ben": ["Ben", "ben"], "Chloe": ["Chloe", "chloe"], "Dev": ["Dev", "dev "]}
TYPES = ["Price change", "Promo setup", "Stock fix", "Report request"]
FORMATS = ["%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d %b %Y %I:%M %p"]


def generate(start, days, seed=11):
    rnd = random.Random(seed)
    rows, n = [], 1000
    for d in range(days):
        day = start + timedelta(days=d)
        if day.weekday() >= 5:
            continue
        for _ in range(rnd.randint(18, 34)):
            n += 1
            opened = day + timedelta(hours=rnd.uniform(9, 17))
            done = opened + timedelta(hours=rnd.expovariate(1 / 5))
            owner = rnd.choice(OWNERS)
            row = {"ticket_id": f"T{n}", "type": rnd.choice(TYPES),
                   "owner": rnd.choice(ALIASES[owner]),
                   "opened": opened.strftime(rnd.choice(FORMATS)),
                   "closed": done.strftime(rnd.choice(FORMATS)) if rnd.random() > 0.08 else ""}
            rows.append(row)
            if rnd.random() < 0.06:                 # same mail picked up twice
                rows.append(dict(row))
            if rnd.random() < 0.01:                 # a typo nobody can parse
                rows.append({**row, "ticket_id": f"T{n}x", "opened": "tomorrow-ish"})
    return rows
