"""Reconcile archive rows, verify film identity and attach labeled scores."""

import re
import unicodedata
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
from dated_scores import write_dated_scores
from reelviews import match_reviews
from settings import LABELS, OUT, RAW, ROOT, SCORE_NAMES


def norm(value):
    if pd.isna(value):
        return ""
    return re.sub(
        r"[^a-z0-9]",
        "",
        unicodedata.normalize("NFKD", str(value)).casefold().replace("&", "and"),
    )


def path_from_url(value):
    if pd.isna(value):
        return None
    u = urlsplit(value)
    if u.hostname in {
        "rottentomatoes.com",
        "www.rottentomatoes.com",
    } and u.path.startswith("/m/"):
        return u.path.strip("/")
    return None


def attach_letterboxd(films, identities):
    source = pd.read_csv(RAW / "letterboxd_2020.csv")
    links = pd.read_csv(RAW / "movielens_tmdb_links.csv")
    audit = source.merge(links, on="tmdb_id", how="left", validate="one_to_one")
    titles = films[["imdb_id", "film", "release_year"]].merge(
        identities[["tconst", "originalTitle"]],
        left_on="imdb_id",
        right_on="tconst",
        validate="one_to_one",
    )
    audit = audit.merge(titles, on="imdb_id", how="left", validate="many_to_one")
    name = audit.source_title.map(norm)
    correct_title = name.eq(audit.film.map(norm)) | name.eq(
        audit.originalTitle.map(norm)
    )
    audit["decision"] = np.select(
        [
            audit.film.isna(),
            ~correct_title,
            ~audit.release_year.sub(audit.source_year)
            .abs()
            .le(1)
            .fillna(False)
            .astype(bool),
        ],
        ["no unique crosswalk to study film", "title differs", "year differs"],
        default="matched",
    )
    audit["reference_date"] = "2020-12-22"
    audit["date_basis"] = "file commit (upper bound)"
    audit["release_year"] = audit.release_year.astype("Int64")
    audit.drop(columns=["tconst", "originalTitle"]).to_csv(
        OUT / "letterboxd_matches.csv", index=False
    )
    matched = audit[audit.decision.eq("matched")][
        ["imdb_id", "stars", "rating_count"]
    ].rename(
        columns={
            "stars": "letterboxd_snapshot_stars_5",
            "rating_count": "letterboxd_rating_count",
        }
    )
    out = films.rename(
        columns={"letterboxd_score_5": "letterboxd_panel_stars_5"}
    ).merge(matched, on="imdb_id", how="left", validate="one_to_one")
    out["letterboxd_rating_count"] = out.letterboxd_rating_count.astype("Int64")
    out["letterboxd_score_5"] = out.letterboxd_snapshot_stars_5.combine_first(
        out.letterboxd_panel_stars_5
    )
    return out


