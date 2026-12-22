"""Every rule in one place. All numbers here are illustrative, not production values."""
from decimal import Decimal as D

# Columns the upload file must contain, found by header title, never by position.
UPLOAD_COLUMNS = ["shop_id", "item_id", "promo_price", "promo_stock"]
KEY = ("shop_id", "item_id")
STATUS_COLUMN = "status"
READY_STATUS = "Ready"

# Price-risk rules. A row hits a rule when the price drop is large in both
# relative terms and in money at risk (drop x stock). Thresholds are made up.
RISK_RULES = [
    # name,        reference,        min drop %, min exposure, severity
    ("REF_WATCH",  "ref_price",      D("20"),    D("500"),     "watch"),
    ("REF_REVIEW", "ref_price",      D("35"),    D("2000"),    "review"),
    ("REF_HOLD",   "ref_price",      D("60"),    D("5000"),    "hold"),
    ("AVG_REVIEW", "avg_30d_price",  D("30"),    D("1500"),    "review"),
]
SEVERITY_ORDER = ["none", "watch", "review", "hold"]

# What each outcome does to a batch.
HOLD_ON_SEVERITY = {"hold"}          # nothing downloads until a lead releases it
NOTIFY_ON_SEVERITY = {"review", "hold"}
