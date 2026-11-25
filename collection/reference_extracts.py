"""Freeze identity and score fields from the reference downloads."""

import csv
import gzip
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

raw = Path(__file__).resolve().parents[1] / "data/raw"
panel = pd.read_csv(raw / "google_panel_fields.csv")
ids = set(panel.IMDb_link.str.extract(r"/title/(tt\d+)")[0].dropna())
ids.update("tt" + str(int(i[2:])).zfill(7) for i in list(ids))
fields = ["tconst", "titleType", "primaryTitle", "originalTitle", "startYear"]
with gzip.open(sys.argv[1], "rt") as src, (raw / "imdb_identity.csv").open("w") as dest:
    w = csv.DictWriter(dest, fields, extrasaction="ignore")
    w.writeheader()
    for row in csv.DictReader(src, delimiter="\t", quoting=csv.QUOTE_NONE):
        if row["tconst"] in ids:
            w.writerow(row)
with zipfile.ZipFile(sys.argv[2]) as z:
    content = z.read("rotten_tomatoes_movies.csv")
    if (
        hashlib.sha256(content).hexdigest()
        != "c21dbd4849691e9b938a1bba362e374bb1aa82d5178ce7b8e06a17c14c3e9251"
    ):
        raise ValueError("Unexpected 2020 Rotten Tomatoes source file")
    rt = pd.read_csv(io.BytesIO(content))

cols = [
    "rotten_tomatoes_link",
    "movie_title",
    "original_release_date",
    "directors",
    "tomatometer_rating",
    "tomatometer_count",
    "audience_rating",
    "audience_count",
]
rt.loc[:, cols].to_csv(raw / "rt_2020.csv", index=False)
# Keep the two motivating scorecards separately because their collection date differs.
observations = []
for path in sys.argv[4:]:
    soup = BeautifulSoup(Path(path).read_bytes(), "html.parser")
    card = json.loads(soup.select_one("#media-scorecard-json").string)
    source = soup.select_one('link[rel="canonical"]')["href"]
    observations.append(
        {
            "url": source,
            "retrieved": sys.argv[3],
            "critics": card["criticsScore"],
            "audience": card["audienceScore"],
        }
    )
(raw / "rt_scorecards.json").write_text(json.dumps(observations, indent=2) + "\n")
