"""Extract the ReelViews rows from the October 2020 Rotten Tomatoes review file."""

import argparse
import csv
import hashlib
import io
import subprocess
import tempfile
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
    with tempfile.TemporaryDirectory(dir=RAW.parent) as directory:
        temp = Path(directory) / RAW.name
        with temp.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(
                output, fields, extrasaction="ignore", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(rows)
        temp.replace(RAW)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, help="local Kaggle ZIP")
    args = parser.parse_args()
    if args.archive:
        extract(args.archive)
        return
    url = (
        "https://www.kaggle.com/api/v1/datasets/download/"
        "stefanoleone992/rotten-tomatoes-movies-and-critic-reviews-dataset"
    )
    with tempfile.TemporaryDirectory() as directory:
        archive = Path(directory) / "rt.zip"
        subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--silent",
                "--show-error",
                "--retry",
                "3",
                "--output",
                str(archive),
                url,
            ],
            check=True,
        )
        extract(archive)


if __name__ == "__main__":
    main()
