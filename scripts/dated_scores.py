"""Attach the best supported date and its meaning to each film score."""

import json

import pandas as pd
from settings import LABELS, OUT, RAW, SCORE_NAMES


def write_dated_scores(films):
    ids = ["imdb_id", "film", "release_year"]
    fields = {SCORE_NAMES[key]: label for key, label in LABELS.items()}
    fields["rt_unlabeled_pct"] = "Rotten Tomatoes (rater unknown)"
    fields["reelviews_score_5"] = "ReelViews (Google panel)"
    scores = films.melt(
        id_vars=ids, value_vars=fields, var_name="measure", value_name="score"
    ).dropna(subset="score")
    scores["source"] = scores.measure.map(fields)
    scores["series"] = "historical comparison"
    scores.loc[scores.measure.eq("rt_unlabeled_pct"), "series"] = (
        "unlabeled panel score"
    )
    scores["reference_date"] = "2021-03-03"
    scores["date_basis"] = "archive publication (upper bound)"
    scores["rating_count"] = pd.array([pd.NA] * len(scores), dtype="Int64")
    for measure, count in [
        ("rt_critics_pct", "rt_critic_reviews"),
        ("rt_audience_pct", "rt_audience_ratings"),
    ]:
        sel = scores.measure.eq(measure)
        scores.loc[sel, ["reference_date", "date_basis"]] = [
            "2020-10-31",
            "source snapshot as of",
        ]
        scores.loc[sel, "rating_count"] = (
            scores.loc[sel, "imdb_id"]
            .map(films.set_index("imdb_id")[count])
            .astype("Int64")
        )
    stars = scores.measure.eq("reelviews_stars_4")
    scores.loc[stars, ["reference_date", "date_basis", "rating_count"]] = [
        "2020-10-31",
        "source snapshot as of",
        1,
    ]
    scores.loc[scores.measure.eq("reelviews_score_5"), "series"] = (
        "archived panel score"
    )
    native_counts = films.set_index("imdb_id").letterboxd_rating_count
    native = scores.measure.eq("letterboxd_score_5") & scores.imdb_id.isin(
        native_counts.dropna().index
    )
    scores.loc[native, ["reference_date", "date_basis"]] = [
        "2020-12-22",
        "file commit (upper bound)",
    ]
    scores.loc[native, "rating_count"] = scores.loc[native, "imdb_id"].map(
        native_counts
    )
    panel = films.dropna(
        subset=["letterboxd_snapshot_stars_5", "letterboxd_panel_stars_5"]
    )
    panel = (
        panel[[*ids, "letterboxd_panel_stars_5"]]
        .rename(columns={"letterboxd_panel_stars_5": "score"})
        .assign(
            measure="letterboxd_panel_stars_5",
            source="Letterboxd (Google panel)",
            series="archived panel score",
            reference_date="2021-03-03",
            date_basis="archive publication (upper bound)",
        )
    )
    votes = pd.read_csv(RAW / "movielens_2021_2023.csv").merge(
        films[ids], on="imdb_id", validate="one_to_one"
    )
    votes["movielens_mean_stars"] = votes.star_sum / votes.ratings
    votes["movielens_approval_pct"] = 100 * votes.positive / votes.ratings
    later = votes.rename(
        columns={"last_vote_on": "reference_date", "ratings": "rating_count"}
    ).melt(
        id_vars=[*ids, "first_vote_on", "reference_date", "rating_count"],
        value_vars=["movielens_mean_stars", "movielens_approval_pct"],
        var_name="measure",
        value_name="score",
    )
    later["source"] = "MovieLens users"
    later["series"] = "later audience"
    later["date_basis"] = "last contributing vote (UTC)"

    checks = []
    for card in json.loads((RAW / "rt_scorecards.json").read_text()):
        row = films.loc[
            films.panel_rt_path.eq(card["url"].split(".com/")[1]), ids
        ].iloc[0]
        for key, measure in [
            ("critics", "rt_critics_pct"),
            ("audience", "rt_audience_pct"),
        ]:
            if "scorePercent" in card[key]:
                checks.append(
                    {
                        **row.to_dict(),
                        "source": fields[measure],
                        "measure": measure,
                        "score": int(card[key]["scorePercent"].rstrip("%")),
                        "series": "direct scorecard check",
                        "reference_date": card["retrieved"],
                        "date_basis": "page retrieval",
                    }
                )
    out = pd.concat([scores, panel, later, pd.DataFrame(checks)], ignore_index=True)
    columns = [
        *ids,
        "series",
        "source",
        "measure",
        "score",
        "rating_count",
        "reference_date",
        "date_basis",
        "first_vote_on",
    ]
    out[columns].sort_values(["imdb_id", "reference_date", "measure"]).to_csv(
        OUT / "dated_scores.csv", index=False
    )
