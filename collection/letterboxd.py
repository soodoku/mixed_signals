"""Extract the published Letterboxd averages frozen in December 2020."""

import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data/raw"
SHA256 = "36dcf2cee977056145d353857202dde7e90348b0f581f28f14afbdb2ba924f61"


URL = (
    "https://raw.githubusercontent.com/sastaffo/LetterBoxd_Movie_Recommnder/"
    "46d146ae5111da2eca65a7a2b8b394a636ad72ca/"
    "predict_film_ratings/all_film_data/all_film_data.json"
)


def extract(content):
    if hashlib.sha256(content).hexdigest() != SHA256:
        raise ValueError("Unexpected December 2020 Letterboxd snapshot")
    columns = {
        "lid": "letterboxd_id",
        "tmdb_id": "tmdb_id",
        "name": "source_title",
        "release_year": "source_year",
        "url": "film_path",
        "avg_rating": "stars",
        "number_of_ratings": "rating_count",
    }
    source = pd.DataFrame(json.loads(content).values())[list(columns)].rename(
        columns=columns
    )
    if not (
        source.letterboxd_id.is_unique
        and source.tmdb_id.is_unique
        and source.stars.between(0.5, 5).all()
        and source.rating_count.gt(0).all()
    ):
        raise ValueError("Unexpected Letterboxd film identifiers or ratings")
    source.sort_values("letterboxd_id").to_csv(RAW / "letterboxd_2020.csv", index=False)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        extract(Path(sys.argv[1]).read_bytes())
    else:
        with urlopen(URL, timeout=90) as response:
            extract(response.read())
