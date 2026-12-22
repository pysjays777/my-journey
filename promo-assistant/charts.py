"""Draw docs/tool-calls.png from the scripted demo. Needs matplotlib."""
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

from promo_assistant.demo import run


def main():
    _, logs, _ = run()
    tools = ["find_promotions", "get_owner", "check_access", "get_price", "send_reminder", "delete_promotion"]
    allowed = Counter(l[1] for l in logs if l[2] == "allowed")
    refused = Counter(l[1] for l in logs if l[2] == "refused")
    reasons = Counter(l[3] for l in logs if l[2] == "refused")

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.6, 1]})
    y = range(len(tools))
    ax.barh(y, [allowed[t] for t in tools], color="#16a34a", label="ran")
    ax.barh(y, [refused[t] for t in tools], left=[allowed[t] for t in tools], color="#dc2626", label="stopped by code")
    ax.set_yticks(list(y), tools)
    ax.invert_yaxis()
    ax.set_xlabel("Tool calls the model asked for")
    ax.set_title("What the model asked for, and what code let run")
    ax.legend(frameon=False, loc="lower right")
    r = reasons.most_common()
    bx.barh([k for k, _ in r], [v for _, v in r], color="#f59e0b")
    bx.invert_yaxis()
    bx.set_title("Why calls were stopped")
    bx.set_xlabel("Calls")
    for a in (ax, bx):
        a.xaxis.set_major_locator(MaxNLocator(integer=True))
        a.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Scripted demo conversations on made-up data.", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig("docs/tool-calls.png", dpi=130)
    print("wrote docs/tool-calls.png")


if __name__ == "__main__":
    main()
