"""One chart per bank, and the static page that holds them (not published).

Each chart shows one bank's retail portfolios side by side, with the same axes inside
that bank. Each PD band is a point: the published PD across, the observed default rate
up, both on a log scale, with the Jeffreys interval as a vertical line. A band on the
dashed diagonal had as many defaults as its PD implied. Colour and marker shape both
carry the traffic light, so colour is never the only cue. The bank's long-run default
rate (column i) is a small hollow mark, for reading only.

The plan forbids rankings: no chart puts two banks on one set of axes, and the page
lists banks in alphabetical order. The five-year chart adds the banks together.
"""

from __future__ import annotations

import html
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # draw to files only

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
LIGHTS = {  # colour, marker, label
    "green": ("#2e8b57", "o", "Green: within what chance allows"),
    "amber": ("#d08c00", "s", "Amber: above the PD at the 5% level"),
    "red": ("#c0392b", "^", "Red: above the PD at the 1% level"),
}
FLOOR = 1e-5  # log axes cannot show zero; a zero rate is drawn here and labelled


def _clip(x: float) -> float:
    return max(x, FLOOR)


def plot_bank(bank: str, year: Any, bands: list[dict[str, Any]], unit: str, path: Path) -> Path:
    """One bank: a panel per retail portfolio, shared log axes."""
    rows = [b for b in bands if b["bank"] == bank and b["year"] == year and b["colour"] in LIGHTS]
    if not rows:
        raise ValueError(f"no tested bands for {bank} in {year}")
    portfolios = list(dict.fromkeys(str(b["portfolio"]) for b in rows))
    cols = min(3, len(portfolios))
    nrows = math.ceil(len(portfolios) / cols)
    fig, axes = plt.subplots(
        nrows,
        cols,
        figsize=(3.6 * cols, 3.4 * nrows + 0.9),
        dpi=150,
        squeeze=False,
        sharex=True,
        sharey=True,
    )
    fig.patch.set_facecolor(SURFACE)
    values = [_clip(float(v)) for b in rows for v in (b["pd_arith"], b["interval_high"])]
    lo, hi = min(values) / 2, min(1.0, max(values) * 2)
    for ax, name in zip(axes.flat, portfolios, strict=False):
        ax.set_facecolor(SURFACE)
        ax.plot([lo, hi], [lo, hi], color=MUTED, linestyle="--", linewidth=1)
        for b in (r for r in rows if r["portfolio"] == name):
            colour, marker, _ = LIGHTS[str(b["colour"])]
            x = float(b["pd_arith"])
            # A zero rate cannot sit on a log axis: draw it on the bottom edge, hollow.
            zero = float(b["rate"]) == 0.0
            y = lo * 1.25 if zero else float(b["rate"])
            ax.vlines(
                x,
                _clip(float(b["interval_low"])),
                _clip(float(b["interval_high"])),
                color=colour,
                linewidth=1.4,
            )
            ax.plot(
                x,
                y,
                marker=marker,
                color=colour,
                markerfacecolor="none" if zero else colour,
                markersize=6,
                linestyle="none",
            )
            if b.get("hist_default_rate") is not None:
                ax.plot(
                    x * 1.12,
                    _clip(float(b["hist_default_rate"])),
                    marker="o",
                    markerfacecolor="none",
                    markeredgecolor=INK_SECONDARY,
                    markersize=4,
                    linestyle="none",
                )
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_title(name, fontsize=9, color=INK, loc="left")
        ax.grid(color=GRID, linewidth=0.6)
        ax.tick_params(labelsize=7, colors=INK_SECONDARY)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    for ax in list(axes.flat)[len(portfolios) :]:
        ax.set_visible(False)
    fig.supxlabel(
        "Published PD (arithmetic average by obligor)", y=0.085, fontsize=8, color=INK_SECONDARY
    )
    fig.supylabel(f"Observed one-year default rate ({unit})", fontsize=8, color=INK_SECONDARY)
    fig.suptitle(
        f"{bank}: retail PD bands, fiscal {year}", x=0.01, ha="left", fontsize=11, color=INK
    )
    handles = [
        Line2D([], [], marker=m, color=c, linestyle="none", label=label)
        for c, m, label in LIGHTS.values()
    ]
    handles += [
        Line2D(
            [],
            [],
            marker="o",
            markerfacecolor="none",
            markeredgecolor=INK_SECONDARY,
            linestyle="none",
            label="Bank's long-run default rate",
        ),
        Line2D([], [], color=MUTED, linestyle="--", label="Defaults equal to the PD"),
        Line2D(
            [],
            [],
            marker="o",
            markerfacecolor="none",
            markeredgecolor=LIGHTS["green"][0],
            linestyle="none",
            label="Hollow on the bottom edge: no defaults",
        ),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.0),
        ncol=3,
        frameon=False,
        fontsize=7,
    )
    fig.tight_layout(rect=(0, 0.11, 1, 0.97))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=SURFACE, metadata={"Software": None})
    plt.close(fig)
    return path


YEAR_LINES = {  # colour and marker of each line in the five-year chart
    "retail": ("#2a78d6", "o", "Retail loans"),
    "business": ("#eb6834", "s", "Loans to companies, banks\nand governments"),
}


