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
        links = links[~links.imdb_id.duplicated(keep=False)].merge(
            films, validate="one_to_one"
        )
        totals = []
        with z.open("ml-32m/ratings.csv") as raw:
            for chunk in pd.read_csv(
                raw, usecols=["movieId", "timestamp", "rating"], chunksize=500_000
            ):
                keep = chunk.timestamp.ge(cutoff) & chunk.movieId.isin(links.movieId)
                votes = chunk.loc[keep, ["movieId", "rating"]].copy()
                votes["positive"] = votes.rating.ge(3.5)
                totals.append(
                    votes.groupby("movieId").agg(
                        sum=("rating", "sum"),
                        count=("rating", "count"),
                        positive=("positive", "sum"),
                    )
                )
        agg = pd.concat(totals).groupby(level=0).sum()
        out = links.merge(agg, on="movieId", validate="one_to_one").sort_values(
            "imdb_id"
        )
        out.rename(columns={"count": "ratings", "sum": "star_sum"})[
            ["imdb_id", "ratings", "star_sum", "positive"]
        ].to_csv(ROOT / "data/raw/movielens_2021_2023.csv", index=False)
        (ROOT / "data/raw/movielens_terms.txt").write_bytes(z.read("ml-32m/README.txt"))


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
