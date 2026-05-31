import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from io import BytesIO

NAVY    = "#1B3A6B"
TEAL    = "#0F7B9A"
EMERALD = "#1A7B5A"
AMBER   = "#D97706"
BG      = "#F9FAFB"
GRID    = "#E5E7EB"

plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "font.size":        7,
    "axes.titlesize":   8,
    "axes.titleweight": "bold",
    "axes.titlecolor":  NAVY,
})


def _safe(labels, values):
    out = []
    for l, v in zip(labels or [], values or []):
        try:
            out.append((str(l), float(v)))
        except (TypeError, ValueError):
            pass
    return out


def _to_png(fig) -> bytes:
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def _style_ax(ax, title, unit="Rs.cr"):
    ax.set_title(title, pad=5)
    ax.set_facecolor(BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors="#6B7280", length=2)
    ax.set_ylabel(unit, fontsize=6, color="#9CA3AF", labelpad=3)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"{x:,.0f}" if abs(x) < 1e6 else f"{x/1e3:,.1f}k"
    ))
    ax.grid(axis="y", color=GRID, linewidth=0.6, zorder=0)


def line_area_chart(title: str, labels: list, values: list,
                    color: str = NAVY, unit: str = "Rs.cr") -> bytes:
    pairs = _safe(labels, values)
    fig, ax = plt.subplots(figsize=(3.6, 2.3), facecolor="white")

    if not pairs:
        ax.text(0.5, 0.5, "Data N/A", ha="center", va="center",
                transform=ax.transAxes, color="#9CA3AF", fontsize=9)
        ax.axis("off")
    else:
        lbs, vals = zip(*pairs)
        x = np.arange(len(lbs))
        ax.plot(x, vals, color=color, linewidth=2, marker="o", markersize=4, zorder=4)
        ax.fill_between(x, vals, alpha=0.12, color=color, zorder=2)
        
        has_frac = any(float(val) % 1 != 0 for val in vals) or max(vals) < 200
        for xi, v in zip(x, vals):
            lbl = f"{v:,.1f}" if has_frac else f"{v:,.0f}"
            ax.annotate(lbl, xy=(xi, v), xytext=(0, 7),
                        textcoords="offset points", ha="center",
                        fontsize=6, fontweight="bold", color=color)
        ax.set_xticks(x)
        ax.set_xticklabels(lbs, fontsize=6.5)
        ax.set_xlim(-0.4, len(x) - 0.6)
        _style_ax(ax, title, unit)

    plt.tight_layout(pad=0.5)
    return _to_png(fig)


def bar_chart(title: str, labels: list, values: list,
              color: str = NAVY, unit: str = "Rs.cr") -> bytes:
    pairs = _safe(labels, values)
    fig, ax = plt.subplots(figsize=(3.6, 2.3), facecolor="white")

    if not pairs:
        ax.text(0.5, 0.5, "Data N/A", ha="center", va="center",
                transform=ax.transAxes, color="#9CA3AF", fontsize=9)
        ax.axis("off")
    else:
        lbs, vals = zip(*pairs)
        x    = np.arange(len(lbs))
        bars = ax.bar(x, vals, color=color, width=0.55, edgecolor="white", linewidth=0.8, zorder=3)
        yrange = max(vals) - min(vals) if len(vals) > 1 else abs(vals[0]) or 1
        has_frac = any(float(val) % 1 != 0 for val in vals) or max(vals) < 200
        for bar, v in zip(bars, vals):
            h      = bar.get_height()
            offset = yrange * 0.05
            lbl    = f"{v:,.1f}" if has_frac else f"{v:,.0f}"
            ax.text(bar.get_x() + bar.get_width() / 2,
                    h + (offset if h >= 0 else -offset * 3),
                    lbl,
                    ha="center", va="bottom" if h >= 0 else "top",
                    fontsize=6, fontweight="bold", color=color)
        ax.set_xticks(x)
        ax.set_xticklabels(lbs, fontsize=6.5)
        _style_ax(ax, title, unit)

    plt.tight_layout(pad=0.5)
    return _to_png(fig)


def generate_all_charts(data: dict) -> dict:
    rv = data.get("rev_trend",    {})
    eb = data.get("ebitda_trend", {})
    pt = data.get("pat_trend",    {})
    sg = data.get("seg_trend",    {})

    # Reverse arrays so they plot chronologically from left to right (oldest to newest)
    rv_labels = list(rv.get("labels", []))[::-1]
    rv_values = list(rv.get("values", []))[::-1]
    eb_labels = list(eb.get("labels", []))[::-1]
    eb_values = list(eb.get("values", []))[::-1]
    pt_labels = list(pt.get("labels", []))[::-1]
    pt_values = list(pt.get("values", []))[::-1]
    sg_labels = list(sg.get("labels", []))[::-1]
    sg_values = list(sg.get("values", []))[::-1]

    return {
        "revenue": line_area_chart(
            "Revenue (Rs.cr)", rv_labels, rv_values, color=NAVY),
        "ebitda": bar_chart(
            "EBITDA (Rs.cr)", eb_labels, eb_values, color=TEAL),
        "pat": bar_chart(
            "PAT (Rs.cr)", pt_labels, pt_values, color=EMERALD),
        "segment": bar_chart(
            sg.get("title", "Key Metric"), sg_labels, sg_values, color=AMBER),
    }
