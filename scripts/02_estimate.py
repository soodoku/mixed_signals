"""Order every pair of distinct films and count agreement, reversals and ties."""

from itertools import combinations

import numpy as np
import pandas as pd
from gap_concentration import analyze_concentration
from metadata_patterns import analyze_metadata
from score_patterns import analyze
from settings import CORE, LABELS, MIN_FILMS, OUT, ROOT, SCORE_NAMES


def compare(x, y):
    pairs = pd.concat([x, y], axis=1).dropna()
    n = len(pairs)
    total = n * (n - 1) // 2
    result = {
        "films": n,
        "possible_orders": total,
        "reversals": None,
        "ties": None,
        "untied_orders": None,
        "reversal_pct": None,
        "pearson": None,
        "spearman": None,
    }
    if n < MIN_FILMS:
        return dict(result, status="fewer than 100 shared films")
    if pairs.nunique().min() < 2:
        return dict(result, status="constant score")
    counts = pd.crosstab(pairs.iloc[:, 0], pairs.iloc[:, 1]).to_numpy(dtype=np.int64)
    earlier = np.cumsum(counts, axis=0) - counts
    higher = earlier.sum(axis=1)[:, None] - np.cumsum(earlier, axis=1)
    lower = np.cumsum(earlier, axis=1) - earlier
    reverse = int((counts * higher).sum())
    ordered = reverse + int((counts * lower).sum())
    result.update(
        reversals=reverse,
        ties=total - ordered,
        untied_orders=ordered,
        reversal_pct=100 * reverse / ordered,
        pearson=pairs.iloc[:, 0].corr(pairs.iloc[:, 1]),
        spearman=pairs.iloc[:, 0].corr(pairs.iloc[:, 1], method="spearman"),
        status="reported",
    )
    return result


def comparisons(data, fields):
    records = []
    for a, b in combinations(fields, 2):
        records.append(
            {
                "source_a": LABELS[a],
                "source_b": LABELS[b],
                **compare(data[SCORE_NAMES[a]], data[SCORE_NAMES[b]]),
            }
        )
    frame = pd.DataFrame(records)
    for col in ["reversals", "ties", "untied_orders"]:
        frame[col] = frame[col].astype("Int64")
    return frame


if __name__ == "__main__":
    films = pd.read_csv(OUT / "films.csv")
    main = films.dropna(subset=[SCORE_NAMES[k] for k in CORE])
    for filename, data, fields in [
        ("platform_pairs", films, LABELS),
        ("common_films", main, CORE),
    ]:
        comparisons(data, fields).to_csv(
            ROOT / "tabs" / (filename + ".csv"), index=False, float_format="%.8f"
        )
    large_counts = main.loc[
        main.rt_critic_reviews.ge(10) & main.rt_audience_ratings.ge(100)
    ]
    comparisons(large_counts, CORE).to_csv(
        ROOT / "tabs/review_count_sensitivity.csv", index=False, float_format="%.8f"
    )
    analyze()
    analyze_metadata()
    analyze_concentration()
