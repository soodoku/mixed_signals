"""Compare audience forecasts and inspect archived Google approval labels."""

import re

import pandas as pd
from score_patterns import FIELDS, assess
from settings import OUT, RAW, ROOT

TABS = ROOT / "tabs"


def evaluate(sample, name):
    results = []
    fields = ["imdb_user_score_10", "google_approval_pct"]
    methods = {
        "IMDb": ([0], False),
        "Google": ([1], False),
        "IMDb and Google": ([0, 1], True),
    }
    if name == "Letterboxd and Google":
        fields.append("letterboxd_snapshot_stars_5")
        methods.update(
            {
                "Letterboxd": ([2], False),
                "IMDb and Letterboxd": ([0, 2], True),
                "Equal IMDb and Letterboxd": ([0, 2], False),
            }
        )
    detail = sample[["imdb_id", "film", "release_year", "ratings", *fields]].copy()
    for target, y in [
        ("Mean stars", sample.star_sum / sample.ratings),
        ("At least 3 stars", 100 * sample.at_least_3 / sample.ratings),
        ("At least 3.5 stars", 100 * sample.positive / sample.ratings),
        ("At least 4 stars", 100 * sample.at_least_4 / sample.ratings),
    ]:
        saved = {}
        estimates = assess(
            sample, target, y, methods, film_predictions=saved, fields=fields
        )
        results.extend(dict(row, sample=name) for row in estimates)
        if target == "Mean stars":
            detail["observed_mean_stars"] = y
            for model, pred in saved.items():
                detail[model.lower().replace(" ", "_") + "_prediction"] = pred
    detail["sample"] = name
    return detail, results


def forecasts():
    films = pd.read_csv(OUT / "films.csv")
    ml = pd.read_csv(RAW / "movielens_2021_2023.csv")
    base = films.merge(ml, on="imdb_id", validate="one_to_one").dropna(
        subset=FIELDS + ["google_approval_pct"]
    )
    base = base[base.ratings >= 100].sort_values("imdb_id")
    full, results = evaluate(base, "Google")
    verified = google_audit(full)
    details = [full]
    for name, sample in [
        ("Google with verified panel", base[base.imdb_id.isin(verified)]),
        ("Letterboxd and Google", base.dropna(subset=["letterboxd_snapshot_stars_5"])),
    ]:
        detail, scores = evaluate(sample, name)
        results.extend(scores)
        details.append(detail)
    pd.DataFrame(results).to_csv(
        TABS / "audience_predictions.csv", index=False, float_format="%.6f"
    )
    pd.concat(details).to_csv(
        TABS / "audience_film_predictions.csv", index=False, float_format="%.6f"
    )


def google_audit(detail):
    evidence = pd.read_csv(RAW / "google_approval_evidence.csv", keep_default_na=False)
    panels = pd.read_csv(OUT / "panel_rows.csv")
    evidence = evidence.merge(
        panels[
            ["archive_row", "query", "imdb_id", "panel_title", "google_approval_pct"]
        ],
        on=["archive_row", "query"],
        validate="one_to_one",
    )
    errors = (
        detail[
            [
                "imdb_id",
                "film",
                "release_year",
                "google_approval_pct",
                "observed_mean_stars",
                "google_prediction",
            ]
        ]
        .rename(columns={"google_approval_pct": "film_google_approval_pct"})
        .copy()
    )
    errors["absolute_error_stars"] = (
        errors.google_prediction - errors.observed_mean_stars
    ).abs()
    errors = errors.sort_values(
        ["absolute_error_stars", "imdb_id"], ascending=[False, True]
    )
    errors["audit_group"] = "other"
    errors.loc[errors.index[:20], "audit_group"] = "20 largest misses"
    middle = errors.iloc[len(errors) // 4 : 3 * len(errors) // 4]
    errors.loc[middle.sample(20, random_state=2021).index, "audit_group"] = (
        "20 random middle-half misses"
    )
    checked = errors.merge(evidence, on="imdb_id", how="left", validate="one_to_many")
    labels = checked.html_approval_label.str.extract(
        r"^(\d{1,3})% liked this (?:movie|film) Google users$"
    )
    checked["html_approval_pct"] = pd.to_numeric(labels[0]).astype("Int64")
    year = pd.to_numeric(
        checked.html_subtitle.str.extract(r"^[^‧]*?\b((?:19|20)\d{2})\b")[0]
    )
    checked["year_within_one"] = year.sub(checked.release_year).abs().le(1)

    def normalize(value):
        return re.sub(r"[^\w]", "", str(value).casefold())

    checked["title_agrees"] = checked.html_title.map(normalize).eq(
        checked.panel_title.map(normalize)
    )
    canon = checked.html_imdb_id.str.extract(r"^tt0*([0-9]+)$")[0].str.zfill(7)
    checked["imdb_id_agrees"] = ("tt" + canon).eq(checked.imdb_id)
    checked["score_agrees"] = checked.html_approval_pct.eq(
        checked.film_google_approval_pct
    ).fillna(False)
    checked["verified"] = checked[
        ["score_agrees", "year_within_one", "title_agrees", "imdb_id_agrees"]
    ].all(axis=1)
    checked.to_csv(TABS / "google_panel_audit.csv", index=False, float_format="%.5f")
    return checked.loc[checked.verified, "imdb_id"].unique()


if __name__ == "__main__":
    forecasts()
