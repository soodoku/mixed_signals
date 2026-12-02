"""Summarize consensus, disagreement and out-of-film prediction."""

import hashlib

import numpy as np
import pandas as pd
from settings import CORE, LABELS, OUT, RAW, ROOT, SCORE_NAMES

FIELDS = [SCORE_NAMES[k] for k in CORE]
NAMES = [LABELS[k] for k in CORE]
TABS = ROOT / "tabs"
PREDICTION_COLUMNS = dict(
    zip(
        NAMES,
        [
            "imdb_prediction",
            "rt_audience_prediction",
            "rt_critics_prediction",
            "metacritic_prediction",
        ],
    )
)
PREDICTION_COLUMNS.update(
    {
        "Audience average": "audience_average_prediction",
        "Critic average": "critic_average_prediction",
        "Four-source average": "four_score_average_prediction",
        "Audience, fitted weights": "audience_fitted_prediction",
        "Four sources, fitted weights": "four_score_fitted_prediction",
    }
)


def components(values):
    standardized = (values - values.mean()) / values.std()
    _, singular, weights = np.linalg.svd(standardized, full_matrices=False)
    weights[0] *= np.sign(weights[0].sum())
    weights[1] *= np.sign(weights[1, :2].sum())
    weights[2] *= np.sign(weights[2, 0])
    weights[3] *= np.sign(weights[3, 3])
    return singular**2 / (singular**2).sum(), weights


def patterns(films):
    values = films[FIELDS]
    rows = []
    for scale, scores in [
        ("Standardized scores", values),
        ("Standardized ranks", values.rank()),
    ]:
        shares, weights = components(scores)
        for pc, (share, vector) in enumerate(zip(shares, weights), start=1):
            rows.append(
                {
                    "scale": scale,
                    "component": pc,
                    "variance_pct": 100 * share,
                    **dict(zip(NAMES, vector)),
                }
            )
    pd.DataFrame(rows).to_csv(TABS / "components.csv", index=False, float_format="%.8f")
    ranks = values.rank(pct=True) * 100
    out = films[
        [
            "imdb_id",
            "film",
            "release_year",
            "rt_critic_reviews",
            "rt_audience_ratings",
            *FIELDS,
        ]
    ].copy()
    for name, field in zip(["imdb", "rt_audience", "rt_critics", "metacritic"], FIELDS):
        out[name + "_percentile"] = ranks[field]
    out["audience_minus_critic_percentile"] = ranks.iloc[:, :2].mean(
        axis=1
    ) - ranks.iloc[:, 2:].mean(axis=1)
    out["imdb_minus_rt_audience_percentile"] = ranks.iloc[:, 0] - ranks.iloc[:, 1]
    for field in [
        "release_year",
        "rt_critic_reviews",
        "rt_audience_ratings",
        *FIELDS[1:],
    ]:
        out[field] = out[field].astype("Int64")
    out.round(4).to_csv(TABS / "film_disagreements.csv", index=False)
    return out


def predictions(features, target, folds, groups):
    """Fit scale conversions using training films only. Predict each film once."""
    output = {name: np.full(len(target), np.nan) for name in groups}
    for fold in np.unique(folds):
        train = folds != fold
        test = ~train
        z = (features - features[train].mean(axis=0)) / features[train].std(axis=0)
        for name, (cols, fitted) in groups.items():
            x = z[:, cols]
            if not fitted:
                x = x.mean(axis=1, keepdims=True)
            design = np.column_stack([np.ones(len(x)), x])
            coef = np.linalg.lstsq(design[train], target[train], rcond=None)[0]
            output[name][test] = design[test] @ coef
    return output


def assess(films, target_name, target, groups, film_predictions=None, fields=FIELDS):
    folds = np.array(
        [
            int.from_bytes(hashlib.sha256(i.encode()).digest()[:4], "big") % 10
            for i in films.imdb_id
        ]
    )
    values = films[fields].to_numpy()
    y = np.asarray(target)
    rows = []
    for method, pred in predictions(values, y, folds, groups).items():
        if film_predictions is not None:
            film_predictions[method] = pred
        rows.append(
            {
                "target": target_name,
                "predictor": method,
                "films": len(y),
                "rmse": np.mean((pred - y) ** 2) ** 0.5,
                "mae": np.abs(pred - y).mean(),
                "spearman": pd.Series(pred).corr(pd.Series(y), method="spearman"),
            }
        )
    return rows


