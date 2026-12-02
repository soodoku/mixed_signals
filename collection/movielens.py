"""Extract later MovieLens ratings for the matched films, one row per IMDb ID."""

import hashlib
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def extract(path):
    with path.open("rb") as f:
        if (
            hashlib.file_digest(f, "md5").hexdigest()
            != "d472be332d4daa821edc399621853b57"
        ):
            raise ValueError("Expected the GroupLens MovieLens 32M release")
    films = pd.read_csv(ROOT / "data/derived/films.csv", usecols=["imdb_id"])
    cutoff = int(pd.Timestamp("2021-04-01", tz="UTC").timestamp())
    with zipfile.ZipFile(path) as z:
        links = pd.read_csv(z.open("ml-32m/links.csv"), dtype={"imdbId": str})
        links["imdb_id"] = "tt" + links.imdbId.str.zfill(7)
        unambiguous = (
            links.tmdbId.notna()
            & ~links.tmdbId.duplicated(keep=False)
            & ~links.imdb_id.duplicated(keep=False)
        )
        crosswalk = links.loc[unambiguous, ["imdb_id", "tmdbId"]].rename(
            columns={"tmdbId": "tmdb_id"}
        )
        crosswalk["tmdb_id"] = crosswalk.tmdb_id.astype("int64")
        crosswalk.merge(films, on="imdb_id", validate="one_to_one").sort_values(
            "imdb_id"
        ).to_csv(ROOT / "data/raw/movielens_tmdb_links.csv", index=False)
        links = links[~links.imdb_id.duplicated(keep=False)].merge(
            films, validate="one_to_one"
        )
        totals = []
        with z.open("ml-32m/ratings.csv") as raw:
            for chunk in pd.read_csv(
                raw, usecols=["movieId", "timestamp", "rating"], chunksize=500_000
            ):
                keep = chunk.timestamp.ge(cutoff) & chunk.movieId.isin(links.movieId)
                votes = chunk.loc[keep, ["movieId", "rating", "timestamp"]].copy()
                votes["positive"] = votes.rating.ge(3.5)
                votes["at_least_3"] = votes.rating.ge(3)
                votes["at_least_4"] = votes.rating.ge(4)
                totals.append(
                    votes.groupby("movieId").agg(
                        sum=("rating", "sum"),
                        count=("rating", "count"),
                        positive=("positive", "sum"),
                        at_least_3=("at_least_3", "sum"),
                        at_least_4=("at_least_4", "sum"),
                        first_vote=("timestamp", "min"),
                        last_vote=("timestamp", "max"),
                    )
                )
        agg = (
            pd.concat(totals)
            .groupby(level=0)
            .agg(
                {
                    "sum": "sum",
                    "count": "sum",
                    "positive": "sum",
                    "at_least_3": "sum",
                    "at_least_4": "sum",
                    "first_vote": "min",
                    "last_vote": "max",
                }
            )
        )
        out = links.merge(agg, on="movieId", validate="one_to_one").sort_values(
            "imdb_id"
        )
        for field in ["first_vote", "last_vote"]:
            out[field + "_on"] = pd.to_datetime(out[field], unit="s", utc=True).dt.date
        out.rename(columns={"count": "ratings", "sum": "star_sum"})[
            [
                "imdb_id",
                "ratings",
                "star_sum",
                "positive",
                "at_least_3",
                "at_least_4",
                "first_vote_on",
                "last_vote_on",
            ]
        ].to_csv(ROOT / "data/raw/movielens_2021_2023.csv", index=False)
        (ROOT / "data/raw/movielens_terms.txt").write_bytes(z.read("ml-32m/README.txt"))


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
