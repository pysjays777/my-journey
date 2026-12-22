"""Draw docs/banner.png from the five project charts. Needs matplotlib."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np


def pad(img, aspect=1.9):
    h, w = img.shape[:2]
    if w / h > aspect:
        new_h = int(w / aspect)
        out = np.ones((new_h, w, img.shape[2]), dtype=img.dtype)
        top = (new_h - h) // 2
        out[top:top + h] = img
    else:
        new_w = int(h * aspect)
        out = np.ones((h, new_w, img.shape[2]), dtype=img.dtype)
        left = (new_w - w) // 2
        out[:, left:left + w] = img
    return out

CHARTS = [("transfer-check/docs/price-risk.png", "Transfer Check"),
          ("promo-assistant/docs/tool-calls.png", "Promotion assistant"),
          ("kpi-pipeline/docs/kpi-dashboard.png", "KPI pipeline"),
          ("support-triage/docs/triage-day.png", "Support triage"),
          ("crypto-research/docs/research-terminal.png", "Crypto research")]

fig = plt.figure(figsize=(14, 4.2), facecolor="#0f172a")
fig.text(0.03, 0.80, "Operations Automation Portfolio", color="white", fontsize=26, weight="bold")
fig.text(0.03, 0.70, "Risk controls, AI agents and data pipelines for e-commerce operations",
         color="#cbd5e1", fontsize=13)
fig.text(0.03, 0.62, "Python  ·  Google Apps Script  ·  LLM tool use  ·  Data quality  ·  Dashboards",
         color="#94a3b8", fontsize=10.5)
w, gap, left = 0.178, 0.012, 0.03
for i, (path, label) in enumerate(CHARTS):
    ax = fig.add_axes([left + i * (w + gap), 0.08, w, 0.44])
    ax.imshow(pad(mpimg.imread(path)), aspect="auto")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#334155")
    ax.set_title(label, color="#e2e8f0", fontsize=10, pad=4)
fig.savefig("docs/banner.png", dpi=110, facecolor=fig.get_facecolor())
print("wrote docs/banner.png")
