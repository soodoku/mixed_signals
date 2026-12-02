"""Measure repeatability, cross-site agreement and persistent audience differences."""

import hashlib

import numpy as np
import pandas as pd
from score_patterns import FIELDS
from settings import OUT, RAW, ROOT

TABS = ROOT / "tabs"
GOOGLE = "Google and a MovieLens panel"
RANDOM = "Two MovieLens panels"


def row_correlations(x, y):
    x = x - x.mean(axis=-1, keepdims=True)
    y = y - y.mean(axis=-1, keepdims=True)
    return (x * y).sum(axis=-1) / np.sqrt((x * x).sum(axis=-1) * (y * y).sum(axis=-1))


def panel_benchmark(films, repeats=1000):
    yes = films.positive.to_numpy()
    no = films.ratings.to_numpy() - yes
    google = films.google_approval_pct.to_numpy()
    rng = np.random.default_rng(2021)
    rows = []
    for n in [5, 10, 25, 50]:
        if films.ratings.min() < 2 * n:
            raise ValueError("Not enough votes for disjoint panels")
        first = rng.hypergeometric(yes, no, n, size=(repeats, len(yes)))
        second = rng.hypergeometric(yes - first, no - (n - first), n)
        for name, other in [(RANDOM, second), (GOOGLE, google)]:
            values = row_correlations(first, other)
            lower, median, upper = np.quantile(values, [0.025, 0.5, 0.975])
            rows.append(
                dict(
                    comparison=name,
                    voters_per_movielens_panel=n,
                    films=len(yes),
                    draws=repeats,
                    median_r=median,
                    lower_r=lower,
                    upper_r=upper,
                )
            )
    return pd.DataFrame(rows)


def comparisons(films):
    approval = films.positive / films.ratings
    stars = films.star_sum / films.ratings
    google = films.google_approval_pct
    meta = films.metacritic_score_100
    pairs = [
        ("Google approval", "MovieLens approval", google, approval),
        ("Google approval", "Metacritic critics", google, meta),
        ("MovieLens approval", "Metacritic critics", approval, meta),
        ("RT audience approval", "Metacritic critics", films.rt_audience_pct, meta),
        ("Google approval", "RT audience approval", google, films.rt_audience_pct),
        ("MovieLens mean stars", "MovieLens approval", stars, approval),
    ]
    return pd.DataFrame(
        [
            dict(
                first=a,
                second=b,
                films=len(films),
                pearson=x.corr(y),
                spearman=x.corr(y, method="spearman"),
            )
            for a, b, x, y in pairs
        ]
    )


def film_statistics(films):
    hist = (
        pd.read_csv(RAW / "movielens_star_counts.csv")
        .pivot(index="imdb_id", columns="rating", values="votes")
        .fillna(0)
        .loc[films.index]
    )
    counts = hist.to_numpy()
    totals = counts.sum(axis=1)
    if not np.array_equal(totals, films.ratings):
        raise ValueError("Rating histogram differs from later vote counts")
    stars = hist.columns.to_numpy()
    far = stars[:, None] - stars[None, :] >= 2
    films = films[["film", "release_year", "ratings"]].copy()
    films["two_star_difference_pct"] = (
        200 * ((counts @ far) * counts).sum(axis=1) / (totals * (totals - 1))
    )
    precision = films[["film", "release_year", "ratings"]].copy()
    mean = counts @ stars / totals
    approval = counts[:, stars >= 3.5].sum(axis=1) / totals
    precision["mean_stars"] = mean
    precision["mean_stars_se"] = np.sqrt(
        (counts * (stars - mean[:, None]) ** 2).sum(axis=1) / (totals * (totals - 1))
    )
    precision["approval_pct"] = 100 * approval
    precision["approval_se_pct_points"] = 100 * np.sqrt(
        approval * (1 - approval) / (totals - 1)
    )
    return films, precision


def taste_gaps(films):
    raw = pd.read_csv(RAW / "movielens_taste_groups.csv").dropna(subset=["action"])
    raw = raw[raw.imdb_id.isin(films.index)]
    table = raw.pivot(
        index=["imdb_id", "action"],
        columns="earlier_action_preference",
        values=["votes", "star_sum"],
    ).dropna()
    means = table.star_sum / table.votes
    out = (
        table.votes.astype(int)
        .add_suffix("_votes")
        .join(means.add_suffix("_mean_stars"))
    )
    out["upper_minus_lower_stars"] = means.upper - means.lower
    return out.reset_index().merge(
        films[["film", "release_year"]], on="imdb_id", validate="one_to_one"
    )


