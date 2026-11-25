"""Extract archived queries and score provenance in original row order."""

import csv
import hashlib
import re
import sys
from pathlib import Path

raw = Path(sys.argv[1])
output_path = Path(__file__).resolve().parents[1] / "data/raw/google_panel_fields.csv"
with raw.open("rb") as stream:
    assert (
        hashlib.file_digest(stream, "md5").hexdigest()
        == "f95c8cec26adce2a12e5192fc4722032"
    )
csv.field_size_limit(sys.maxsize)
columns = [
    "query",
    "title",
    "IMDb_link",
    "IMDb_rating",
    "rotten_tomatoes_link",
    "rotten_tomatoes_rating",
    "meta_critic_link",
    "meta_critic_rating",
    "p_google_likes",
]
with raw.open(newline="") as source, output_path.open("w", newline="") as output:
    writer = csv.DictWriter(
        output, fieldnames=columns + ["panel_slots", "person_panel"]
    )
    writer.writeheader()
    for r in csv.DictReader(source):
        if r["kp_whole_page_html"] is None:
            assert all(r[k] is None for k in columns if k != "query")
            continue
        result = {k: r[k] for k in columns}
        result["panel_slots"] = len(
            re.findall(r'<a\b[^>]*\bclass="NY3LVe"', r["kp_whole_page_html"] or "")
        )
        result["person_panel"] = 'data-attrid="kc:/people/person:born"' in (
            r["kp_whole_page_html"] or ""
        )
        writer.writerow(result)