def prepare():
    OUT.mkdir(exist_ok=True)
    d = pd.read_csv(ROOT / "archive/original/data/movie_all_subset.csv")
    a = pd.read_csv(RAW / "google_panel_fields.csv")
    if not a.title.equals(d.title):
        raise ValueError("Archive and published row order differ")
    d["archive_row"] = np.arange(1, len(d) + 1)
    d["query"] = a["query"]
    d["person_panel"] = a.person_panel
    d["imdb_id"] = a.IMDb_link.str.extract(
        r"^https?://(?:www\.)?imdb\.com/title/(tt\d+)(?:/|$)"
    )[0]
    d["rt_path"] = a.rotten_tomatoes_link.map(path_from_url)
    stats = []
    for k, scale in {
        "IMDb_rating": "/10",
        "rotten_tomatoes_rating": "%",
        "meta_critic_rating": "%",
        "p_google_likes": "%",
    }.items():
        z = pd.to_numeric(
            a[k].str.extract(r"^\s*(\d+(?:\.\d+)?)\s*" + scale + r"\s*(?:·\s*)?$")[0]
        )
        if not z[z.notna() & d[k].notna()].equals(d.loc[z.notna() & d[k].notna(), k]):
            raise ValueError(f"Conflicting original and archival scores for {k}")
        stats.append([k, d[k].count(), (z.notna() & d[k].isna()).sum()])
        d[k] = d[k].combine_first(z)
    d.rename(columns={"rotten_tomatoes_rating": "rt_google_unlabeled"}, inplace=True)
    pd.DataFrame(stats, columns=["field", "published", "recovered"]).replace(
        {"field": SCORE_NAMES | {"rotten_tomatoes_rating": "rt_unlabeled_pct"}}
    ).to_csv(ROOT / "tabs/recovery.csv", index=False)
    ids = pd.read_csv(RAW / "imdb_identity.csv", na_values=["\\N"])
    d["archive_imdb_id"] = d.imdb_id
    canonical = d.imdb_id.dropna().map(lambda i: "tt" + str(int(i[2:])).zfill(7))
    d["imdb_id"] = d.imdb_id.where(d.imdb_id.isin(ids.tconst), canonical)
    d = d.merge(
        ids, left_on="imdb_id", right_on="tconst", how="left", validate="many_to_one"
    )
    q = d["query"].str.extract(r"(?s)^\s*(.*?)\s+movie\s+(\d{4})\s*$")
    qy = pd.to_numeric(q[1])
    titles = d[["primaryTitle", "originalTitle"]].apply(lambda c: c.map(norm))
    query_ok = titles.eq(q[0].map(norm), axis=0).any(axis=1) & q[0].map(norm).ne("")
    panel_ok = titles.eq(d.title.map(norm), axis=0).any(axis=1) & d.title.notna()
    d["decision"] = np.select(
        [
            d.person_panel,
            d.imdb_id.isna(),
            d.tconst.isna(),
            d.titleType.ne("movie"),
            ~d.startYear.between(1950, 2020),
            ~(query_ok & panel_ok),
            ~qy.sub(d.startYear).abs().le(1),
        ],
        [
            "person",
            "missing IMDb ID",
            "unresolved IMDb ID",
            "other title type",
            "outside release years",
            "title requires review",
            "query year requires review",
        ],
        default="eligible",
    )
    score_cols = [c for c in SCORE_NAMES if c in d and c != "rt_google_unlabeled"] + [
        "rt_google_unlabeled"
    ]
    d["year"] = d.year.astype("Int64")
    d["startYear"] = d.startYear.astype("Int64")
    d[
        [
            "archive_row",
            "query",
            "title",
            "year",
            "archive_imdb_id",
            "imdb_id",
            "primaryTitle",
            "startYear",
            "titleType",
            "rt_path",
            "decision",
            *score_cols,
        ]
    ].rename(
        columns={
            **SCORE_NAMES,
            "year": "panel_year",
            "startYear": "release_year",
            "primaryTitle": "film",
            "title": "panel_title",
            "titleType": "title_type",
        }
    ).to_csv(
        OUT / "panel_rows.csv", index=False
    )
    ok = d[d.decision == "eligible"]
    groups = ok.groupby("imdb_id", sort=True)
    fields = score_cols + ["rt_path"]
    disagreements = groups[fields].nunique().gt(1)
    films = groups[
        ["primaryTitle", "originalTitle", "startYear", "directors"] + fields
    ].first()
    films[fields] = films[fields].mask(disagreements)
    conflicts = disagreements.stack()
    conflicts.index.names = ["imdb_id", "field"]
    conflicts[conflicts].rename("conflict").to_csv(ROOT / "tabs/conflicts.csv")
    films["panel_rows"] = groups.size()
    rt = pd.read_csv(RAW / "rt_2020.csv")
    films = films.reset_index()
    films["panel_rt_path"] = films.rt_path
    rt["key_title"] = rt.movie_title.map(norm)
    rt["key_director"] = rt.directors.map(norm)
    rt["key_year"] = pd.to_numeric(
        rt.original_release_date.str[:4], errors="coerce"
    ).astype("Int64")
    keys = ["key_title", "key_director", "key_year"]
    unique = (
        rt.loc[
            ~rt.duplicated(keys, keep=False)
            & rt.key_director.ne("")
            & rt.key_title.ne("")
        ]
        .set_index(keys)
        .rotten_tomatoes_link
    )
    films["key_director"] = films.directors.str.replace(
        r"^Directors?:\s*", "", regex=True
    ).map(norm)
    linked = films.rt_path.isin(rt.rotten_tomatoes_link)
    lookup = pd.MultiIndex.from_arrays(
        [films.primaryTitle.map(norm), films.key_director, films.startYear]
    )
    films["rt_path"] = films.rt_path.where(
        linked, pd.Series(lookup.map(unique), index=films.index)
    )
    films["rt_match_method"] = np.where(
        linked, "archive URL", "unique title, year and director"
    )
    films = films.merge(
        rt,
        left_on="rt_path",
        right_on="rotten_tomatoes_link",
        how="left",
        validate="many_to_one",
    )
    issue = films.rt_path.notna() & films.rt_path.duplicated(keep=False)
    year = pd.to_numeric(films.original_release_date.str[:4], errors="coerce")
    # Some RT listings include the original or alternate title in parentheses.
    same_title = [
        norm(t) in {norm(s), *(norm(x) for x in re.split(r"[()]", str(s)))}
        for t, s in zip(films.primaryTitle, films.movie_title)
    ]
    films["rt_match"] = np.select(
        [
            films.rt_path.isna(),
            issue,
            films.movie_title.isna(),
            ~(
                year.sub(films.startYear).abs().le(1).fillna(False).astype(bool)
                & pd.Series(same_title)
            ),
        ],
        [
            "no verified snapshot match",
            "shared RT link",
            "outside snapshot",
            "needs identity review",
        ],
        default="matched",
    )
    matched = films.rt_match.eq("matched")
    for dest, src in {
        "rt_critics": "tomatometer_rating",
        "rt_audience": "audience_rating",
        "rt_critic_reviews": "tomatometer_count",
        "rt_audience_ratings": "audience_count",
    }.items():
        films[dest] = films[src].where(matched)
    films.loc[~matched, "rt_match_method"] = None
    films["startYear"] = films.startYear.astype("Int64")
    for col in [
        "rt_critics",
        "rt_audience",
        "rt_critic_reviews",
        "rt_audience_ratings",
        "rt_google_unlabeled",
        "p_google_likes",
        "meta_critic_rating",
    ]:
        films[col] = films[col].astype("Int64")
    output = films[
        [
            "imdb_id",
            "primaryTitle",
            "startYear",
            "panel_rows",
            "panel_rt_path",
            "rt_path",
            "rt_match",
            "rt_match_method",
            "rt_google_unlabeled",
            "rt_critic_reviews",
            "rt_audience_ratings",
            *(c for c in LABELS if c in films),
            "reelviews_rating",
        ]
    ].rename(
        columns={**SCORE_NAMES, "primaryTitle": "film", "startYear": "release_year"}
    )
    reviews = match_reviews(output)
    output = output.merge(
        reviews[["imdb_id", "reelviews_stars_4"]],
        how="left",
        on="imdb_id",
        validate="one_to_one",
    )
    output = attach_letterboxd(output, ids)
    output.to_csv(OUT / "films.csv", index=False)
    reviews.to_csv(OUT / "reelviews_reviews.csv", index=False)
    write_dated_scores(output)
    return output


if __name__ == "__main__":
    prepare()
