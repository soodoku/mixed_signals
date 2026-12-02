"""Match James Berardinelli's four-star reviews to verified film identities."""

import pandas as pd
from settings import RAW


def match_reviews(films):
    raw = pd.read_csv(RAW / "reelviews_2020.csv")
    reviews = raw.loc[
        raw.publisher_name.eq("ReelViews") & raw.critic_name.eq("James Berardinelli"),
        ["rotten_tomatoes_link", "review_score", "review_date"],
    ].drop_duplicates()
    # A second, different record for a film would need an editorial decision.
    if reviews.rotten_tomatoes_link.duplicated().any():
        raise ValueError("Conflicting ReelViews reviews for one Rotten Tomatoes film")
    reviews["reelviews_stars_4"] = reviews.review_score.str.extract(
        r"^([0-3](?:\.5)?|4)/4$", expand=False
    ).astype(float)
    ids = ["imdb_id", "film", "release_year", "rt_path"]
    matched = films.loc[films.rt_match.eq("matched"), ids].merge(
        reviews.dropna(subset=["reelviews_stars_4"]),
        left_on="rt_path",
        right_on="rotten_tomatoes_link",
        validate="one_to_one",
    )
    matched["reference_date"] = "2020-10-31"
    matched["date_basis"] = "source snapshot as of"
    return matched.rename(columns={"review_date": "rt_listed_review_date"})[
        [
            *ids,
            "reelviews_stars_4",
            "reference_date",
            "date_basis",
            "rt_listed_review_date",
        ]
    ].sort_values("imdb_id")
