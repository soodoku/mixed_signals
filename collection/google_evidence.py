"""Read film identity and the Google approval label directly from archived HTML."""

import csv
import hashlib
import re
import sys
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup, SoupStrainer

ROOT = Path(__file__).resolve().parents[1]
ATTRS = ["title", "subtitle", "kc:/ugc:thumbs_up", "kc:/film/film:reviews"]


def read_panel(html):
    soup = BeautifulSoup(
        html or "", "html.parser", parse_only=SoupStrainer(attrs={"data-attrid": ATTRS})
    )

    def field(key):
        tag = soup.find(attrs={"data-attrid": key})
        return tag.get_text(" ", strip=True) if tag else ""

    card = soup.find(attrs={"data-attrid": ATTRS[3]})
    links = card.find_all("a", href=True) if card else []
    ids = {
        m[1]
        for link in links
        if (
            m := re.fullmatch(
                r"https?://(?:www\.)?imdb\.com/title/(tt\d+)/?", link["href"]
            )
        )
    }
    thumbs = soup.find(attrs={"data-attrid": ATTRS[2]})
    label = thumbs.find(string=re.compile(r"%.*liked", re.I)) if thumbs else None
    return (
        field("title"),
        field("subtitle"),
        "|".join(sorted(ids)),
        label.parent.get_text(" ", strip=True) if label else "",
    )


def extract(path):
    with path.open("rb") as source:
        if (
            hashlib.file_digest(source, "md5").hexdigest()
            != "f95c8cec26adce2a12e5192fc4722032"
        ):
            raise ValueError("Unexpected Google archive")
    # Include duplicate panels so a correct row cannot hide a conflicting one.
    films = pd.read_csv(
        ROOT / "tabs/movielens_film_predictions.csv", usecols=["imdb_id"]
    )
    panels = pd.read_csv(ROOT / "data/derived/panel_rows.csv")
    selected = panels[
        panels.imdb_id.isin(films.imdb_id) & panels.decision.eq("eligible")
    ]
    expected = selected.set_index("archive_row")["query"].to_dict()
    csv.field_size_limit(sys.maxsize)
    records = []
    with path.open(newline="") as source:
        index = 0
        for row in csv.DictReader(source):
            if row["kp_whole_page_html"] is None:
                continue
            index += 1
            if index in expected:
                if row["query"] != expected[index]:
                    raise ValueError(
                        f"Archive row {index} differs from the matched query"
                    )
                records.append(
                    (index, row["query"], *read_panel(row["kp_whole_page_html"]))
                )
    if len(records) != len(expected):
        raise ValueError("Incomplete Google audit frame")
    pd.DataFrame(
        records,
        columns=[
            "archive_row",
            "query",
            "html_title",
            "html_subtitle",
            "html_imdb_id",
            "html_approval_label",
        ],
    ).to_csv(ROOT / "data/raw/google_approval_evidence.csv", index=False)


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
