"""Describe the rating components by archived film characteristics."""

import hashlib

import pandas as pd
from score_patterns import FIELDS, NAMES, TABS
from settings import OUT, RAW, ROOT

AUDIENCE_GAP = "imdb_minus_rt_audience_percentile"
CRITIC_GAP = "audience_minus_critic_percentile"


def metadata():
    panels = pd.read_csv(OUT / "panel_rows.csv")
    archive = pd.read_csv(ROOT / "archive/original/data/movie_all_subset.csv")
    archive["archive_row"] = archive.index + 1
    joined = panels.merge(archive, on="archive_row", validate="one_to_one")
    if len(joined) != len(archive) or not joined.panel_title.equals(joined.title):
        raise ValueError("Archive metadata and panel titles differ")
    fields = ["genre", "maturity_rating", "duration"]
    by_id = joined[joined.decision.eq("eligible")].groupby("imdb_id")[fields]
    result = by_id.first().where(by_id.nunique().eq(1))
    result["maturity_rating"] = result.maturity_rating.where(
        result.maturity_rating.isin(["G", "PG", "PG-13", "R", "NC-17"])
    )
    duration = result.duration.str.replace(r"\s*(?:hours?|小時)", "h", regex=True)
    duration = duration.str.replace(r"\s*(?:mins?|分鐘)", "m", regex=True)
    times = duration.str.extract(r"^(?:(\d+)h)?\s*(?:(\d+)m)?$").astype(float)
    minutes = times.fillna(0).dot([60, 1]).where(times.notna().any(axis=1))
    result["runtime_minutes"] = minutes.astype("Int64")
    return result.drop(columns="duration")


def component_scores(films):
    weights = pd.read_csv(TABS / "components.csv").query(
        "scale == 'Standardized scores'"
    )
    standardized = (films[FIELDS] - films[FIELDS].mean()) / films[FIELDS].std()
    scores = standardized.to_numpy() @ weights[NAMES].to_numpy().T
    frame = pd.DataFrame(
        scores, columns=["pc1", "pc2", "pc3", "pc4"], index=films.index
    )
    return frame / frame.std()


def rank_gaps(values):
    ranks = values[FIELDS].rank(pct=True) * 100
    return pd.DataFrame(
        {
            CRITIC_GAP: ranks.iloc[:, :2].mean(axis=1) - ranks.iloc[:, 2:].mean(axis=1),
            AUDIENCE_GAP: ranks.iloc[:, 0] - ranks.iloc[:, 1],
        }
    )


def groups(films):
    for label in ["genre", "maturity_rating", "release_decade", "runtime_band"]:
        if label == "genre":
            flags = films.genre.str.get_dummies("/")
        else:
            flags = pd.get_dummies(films[label])
        for name in flags:
            selected = flags[name].astype(bool)
            if selected.sum() >= 30:
                yield label, str(name), selected


def analyze_metadata():
    films = pd.read_csv(OUT / "films.csv").dropna(subset=FIELDS).set_index("imdb_id")
    films = films.join(metadata(), validate="one_to_one")
    films = films.join(component_scores(films))
    films["release_decade"] = films.release_year // 10 * 10
    films["runtime_band"] = pd.cut(
        films.runtime_minutes,
        [0, 89, 109, 129, float("inf")],
        labels=["Under 90 min", "90–109 min", "110–129 min", "130 min or more"],
    )
    halves = films.index.map(lambda i: hashlib.sha256(i.encode()).digest()[3] % 2)
    subsets = {
        "All films": films,
        "Half A": films[halves == 0],
        "Half B": films[halves == 1],
        "Before 2019, 10+ RT critic reviews and 100+ RT audience ratings": films[
            films.release_year.lt(2019)
            & films.rt_critic_reviews.ge(10)
            & films.rt_audience_ratings.ge(100)
        ],
    }
    flags = list(groups(films))
    rows = []
    for subset, sample in subsets.items():
        data = sample.join(rank_gaps(sample))
        for label, name, flag in flags:
            selected = data.loc[flag.reindex(data.index)]
            if selected.empty:
                continue
            rows.append(
                {
                    "feature": label,
                    "group": name,
                    "sample": subset,
                    "films": len(selected),
                    "mean_audience_minus_critics": selected[CRITIC_GAP].mean(),
                    "mean_imdb_minus_rt_audience": selected[AUDIENCE_GAP].mean(),
                    "median_imdb_minus_rt_audience": selected[AUDIENCE_GAP].median(),
                    **{
                        f"mean_{pc}": selected[pc].mean()
                        for pc in ["pc1", "pc2", "pc3", "pc4"]
                    },
                }
            )
    pd.DataFrame(rows).round(4).to_csv(TABS / "metadata_groups.csv", index=False)
    film_fields = [
        "film",
        "release_year",
        "genre",
        "maturity_rating",
        "runtime_minutes",
        *FIELDS,
        "pc1",
        "pc2",
        "pc3",
        "pc4",
    ]
    films[FIELDS[1:]] = films[FIELDS[1:]].astype("Int64")
    films[film_fields].join(rank_gaps(films)).round(4).to_csv(
        TABS / "film_components.csv"
    )

    dates = pd.read_csv(RAW / "rt_2020.csv").set_index("rotten_tomatoes_link")
    release = pd.to_datetime(films.rt_path.map(dates.original_release_date))
    months = pd.cut(
        release.dt.month, [0, 4, 5, 12], labels=["Jan–Apr", "May", "Jun–Dec"]
    )
    dates_table = rank_gaps(films).groupby(
        [release.dt.year.rename("release_year"), months.rename("release_months")],
        observed=True,
    )
    windows = dates_table[AUDIENCE_GAP].agg(["size", "mean", "median"]).reset_index()
    windows.rename(
        columns={
            "size": "films",
            "mean": "mean_imdb_minus_rt_audience",
            "median": "median_imdb_minus_rt_audience",
        }
    ).round(4).to_csv(TABS / "audience_gap_by_release_date.csv", index=False)


if __name__ == "__main__":
    analyze_metadata()
