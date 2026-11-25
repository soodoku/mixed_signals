"""Measure how much of the rating disagreement comes from the most divided films."""

from math import ceil

import numpy as np
import pandas as pd
from score_patterns import FIELDS, NAMES, TABS, components

CUTS = (1, 5, 10)
CRITICS = "Audiences versus critics"
AUDIENCES = "IMDb versus Rotten Tomatoes audience"


def ordered_magnitudes(gap):
    # Break exact ties by IMDb identifier, so trimmed samples are reproducible.
    return gap.abs().sort_index().sort_values(ascending=False, kind="stable")


def contribution_shares(gap, label, squared):
    magnitude = ordered_magnitudes(gap)
    mass = magnitude**2 if squared else magnitude
    if mass.sum() == 0:
        raise ValueError("A share of total disagreement requires a nonzero gap")
    cumulative = mass.cumsum() / mass.sum()
    half = int(cumulative.searchsorted(0.5)) + 1
    rows = []
    for pct in CUTS:
        k = ceil(len(gap) * pct / 100)
        rows.append(
            {
                "comparison": label,
                "weighting": "Squared" if squared else "Absolute",
                "top_pct": pct,
                "top_films": k,
                "total_films": len(gap),
                "share_pct": 100 * cumulative.iloc[k - 1],
                "films_for_half": half,
            }
        )
    return rows


def analyze_concentration():
    films = pd.read_csv(TABS / "film_components.csv").set_index("imdb_id").sort_index()
    values = films[FIELDS]
    ranks = values.rank()
    gaps = {
        CRITICS: ranks.iloc[:, :2].mean(axis=1) - ranks.iloc[:, 2:].mean(axis=1),
        AUDIENCES: ranks.iloc[:, 0] - ranks.iloc[:, 1],
    }
    _, full_axes = components(values)
    standardized = (values - values.mean()) / values.std()
    concentration = []
    trimmed = []
    genres = films.genre.str.get_dummies("/")
    for comparison, gap in gaps.items():
        for squared in (False, True):
            concentration.extend(contribution_shares(gap, comparison, squared))
        if comparison == CRITICS:
            axis, tags = 1, ["Horror", "Sport"]
        else:
            axis, tags = 2, ["Musical", "Mystery"]
        pc = standardized.dot(full_axes[axis])
        concentration.extend(contribution_shares(pc, f"Component {axis+1}", True))
        order = ordered_magnitudes(gap).index
        for pct in (0, *CUTS):
            keep = order[ceil(len(gap) * pct / 100) :]
            variance, axes = components(values.loc[keep])
            remaining = gap.loc[keep] * 100 / len(films)
            for tag in tags:
                subset = remaining[genres.loc[keep, tag].astype(bool)]
                trimmed.append(
                    {
                        "comparison": comparison,
                        "removed_pct": pct,
                        "films_left": len(keep),
                        "genre": tag,
                        "genre_films_left": len(subset),
                        "mean_signed_gap_points": subset.mean(),
                        "mean_absolute_gap_all_films_left": remaining.abs().mean(),
                        "refitted_component": axis + 1,
                        "refitted_variance_pct": 100 * variance[axis],
                        **dict(zip(NAMES, axes[axis])),
                    }
                )

    separate_pairs = []
    pair_gaps = {
        "IMDb users versus Metacritic critics": ranks.iloc[:, 0] - ranks.iloc[:, 3],
        "Rotten Tomatoes audience versus critics": ranks.iloc[:, 1] - ranks.iloc[:, 2],
    }
    for selecting, scoring in (tuple(pair_gaps), tuple(reversed(pair_gaps))):
        first, second = pair_gaps[selecting], pair_gaps[scoring]
        order = ordered_magnitudes(first).index
        other_order = ordered_magnitudes(second).index
        for pct in CUTS:
            k = ceil(len(films) * pct / 100)
            selected = order[:k]
            same = np.sign(first.loc[selected]) == np.sign(second.loc[selected])
            separate_pairs.append(
                {
                    "selected_by": selecting,
                    "evaluated_by": scoring,
                    "top_pct": pct,
                    "selected_films": k,
                    "also_in_other_top_group": len(
                        selected.intersection(other_order[:k])
                    ),
                    "same_direction_films": int(same.sum()),
                    "share_of_other_absolute_gap_pct": 100
                    * second[selected].abs().sum()
                    / second.abs().sum(),
                }
            )

    for filename, records in [
        ("gap_concentration", concentration),
        ("trimmed_disagreement", trimmed),
        ("disagreement_across_sources", separate_pairs),
    ]:
        pd.DataFrame(records).round(6).to_csv(TABS / f"{filename}.csv", index=False)
