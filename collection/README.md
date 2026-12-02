# Collection and provenance

The original collection by Noah Finberg is pinned at commit `c80e60d23b0d80d41c8a19c48e303ccb5cc3e5da` in [google_kg_movie_scraper](https://github.com/NoahFinberg/google_kg_movie_scraper/tree/c80e60d23b0d80d41c8a19c48e303ccb5cc3e5da). Use `git submodule update --init` to populate the local copy. It contains the Wikipedia list builder, Google Knowledge Panel scraper, dependencies and original run instructions. The original Apify requests require credentials and may incur charges. The replication build reads the archived collection.

The historical analysis at [commit 51e4ff7](https://github.com/soodoku/mixed_signals/tree/51e4ff756a66c3dd7c5ae93cd79043107a97fee6) is preserved under [archive/original](../archive/original). Its R code expects its original working directory and the Dataverse source CSV.

## Rebuild the extracts

Run from the repository root. Install the Python dependencies in `requirements.txt`. The Google download is about 985 MB. The archive extractor checks its Dataverse MD5. Ten short CSV fragments have a query fragment and no remaining fields. The extractor omits them and the preparation stage verifies title alignment with every published row.

```sh
curl -fL https://dataverse.harvard.edu/api/access/datafile/4435622 -o raw.csv
python collection/extract_google.py raw.csv
```

The reference extractor takes IMDb’s compressed `title.basics.tsv.gz`, the 2020 Kaggle zip file, a retrieval date and historical-example HTML pages. It verifies the hash of the decompressed 2020 movie file. To repeat the historical analysis exactly, use the committed extracts. A fresh IMDb download or live RT page may differ. Supply the actual retrieval date for a new capture.

```sh
curl -fL https://datasets.imdbws.com/title.basics.tsv.gz -o title.basics.tsv.gz
curl -fL https://www.kaggle.com/api/v1/datasets/download/stefanoleone992/rotten-tomatoes-movies-and-critic-reviews-dataset -o rt.zip
curl -fL https://www.rottentomatoes.com/m/after_last_season -o after.html
curl -fL https://www.rottentomatoes.com/m/the_catered_affair_1956 -o catered.html
python collection/reference_extracts.py title.basics.tsv.gz rt.zip "$(date -u +%F)" after.html catered.html
```

Review changes against the frozen hashes and source rows before designating a new snapshot.

After building the film identifiers with `python scripts/01_prepare_data.py`, the following commands regenerate the later audience counts and star totals. The extractor verifies the MovieLens 32M archive checksum, reads ratings in chunks, and retains the distributor’s terms alongside the compact extract.

```sh
curl -fL https://files.grouplens.org/datasets/movielens/ml-32m.zip -o ml-32m.zip
python collection/movielens.py ml-32m.zip
```

The MovieLens extractor retains each film’s first and last qualifying vote dates in UTC. For future captures, record the UTC retrieval time with each raw response, along with any update date supplied by the source. The [score-date guide](../data/README.md#score-dates) documents which dates are recoverable for the existing sources.

## ReelViews reviews

The same Kaggle zip used for the Rotten Tomatoes film scores includes a critic-review file. Run `make refresh-reelviews` to download the archive, verify it, match reviews, and rebuild the analysis, README and manuscript. To reuse a local download, set `REELVIEWS_ARCHIVE=/path/to/rt.zip` on the make command. For extraction alone with Python 3.11 or later, run `python collection/reelviews.py rt.zip` to reproduce the [source rows](../data/raw/reelviews_2020.csv). The extractor verifies the review file’s SHA-256 and keeps the publisher, author, film path, score text and listed review date. Rebuild the [film matches](../data/derived/reelviews_reviews.csv) and dated score download with `make analysis`. The [data guide](../data/README.md#reelviews) describes the scale and dates.

## Letterboxd and Google approval

`make refresh-letterboxd` downloads the [December 22, 2020 Letterboxd file](https://github.com/sastaffo/LetterBoxd_Movie_Recommnder/blob/46d146ae5111da2eca65a7a2b8b394a636ad72ca/predict_film_ratings/all_film_data/all_film_data.json), verifies SHA-256 and rebuilds the analysis and paper. To use a local copy, pass `LETTERBOXD_FILE=/path/to/all_film_data.json`. The collector’s code reads Letterboxd’s film-page rating and count. The committed crosswalk contains only unambiguous TMDB-to-IMDb movie IDs in the study. Rebuild it and the vote thresholds from the verified MovieLens zip with `python collection/movielens.py ml-32m.zip`.

To reproduce the independent Google audit from the original Dataverse CSV, run `python collection/google_evidence.py raw.csv` against the checked-in film sample, then `make analysis`. The extractor verifies the archive checksum before reading the saved HTML. Its compact output retains the source row number and text needed to check the identity and score. [Google panel extract](../data/raw/google_approval_evidence.csv)

Run `python collection/movielens_tastes.py ml-32m.zip` to rebuild the later rating histograms and the compact inputs for viewer taste and rating activity. This reads the checksum-verified release in chunks and saves counts and star totals by film and group. The offline analysis uses the committed extracts. [Sampling and group definitions](../data/README.md#random-panels-and-viewer-tastes)
