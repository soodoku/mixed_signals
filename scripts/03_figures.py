"""Render the same-film comparison for the paper and the repository landing page."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter
from settings import ROOT


def draw(metric):
    plt.switch_backend("Agg")
    table = pd.read_csv(ROOT / "tabs/common_films.csv")
    table["same_group"] = [
        ("critics" in a) == ("critics" in b)
        for a, b in zip(table.source_a, table.source_b)
    ]
    is_reversal = metric == "reversal_pct"
    table = table.sort_values(["same_group", metric], ascending=[False, is_reversal])
    plt.rcParams.update(
        {"font.family": "DejaVu Sans", "font.size": 10, "pdf.fonttype": 42}
    )
    fig = plt.figure(figsize=(8.15, 4.65), facecolor="white")
    ax = fig.add_axes([0.55, 0.14, 0.37, 0.65])
    title = (
        "How often do rating sources reverse the order of two films?"
        if is_reversal
        else "How closely do different sources rate the same films?"
    )
    fig.text(0.025, 0.945, title, fontsize=15, weight="bold")
    subtitle = f"The same {int(table.films.iloc[0]):,} films in each comparison."
    if is_reversal:
        subtitle += " Film pairs tied on either score are excluded."
    fig.text(0.025, 0.875, subtitle, fontsize=10)
    ypos = [5.6, 4.6, 2.9, 1.9, 0.9, -0.1]
    ax.set_ylim(-0.65, 6.4)
    if is_reversal:
        ax.set_xlim(0, 30)
        ax.set_xticks([0, 10, 20, 30])
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    else:
        ax.set_xlim(0, 1.05)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", ".25", ".50", ".75", "1"])
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=5)
    ax.grid(axis="x", color="#dedede", linewidth=0.7)
    ax.set_axisbelow(True)
    for y, row in zip(ypos, table.itertuples()):
        ax.text(
            -1.42,
            y,
            f"{row.source_a}  /  {row.source_b}",
            transform=ax.get_yaxis_transform(),
            va="center",
            fontsize=10,
            clip_on=False,
        )
        value = getattr(row, metric)
        ax.scatter(value, y, color="#275e67", s=34, zorder=3)
        label = f"{value:.1f}%" if is_reversal else f"{value:.2f}"
        ax.annotate(
            label,
            (value, y),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=10,
        )
    for y, heading in [
        (6.35, "Audience with audience or critics with critics"),
        (3.65, "Audience with critics"),
    ]:
        ax.text(
            -1.42,
            y,
            heading,
            transform=ax.get_yaxis_transform(),
            fontsize=9,
            weight="bold",
            color="#3f5050",
            clip_on=False,
        )
    ax.set_xlabel(
        "Film pairs ranked in opposite order" if is_reversal else "Pearson correlation",
        labelpad=8,
    )
    name = "ranking_disagreement" if is_reversal else "score_correlations"
    for fmt in ["png", "pdf"]:
        fig.savefig(ROOT / "figs" / f"{name}.{fmt}", dpi=180)
    plt.close(fig)


def draw_divided_films():
    films = pd.read_csv(ROOT / "tabs/film_disagreements.csv")
    fig, axes = plt.subplots(2, 1, figsize=(8.0, 4.7), sharex=True)
    fig.subplots_adjust(left=0.28, right=0.90, top=0.90, bottom=0.14, hspace=0.78)
    comparisons = [
        (
            "Where audiences and critics part ways",
            "audience_minus_critic_percentile",
            ["imdb_percentile", "rt_audience_percentile"],
            ["rt_critics_percentile", "metacritic_percentile"],
            "Audiences",
            "Critics",
        ),
        (
            "Where two audiences part ways",
            "imdb_minus_rt_audience_percentile",
            ["imdb_percentile"],
            ["rt_audience_percentile"],
            "IMDb",
            "RT audience",
        ),
    ]
    for ax, (heading, gap, left, right, first, second) in zip(axes, comparisons):
        cases = films.loc[[films[gap].idxmax(), films[gap].idxmin()]]
        ax.set_title(heading, loc="left", weight="bold", pad=8, fontsize=12)
        ax.set(xlim=(0, 100), ylim=(-0.35, 1.55), xticks=[0, 25, 50, 75, 100])
        ax.set_yticks(
            [1, 0], [f"{r.film} ({r.release_year})" for r in cases.itertuples()]
        )
        ax.tick_params(length=0, labelcolor="#37434a", pad=7)
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", color="#e2e5e7", linewidth=0.7)
        ax.set_axisbelow(True)
        for y, (_, row) in zip([1, 0], cases.iterrows()):
            a, b = row[left].mean(), row[right].mean()
            ax.plot([a, b], [y, y], color="#adb6bb", lw=2)
            for x, name, marker, color in [
                (a, first, "o", "#12635e"),
                (b, second, "D", "#924c29"),
            ]:
                ax.scatter(x, y, s=38, marker=marker, color=color, zorder=3)
                ax.annotate(
                    f"{name} {x:.0f}",
                    (x, y),
                    xytext=(0, 6),
                    textcoords="offset points",
                    ha="center",
                    color=color,
                    fontsize=9,
                )
    axes[-1].set_xlabel("Percentile among films with all four scores", labelpad=8)
    for fmt in ["png", "pdf"]:
        fig.savefig(ROOT / "figs" / f"divided_films.{fmt}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    draw("pearson")
    draw("reversal_pct")
    draw_divided_films()
