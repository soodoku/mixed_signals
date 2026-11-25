# Film ratings and source records

Start with [films.csv](derived/films.csv), one row per accepted IMDb film ID. [panel_rows.csv](derived/panel_rows.csv) records every original search result, query, returned title, original and normalized ID, decision, and extracted scores. Rows awaiting identity review remain available there. The collection covers films appearing on Wikipedia’s American film lists. Country of production has not been independently verified.

## Sources

| Source | Observation and purpose |
|---|---|
| [Harvard Dataverse film archive](https://doi.org/10.7910/DVN/9HDZFU) | Google Knowledge Panels deposited in March 2021. The [compact extract](raw/google_panel_fields.csv) retains original queries, linked pages and score text. The [historical data](../archive/original/data/movie_all_subset.csv) preserve the other platforms. |
| [IMDb non-commercial datasets](https://data.imdb.com/non-commercial-datasets/) | Title type, original title, display title and year retrieved November 24, 2026. Only identity information from the title file is used. Historical IMDb scores still come from the panels. Information courtesy of IMDb. |
| [Stefano Leone’s Rotten Tomatoes dataset](https://www.kaggle.com/datasets/stefanoleone992/rotten-tomatoes-movies-and-critic-reviews-dataset) | October 2020 snapshot with separate critic and audience scores, counts, director, title, release date and page path. The compact input includes all 17,712 listings for matching. Kaggle identifies the dataset license as CC0. |
| [After Last Season](https://www.rottentomatoes.com/m/after_last_season) and [The Catered Affair](https://www.rottentomatoes.com/m/the_catered_affair_1956) | The two direct scorecards retrieved November 24, 2026 are preserved as [dated examples](raw/rt_scorecards.json). They illustrate whose score appeared and how scores can change. Only the 2020 labeled collection feeds the historical comparisons. |

## Film identity

The preparation script checks the archive and the original export in row order. Complete, scale-labeled archive scores fill gaps for IMDb, Rotten Tomatoes, Metacritic and Google. A disagreement on an overlapping numeric observation stops the build. The untyped Rotten Tomatoes percentage is never assigned to a rater population.

Each eligible row needs a resolvable IMDb title ID, title type `movie`, an IMDb release year from 1950 through 2020, and agreement of both the search title and the returned title with an IMDb primary or original title. The query year may differ from the IMDb year by one year to accommodate release calendars. Matching ignores punctuation, accents and case. When an archived IMDb link contains surplus leading zeros, the numeric ID is normalized and still has to pass the same title and year checks. These rules leave genuine alternate spellings and some legitimate films outside the sample. The [panel flow](../tabs/panel_flow.csv) records exclusions.

Repeated rows for a verified IMDb ID contribute one film. Nonmissing observations are combined when they agree. Conflicting fields are withheld and listed in [conflicts.csv](../tabs/conflicts.csv). Rotten Tomatoes links are checked against the historical film title and a release year within one year. For paths absent from the historical collection, an exact normalized title, release year and director must identify a unique listing. Multiple accepted IMDb IDs pointing to one RT listing are withheld. The film file records the method and the [match decision](../tabs/film_flow.csv).

## Reading the columns

| Column | Meaning |
|---|---|
| `imdb_id`, `film`, `release_year` | Verified film identifier, IMDb display title, integer release year |
| `rt_unlabeled_pct` | Google’s historical Rotten Tomatoes percentage, rater population unknown |
| `rt_critics_pct`, `rt_critic_reviews` | Positive critic reviews as a percentage and the published count of critic reviews |
| `rt_audience_pct`, `rt_audience_ratings` | Audience approval percentage and the published audience count |
| `imdb_user_score_10`, `metacritic_score_100`, `google_approval_pct` | Weighted IMDb user score, Metacritic critic score, and Google users’ approval |
| `panel_rows`, `panel_rt_path`, `rt_path`, `rt_match`, `rt_match_method` | Number of accepted archive rows, original and candidate RT paths, decision and accepted match method |

Other score columns specify their source and their original scale. Blanks indicate unavailable or withheld values. Zero is an observed score. The two RT populations can also differ in whether viewer purchases are verified, especially for recent releases. The 2020 file identifies the published audience score without consistently identifying that distinction. No claim about individual viewers follows from these aggregates.

[Source checksums](input_sha256.txt) cover all analytical inputs. To refresh the compact extracts from the upstream downloads, see [collection](../collection/README.md).