def activity_comparison(films):
    # Draw ten ratings from each group for every title so a larger group's
    # advantage in precision cannot masquerade as greater agreement with critics.
    data = pd.read_csv(RAW / "movielens_activity_votes.csv")
    data = data[data.imdb_id.isin(films.index)]
    totals = data.groupby(["imdb_id", "activity"]).votes.sum().unstack().fillna(0)
    ids = totals.index[totals.min(axis=1).ge(10)]
    rng = np.random.default_rng(2022)
    rows = []
    for label, group in data.groupby("activity"):
        hist = (
            group.pivot(index="imdb_id", columns="rating", values="votes")
            .fillna(0)
            .loc[ids]
        )
        remaining = hist.sum(axis=1).to_numpy(dtype=int)
        needed = np.full((1000, len(ids)), 10, dtype=int)
        sums = np.zeros(needed.shape)
        for stars, counts in hist.items():
            counts = counts.to_numpy(dtype=int)
            picked = rng.hypergeometric(counts, remaining - counts, needed)
            sums += stars * picked
            needed -= picked
            remaining -= counts
        for target in ["metacritic_score_100", "google_approval_pct"]:
            r = row_correlations(sums, films.loc[ids, target].to_numpy())
            lo, med, hi = np.quantile(r, [0.025, 0.5, 0.975])
            rows.append(
                dict(
                    prior_ratings=label,
                    films=len(ids),
                    voters_per_film=10,
                    target=target,
                    median_r=med,
                    lower_r=lo,
                    upper_r=hi,
                )
            )
    return pd.DataFrame(rows)


def genre_patterns(films):
    genres = (
        pd.read_csv(TABS / "film_components.csv")
        .set_index("imdb_id")
        .genre.reindex(films.index)
    )
    tags = genres.str.get_dummies("/")
    google = films.google_approval_pct.rank(pct=True) * 100
    gap = google - films.metacritic_score_100.rank(pct=True) * 100
    rows = [
        dict(genre=k, films=int(tags[k].sum()), mean_rank_gap=gap[tags[k].eq(1)].mean())
        for k in tags
        if tags[k].sum() >= 30
    ]
    folds = np.array(
        [
            int.from_bytes(hashlib.sha256(i.encode()).digest()[:4], "big") % 10
            for i in films.index
        ]
    )
    tags = tags.loc[:, tags.sum() >= 30].assign(missing_genre=genres.isna())
    decades = pd.get_dummies(films.release_year // 10)
    X = pd.concat([tags, decades], axis=1).to_numpy(float)
    target = gap.to_numpy()
    predictions = np.empty_like(target)
    baseline = np.empty_like(target)
    for fold in np.unique(folds):
        train = folds != fold
        coef = np.linalg.lstsq(X[train], target[train], rcond=None)[0]
        predictions[~train] = X[~train] @ coef
        baseline[~train] = target[train].mean()
    results = films[["film", "release_year"]].copy()
    results["google_minus_metacritic_rank"] = gap
    results["genre_decade_prediction"] = predictions
    results["training_mean_prediction"] = baseline
    return pd.DataFrame(rows), results


def analyze():
    films = pd.read_csv(OUT / "films.csv").dropna(
        subset=[*FIELDS, "google_approval_pct"]
    )
    votes = pd.read_csv(RAW / "movielens_2021_2023.csv").query("ratings >= 100")
    films = (
        films.merge(votes, on="imdb_id", validate="one_to_one")
        .set_index("imdb_id")
        .sort_index()
    )
    differences, precision = film_statistics(films)
    for filename, result in [
        ("random_panel_agreement", panel_benchmark(films)),
        ("same_film_agreement", comparisons(films)),
        ("within_film_disagreement", differences.reset_index()),
        ("movielens_precision", precision.reset_index()),
        ("later_taste_gaps", taste_gaps(films)),
        ("viewer_activity_agreement", activity_comparison(films)),
    ]:
        result.to_csv(TABS / f"{filename}.csv", index=False, float_format="%.8f")
    genres, predictions = genre_patterns(films)
    genres.to_csv(TABS / "google_critic_genres.csv", index=False, float_format="%.6f")
    predictions.to_csv(TABS / "google_critic_rank_gaps.csv", float_format="%.6f")


if __name__ == "__main__":
    analyze()
