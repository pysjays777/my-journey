"""Tools the model may ask for. They only read data or queue a reminder; nothing is sent."""
from .data import OWNERS, PRICE_ACCESS, PROMOTIONS


class Outbox:
    def __init__(self):
        self.queued = []

    def add(self, promo_id, to):
        self.queued.append({"promo_id": promo_id, "to": to})


def find_promotions(shop_id):
    return [{k: p[k] for k in ("promo_id", "name", "start", "end")} for p in PROMOTIONS if p["shop_id"] == shop_id]


def get_owner(promo_id):
    p = next((p for p in PROMOTIONS if p["promo_id"] == promo_id), None)
    return OWNERS.get(p["owner"]) if p else None


def check_access(user):
    return "GRANTED" if user in PRICE_ACCESS else "DENIED"


def get_price(promo_id):
    p = next((p for p in PROMOTIONS if p["promo_id"] == promo_id), None)
    return p["price"] if p else None
