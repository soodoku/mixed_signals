"""Freeze later rating histograms and ratings from viewers grouped by earlier tastes."""

import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
CUTOFF = int(pd.Timestamp("2021-04-01", tz="UTC").timestamp())


def ratings(archive):
    with archive.open("ml-32m/ratings.csv") as stream:
        yield from pd.read_csv(stream, chunksize=500_000)


def extract(path):
    with path.open("rb") as source:
        if (
            hashlib.file_digest(source, "md5").hexdigest()
            != "d472be332d4daa821edc399621853b57"
        ):
            raise ValueError("Expected the MovieLens 32M release")
    with ZipFile(path) as archive:
        movies = pd.read_csv(archive.open("ml-32m/movies.csv")).set_index("movieId")
        tagged = movies[movies.genres.ne("(no genres listed)")].genres.dropna()
        action = tagged.str.split("|", regex=False).map(lambda tags: "Action" in tags)
        # Center on the title's earlier mean so liking well-regarded films
        # cannot by itself place a viewer in the action-preferring group.
        chunks = []
        for frame in ratings(archive):
            before = frame[frame.timestamp.lt(CUTOFF)]
            chunks.append(before.groupby("movieId").rating.agg(["sum", "count"]))
        totals = pd.concat(chunks).groupby(level=0).sum()
        means = totals["sum"] / totals["count"]
        leave_one_out = (
            totals["count"].div(totals["count"].sub(1)).where(totals["count"].gt(1))
        )
        histories = []
        chunks = []
        for frame in ratings(archive):
            earlier = frame[frame.timestamp.lt(CUTOFF)]
            histories.append(earlier.userId.value_counts())
            before = earlier[earlier.movieId.isin(action.index)].copy()
            before["action"] = before.movieId.map(action)
            before["residual"] = (
                before.rating - before.movieId.map(means)
            ) * before.movieId.map(leave_one_out)
            chunks.append(
                before.groupby(["userId", "action"]).residual.agg(["sum", "count"])
            )
        history = pd.concat(chunks).groupby(level=[0, 1]).sum().unstack()
        eligible = history["count"].ge(5).all(axis=1)
        mean = history.loc[eligible, "sum"] / history.loc[eligible, "count"]
        preference = mean[True] - mean[False]
        low, high = preference.quantile([0.25, 0.75])
        groups = pd.concat(
            [
                pd.Series("lower", index=preference[preference.le(low)].index),
                pd.Series("upper", index=preference[preference.ge(high)].index),
            ]
        )
        links = pd.read_csv(archive.open("ml-32m/links.csv"), dtype={"imdbId": str})
        links["imdb_id"] = "tt" + links.imdbId.str.zfill(7)
        links = links[~links.imdb_id.duplicated(keep=False)].set_index("movieId")
        ids = pd.read_csv(RAW / "movielens_2021_2023.csv").imdb_id
        links = links[links.imdb_id.isin(ids)]
        logged = pd.concat(histories).groupby(level=0).sum()
        activity = pd.concat(
            [
                pd.Series("1 to 20", index=logged[logged.le(20)].index),
                pd.Series("200 or more", index=logged[logged.ge(200)].index),
            ]
        )
        histograms, later, activity_votes = [], [], []
        for frame in ratings(archive):
            after = frame[
                frame.timestamp.ge(CUTOFF) & frame.movieId.isin(links.index)
            ].copy()
            histograms.append(after.groupby(["movieId", "rating"]).size())
            after["activity"] = after.userId.map(activity)
            activity_votes.append(
                after.groupby(["movieId", "activity", "rating"]).size()
            )
            after["group"] = after.userId.map(groups)
            later.append(
                after.groupby(["movieId", "group"]).rating.agg(["sum", "count"])
            )
    activity_hist = (
        pd.concat(activity_votes)
        .groupby(level=[0, 1, 2])
        .sum()
        .rename("votes")
        .reset_index()
    )
    activity_hist["imdb_id"] = activity_hist.movieId.map(links.imdb_id)
    activity_hist[["imdb_id", "activity", "rating", "votes"]].sort_values(
        ["imdb_id", "activity", "rating"]
    ).to_csv(RAW / "movielens_activity_votes.csv", index=False)
    hist = (
        pd.concat(histograms).groupby(level=[0, 1]).sum().rename("votes").reset_index()
    )
    hist["imdb_id"] = hist.movieId.map(links.imdb_id)
    hist[["imdb_id", "rating", "votes"]].sort_values(["imdb_id", "rating"]).to_csv(
        RAW / "movielens_star_counts.csv", index=False
    )
    later = pd.concat(later).groupby(level=[0, 1]).sum().reset_index()
    later["imdb_id"] = later.movieId.map(links.imdb_id)
    later["action"] = later.movieId.map(action)
    later.rename(
        columns={
            "sum": "star_sum",
            "count": "votes",
            "group": "earlier_action_preference",
        }
    )[
        ["imdb_id", "action", "earlier_action_preference", "star_sum", "votes"]
    ].sort_values(
        ["imdb_id", "earlier_action_preference"]
    ).to_csv(
        RAW / "movielens_taste_groups.csv", index=False
    )


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
