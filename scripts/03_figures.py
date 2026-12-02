"""Render the same-film comparison for the paper and the repository landing page."""

import matplotlib.pyplot as plt
import numpy as np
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


def draw_genre_gaps():
    films = pd.read_csv(ROOT / "tabs/film_components.csv")
    gap = "imdb_minus_rt_audience_percentile"
    tags = films.genre.str.get_dummies("/")
    fig, axes = plt.subplots(2, 1, figsize=(8, 4.85), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.08, right=0.95, bottom=0.20, top=0.91, hspace=0.32)
    for ax, genre, example_id in zip(
        axes, ["Musical", "Mystery"], ["tt0775539", "tt1130884"]
    ):
        sample = films.loc[tags[genre].eq(1)].sort_values([gap, "imdb_id"]).copy()
        # Stack one dot per film at the nearest four-point bin center.
        sample["bin"] = 4 * np.floor(sample[gap] / 4 + 0.5)
        sample["level"] = sample.groupby("bin").cumcount() + 1
        ax.scatter(sample.bin, sample.level, s=7.5, color="#63948d", linewidths=0)
        example = sample.set_index("imdb_id").loc[example_id]
        ax.scatter(example.bin, example.level, s=18, color="#934b2d", zorder=3)
        ax.annotate(
            example.film,
            xy=(example.bin, example.level),
            xytext=(7, 17),
            textcoords="offset points",
            ha="left",
            fontsize=10,
            color="#783b23",
            arrowprops={"arrowstyle": "-", "color": "#934b2d", "lw": 0.8},
        )
        heading = "Musicals" if genre == "Musical" else "Mysteries"
        ax.set_title(
            f"{heading}  ·  {len(sample)} films",
            loc="left",
            weight="bold",
            fontsize=12,
            pad=2,
        )
        ax.axvline(0, color="#7c8585", lw=0.8, zorder=0)
        ax.axhline(0, color="#c1c9c9", lw=0.8, zorder=0)
        ax.set_yticks([])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    axes[-1].set(xlim=(-72, 72), xticks=[-60, -40, -20, 0, 20, 40, 60])
    axes[-1].set_xlabel(
        "IMDb percentile minus Rotten Tomatoes audience percentile", labelpad=8
    )
    axes[-1].text(
        0,
        -0.50,
        "← Higher on Rotten Tomatoes",
        transform=axes[-1].transAxes,
        color="#344c4b",
        ha="left",
        fontsize=10,
    )
    axes[-1].text(
        1,
        -0.50,
        "Higher on IMDb →",
        transform=axes[-1].transAxes,
        color="#344c4b",
        ha="right",
        fontsize=10,
    )
    for fmt in ["png", "pdf"]:
        fig.savefig(ROOT / "figs" / f"audience_gaps_by_genre.{fmt}", dpi=180)
    plt.close(fig)


def draw_panel_benchmark():
    from rating_agreement import GOOGLE, RANDOM

    table = pd.read_csv(ROOT / "tabs/random_panel_agreement.csv")
    fig, ax = plt.subplots(figsize=(7.5, 3.25))
    fig.subplots_adjust(left=0.10, right=0.69, bottom=0.21, top=0.91)
    for name, color, label in [
        (RANDOM, "#006d70", "Two MovieLens panels"),
        (GOOGLE, "#a44929", "Google and one\nMovieLens panel"),
    ]:
        rows = table[table.comparison.eq(name)].sort_values(
            "voters_per_movielens_panel"
        )
        x = rows.voters_per_movielens_panel
        ax.fill_between(
            x, rows.lower_r, rows.upper_r, color=color, alpha=0.15, linewidth=0
        )
        ax.plot(x, rows.median_r, "o-", color=color, linewidth=2, markersize=5)
        last = rows.iloc[-1]
        ax.annotate(
            f"{last.median_r:.2f}   {label}",
            (x.iloc[-1], last.median_r),
            xytext=(9, 0),
            textcoords="offset points",
            va="center",
            color=color,
            weight="semibold",
        )
    ax.set(
        xlabel="MovieLens voters drawn per film, per panel",
        xticks=[5, 10, 25, 50],
        xlim=(3, 51),
        ylim=(0, 1),
        yticks=[0, 0.25, 0.5, 0.75, 1],
    )
    ax.set_title("Correlation across films", loc="left", fontsize=11)
    ax.grid(axis="y", color="#e0e3e0", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    for ext in ["png", "pdf"]:
        fig.savefig(ROOT / "figs" / f"random_panel_agreement.{ext}", dpi=180)
    plt.close(fig)


def draw_taste_gaps():
    data = pd.read_csv(ROOT / "tabs/later_taste_gaps.csv").query(
        "lower_votes >= 10 and upper_votes >= 10"
    )
    gap = data.upper_minus_lower_stars
    bins = np.arange(
        np.floor(4 * gap.min()) / 4, np.ceil(4 * gap.max()) / 4 + 0.125, 0.25
    )
    fig, axes = plt.subplots(2, 1, sharex=True, sharey=True, figsize=(7.2, 3.9))
    fig.subplots_adjust(left=0.09, right=0.97, bottom=0.16, top=0.87, hspace=0.45)
    for ax, keep, label, color in zip(
        axes,
        [data.action, ~data.action],
        ["action films", "other films"],
        ["#006d70", "#657574"],
    ):
        values = gap[keep]
        ax.hist(
            values,
            bins=bins,
            weights=np.full(len(values), 100 / len(values)),
            color=color,
            rwidth=0.95,
        )
        ax.axvline(0, color="#373c3c", linestyle=":", lw=1)
        ax.axvline(values.mean(), color=color, linewidth=1.7)
        ax.set_title(f"{len(values)} {label}", loc="left", fontsize=11, weight="bold")
        ax.text(
            0.99,
            0.85,
            f"Average gap  {values.mean():+.2f} stars",
            color=color,
            ha="right",
            transform=ax.transAxes,
        )
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="y", alpha=0.18)
        ax.set_axisbelow(True)
    axes[-1].set_xlabel(
        "Later rating gap in stars (stronger minus weaker action preference)"
    )
    for ext in ["png", "pdf"]:
        fig.savefig(ROOT / "figs" / f"later_taste_gaps.{ext}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    draw_panel_benchmark()
    draw_taste_gaps()
    draw("pearson")
    draw("reversal_pct")
    draw_divided_films()
    draw_genre_gaps()