def assess_reelviews(ml):
    reviewed = ml.loc[ml.ratings.ge(100)].dropna(subset=["reelviews_stars_4"])
    groups = {
        "IMDb users": ([0], False),
        "ReelViews": ([4], False),
        "Four-source average": (list(range(4)), False),
        "Five-source average": (list(range(5)), False),
        "Four sources, fitted weights": (list(range(4)), True),
        "Five sources, fitted weights": (list(range(5)), True),
    }
    forecasts = {}
    mean_stars = reviewed.star_sum / reviewed.ratings
    errors = assess(
        reviewed,
        "Mean stars",
        mean_stars,
        groups,
        film_predictions=forecasts,
        fields=[*FIELDS, "reelviews_stars_4"],
    )
    pd.DataFrame(errors).to_csv(
        TABS / "movielens_reelviews_predictions.csv", index=False, float_format="%.6f"
    )
    names = {
        **PREDICTION_COLUMNS,
        "ReelViews": "reelviews_prediction",
        "Five-source average": "five_score_average_prediction",
        "Five sources, fitted weights": "five_score_fitted_prediction",
    }
    detail = reviewed[
        ["imdb_id", "film", "release_year", "ratings", "reelviews_stars_4"]
    ]
    detail.assign(movielens_mean_stars=mean_stars, **forecasts).rename(
        columns=names
    ).to_csv(
        TABS / "movielens_reelviews_film_predictions.csv",
        index=False,
        float_format="%.8f",
    )


def analyze():
    films = pd.read_csv(OUT / "films.csv").dropna(subset=FIELDS)
    disagreements = patterns(films)
    rows = []
    for j, name in enumerate(NAMES):
        others = [i for i in range(4) if i != j]
        groups = {NAMES[i]: ([i], False) for i in others}
        groups["Other three, equal weights"] = (others, False)
        groups["Other three, fitted weights"] = (others, True)
        rows.extend(assess(films, name, films[FIELDS[j]], groups))
    pd.DataFrame(rows).to_csv(
        TABS / "held_out_sources.csv", index=False, float_format="%.6f"
    )
    ml = films.merge(
        pd.read_csv(RAW / "movielens_2021_2023.csv"),
        on="imdb_id",
        validate="one_to_one",
    )
    assess_reelviews(ml)
    groups = {name: ([i], False) for i, name in enumerate(NAMES)}
    groups.update(
        {
            "Audience average": ([0, 1], False),
            "Critic average": ([2, 3], False),
            "Four-source average": ([0, 1, 2, 3], False),
            "Audience, fitted weights": ([0, 1], True),
            "Four sources, fitted weights": ([0, 1, 2, 3], True),
        }
    )
    rows = []
    for threshold in [20, 100, 250]:
        sample = ml[ml.ratings >= threshold]
        for target, y in [
            ("Mean stars", sample.star_sum / sample.ratings),
            ("Approval percentage", 100 * sample.positive / sample.ratings),
        ]:
            save_films = threshold == 100 and target == "Mean stars"
            forecasts = {} if save_films else None
            for r in assess(sample, target, y, groups, forecasts):
                rows.append(
                    dict(r, min_ratings=threshold, ratings=int(sample.ratings.sum()))
                )
            if save_films:
                details = sample[["imdb_id", "film", "release_year", "ratings"]].copy()
                details["movielens_mean_stars"] = y
                details = details.assign(**forecasts).merge(
                    disagreements[["imdb_id", "audience_minus_critic_percentile"]],
                    on="imdb_id",
                    validate="one_to_one",
                )
                details.rename(columns=PREDICTION_COLUMNS).round(6).to_csv(
                    TABS / "movielens_film_predictions.csv", index=False
                )
    pd.DataFrame(rows).to_csv(
        TABS / "movielens_predictions.csv", index=False, float_format="%.6f"
    )


if __name__ == "__main__":
    analyze()
