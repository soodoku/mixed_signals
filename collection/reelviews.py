"""Extract the ReelViews rows from the October 2020 Rotten Tomatoes review file."""

import csv
import hashlib
import io
import sys
from pathlib import Path
from zipfile import ZipFile

REVIEWS = "rotten_tomatoes_critic_reviews.csv"
SHA256 = "ceaf1851d3948ca24b7a124ac3e15dbf0436666ec8673c25dd3f2ee0a5580c1f"
RAW = Path(__file__).resolve().parents[1] / "data/raw/reelviews_2020.csv"


def extract(archive):
    fields = [
        "rotten_tomatoes_link",
        "publisher_name",
        "critic_name",
        "review_score",
        "review_date",
    ]
    with ZipFile(archive) as zipped:
        with zipped.open(REVIEWS) as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != SHA256:
                raise ValueError("Unexpected Rotten Tomatoes review snapshot")
        with zipped.open(REVIEWS) as stream:
            rows = [
                r
                for r in csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8"))
                if r["publisher_name"] == "ReelViews"
            ]
    with RAW.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(
            output, fields, extrasaction="ignore", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    extract(sys.argv[1])
