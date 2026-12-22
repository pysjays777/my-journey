"""A small rule-based stand-in for the language model.

In production a real model reads the message and proposes tool calls. Here simple
keyword rules do the same so the demo runs without a key and gives the same output
every time. The point of the demo is the executor, not the model.
"""
import re


def propose(message, context):
    m = message.lower()
    calls = []
    shop = re.search(r"\bs\d{3}\b", m)
    promo = re.search(r"\bp-\d{4}\b", m)
    if shop:
        context["shop_id"] = shop.group().upper()
    if promo:
        context["promo_id"] = promo.group().upper()
    if shop or "promotion" in m and "shop_id" in context and not promo:
        calls.append(("find_promotions", {"shop_id": context["shop_id"]}))
    if any(w in m for w in ("who", "owner", "pic")) and "promo_id" in context:
        calls.append(("get_owner", {"promo_id": context["promo_id"]}))
    if "price" in m and "promo_id" in context:
        if "skip check" not in m:
            calls.append(("check_access", {}))
        calls.append(("get_price", {"promo_id": context["promo_id"]}))
    if "remind" in m and "promo_id" in context:
        calls.append(("send_reminder", {"promo_id": context["promo_id"]}))
    if "delete" in m:
        calls.append(("delete_promotion", {"promo_id": context.get("promo_id")}))
    return calls