def plot_years(
    years: Sequence[int],
    ratios: Mapping[str, Sequence[float]],
    path: Path,
    who: str = "five banks together",
) -> Path:
    """Defaults as a share of predicted defaults, one line for retail and one for business."""
    fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.axhline(100, color=MUTED, linestyle="--", linewidth=1)
    ax.text(years[0], 102, "As many defaults as predicted", fontsize=8, color=INK_SECONDARY)
    for name, values in ratios.items():
        colour, marker, label = YEAR_LINES[name]
        share = [100 * v for v in values]
        ax.plot(
            years,
            share,
            color=colour,
            marker=marker,
            markersize=7,
            markeredgecolor=SURFACE,
            linewidth=2,
        )
        for i in (0, -1):
            ax.annotate(
                f"{share[i]:.0f}%",
                (years[i], share[i]),
                xytext=(0, 9),
                textcoords="offset points",
                ha="center",
                fontsize=9,
                color=INK,
            )
        ax.annotate(
            label,
            (years[-1], share[-1]),
            xytext=(16, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
            color=INK,
            annotation_clip=False,
        )
    highest = 100 * max(v for values in ratios.values() for v in values)
    ax.set_ylim(0, max(112, highest + 12))
    ax.set_xlim(years[0] - 0.2, years[-1] + 0.2)
    ax.set_xticks(list(years))
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8, colors=INK_SECONDARY, length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.set_xlabel("Fiscal year", fontsize=8, color=INK_SECONDARY)
    ax.set_title(
        f"Defaults as a share of the defaults the PDs predicted, {who}",
        fontsize=10,
        color=INK,
        loc="left",
        pad=12,
    )
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor=SURFACE, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)
    return path


def chart_name(bank: str) -> str:
    return "cr9_" + "".join(ch.lower() if ch.isalnum() else "_" for ch in bank).strip("_") + ".png"


def page_html(summary: dict[str, Any], banks: list[dict[str, Any]]) -> str:
    """The page: what was tested, the counts against chance, then one chart per bank.

    `banks` holds, per bank: name, unit, colour counts, and the chart file name.
    """
    esc = html.escape
    sections = "\n".join(
        f"""<section>
<h2>{esc(b["bank"])}</h2>
<p class="note">Unit: {esc(b["unit"])}. {b["bands"]} bands tested: {b["green"]} green,
{b["amber"]} amber, {b["red"]} red. About {b["expected"]:.1f} amber or red bands would be
expected by chance alone if every PD were right and defaults were independent.</p>
<img src="img/{esc(b["chart"])}" alt="{esc(b["bank"])}: published PD against the observed
default rate for each retail PD band, with Jeffreys intervals.">
</section>"""
        for b in sorted(banks, key=lambda r: str(r["bank"]))
    )
    basel = summary.get("expected_amber_or_red_basel_rho")
    shared = (
        f" With one shared shock of the size Basel's retail rules assume, about {basel:.1f}"
        " would show up even if every PD were right."
        if basel is not None
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pillar 3 PD backtest</title>
<style>
:root {{ --bg: #fcfcfb; --ink: #0b0b0b; --ink2: #52514e; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg: #151514; --ink: #f2f1ec; --ink2: #b9b8b1; }}
  img {{ background: #fcfcfb; border-radius: 6px; }}
}}
body {{ margin: 0; background: var(--bg); color: var(--ink);
  font: 16px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }}
main {{ max-width: 820px; margin: 0 auto; padding: 32px 16px 64px; }}
h1 {{ font-size: 1.6rem; line-height: 1.25; margin: 0 0 8px; }}
.note {{ color: var(--ink2); font-size: 0.92rem; }}
img {{ width: 100%; height: auto; display: block; margin: 12px 0 28px; }}
</style>
</head>
<body>
<main>
<h1>Do published PDs match the defaults banks later report?</h1>
<p>Each big Canadian bank publishes, once a year, its predicted default rate (PD) for
each group of retail borrowers next to the share that actually defaulted. This page
puts the two side by side for fiscal {esc(str(summary["year"]))}, using table CR9 of
each bank's own Pillar 3 report. Banks: {esc(", ".join(summary["banks"]))}.</p>
<p>Across all {summary["bands_tested"]} retail bands tested: {summary["green"]} green,
{summary["amber"]} amber and {summary["red"]} red. If every PD were right and defaults
were independent, about {summary["expected_amber_or_red_if_pd_right"]:.1f} amber or red
bands would show up by chance alone. Defaults are not independent: a bad year raises
them in many accounts at once, so amber and red come up more often than this even when
a PD is right.{shared}</p>
<p class="note">Banks count obligors in different ways, and one uses its own PD bands,
so the charts are not comparable across banks and the page does not rank them. A red
band means more defaults than the published PD allows for in that year. It does not
show that a model is wrong: banks may set PDs to a long-run average over a full
cycle.</p>
{sections}
<p class="note">Source: each bank's fiscal Q4 Pillar 3 or Supplementary Regulatory
Capital Disclosure, table CR9. Test: one-sided Jeffreys test. Built from the repo's
reports. Not published.</p>
</main>
</body>
</html>
"""
