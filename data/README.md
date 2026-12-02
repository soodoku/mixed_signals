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

## Later audience ratings and predictions

[MovieLens 32M](https://grouplens.org/datasets/movielens/32m/) supplies half-star ratings from 0.5 to 5. The [compact extract](raw/movielens_2021_2023.csv) records the count of later ratings (`ratings`), their sum in stars (`star_sum`), and the count of ratings of at least 3.5 stars (`positive`). The window starts April 1, 2021 UTC and includes all subsequent timestamps in the release. The last UTC vote day in our extract is October 13, 2023. Each row represents a matched film with at least one rating in the window. The release’s IMDb crosswalk must identify one MovieLens film per IMDb ID. The main prediction sample additionally requires all four historical scores and at least 100 later votes. The MovieLens extract is distributed under the [GroupLens terms](raw/movielens_terms.txt). Cite F. Maxwell Harper and Joseph A. Konstan (2015), [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872).

The [film predictions](../tabs/movielens_film_predictions.csv) give the observed film average in `movielens_mean_stars`. Columns ending in `_prediction` give the held-out predictions in stars for each source or blend. The [summary](../tabs/movielens_predictions.csv) reports mean absolute error, root mean squared error and Spearman rank correlation. Errors for the approval outcome are in percentage points. Each error summary weights films equally. The [film disagreements](../tabs/film_disagreements.csv) rank films among the full four-source sample, averaging ties within each source. Positive audience-minus-critic differences mean audiences ranked the film higher. [Component coefficients](../tabs/components.csv) apply to scores standardized to unit variance.

## Film characteristics and the four components

[Film components](../tabs/film_components.csv) joins the four-score sample to the genre, runtime and maturity rating recorded in the Google archive. Each field must agree across nonmissing eligible records for a film. A blank indicates unavailable, conflicting or unrecognized metadata. Slash-separated genre tags retain the archive’s labels. A film contributes once to each tag it carries. Runtime is in minutes. The component scores have mean zero and standard deviation one across the four-score sample. High scores on the third component lean toward IMDb relative to the Rotten Tomatoes audience. On the fourth, the largest opposing weights are positive for Metacritic and negative for Rotten Tomatoes critics.

[Group comparisons](../tabs/metadata_groups.csv) cover tags, release decades, maturity ratings and runtime bands with at least 30 films in the full sample. Each film counts equally. Positive gaps mean the first named group ranked the film higher. For each half-sample and the restricted pre-2019 sample, the ranks are recalculated among all qualifying films before taking group means. The halves are assigned by IMDb identifier hash. Component directions and units stay fixed at their full-sample values. These exploratory splits check sensitivity to the films included. Genre, year and runtime can be associated with one another.

[Audience gaps by release date](../tabs/audience_gap_by_release_date.csv) use Rotten Tomatoes’ original release date and ranks among all films with four scores. May is reported separately because Rotten Tomatoes introduced verified audience ratings in May 2019. The snapshot does not consistently identify which ratings were verified. The composition of releases and the time available to accumulate ratings also differ across years. [Rotten Tomatoes’ description of verified ratings](https://editorial.rottentomatoes.com/article/introducing-verified-audience-score/)

## Concentration of disagreement

The [top shares](../tabs/gap_concentration.csv) use all four scores on the same films. Let a film’s gap be the difference between its audience and critic mean percentile ranks, or between its two audience percentile ranks. The signed gaps sum to zero because each source ranks the same films. We order films by absolute gap, then divide the sum of the largest gaps by the sum across all films. The squared measure applies the same calculation to squared gaps. For components 2 and 3, we order films by absolute component score. Each squared centered score contributes to that component’s full-sample variance. Each comparison selects its own extremes. Group sizes round up to a whole film, with exact ties ordered by IMDb ID. The half-total count is the smallest number of films whose cumulative share reaches 50%.

The [removal check](../tabs/trimmed_disagreement.csv) excludes the largest rank gaps across all films before averaging within genres. Ranks keep their full-sample reference so the changes reflect which films are left. The PCA columns give the component of the same ordinal number after restandardizing the four scores and refitting on the remaining films. Its weights can change. The [cross-source check](../tabs/disagreement_across_sources.csv) selects films by the IMDb–Metacritic gap and measures the Rotten Tomatoes audience–critic gap for those films, then reverses the roles. A source can share raters with another source. This check requires only that the four scores used for selecting and evaluating are distinct.

## Score dates

[Download the dated scores](derived/dated_scores.csv). One row identifies the film, source, measure, score, available vote count, reference date and what the date means. Filter `series` to `historical comparison` to reproduce the [source inventory](../tabs/source_coverage.csv). The unidentified Rotten Tomatoes percentages and the two live-page checks have their own series. The MovieLens mean and approval percentage summarize the same votes.

| Source | Meaning of the row’s reference date |
|---|---|
| Scores displayed in Google panels | March 3, 2021 is the publication date of the frozen archive and an upper bound on capture. The CSV records film release dates but has no per-panel capture date. [Dataverse release](https://doi.org/10.7910/DVN/9HDZFU) |
| Historical Rotten Tomatoes audience and critics | The collector dates the snapshot as of October 31, 2020 and describes a scrape spanning several days. The date applies to the snapshot. [Collector’s description](https://www.kaggle.com/datasets/stefanoleone992/rotten-tomatoes-movies-and-critic-reviews-dataset) |
| MovieLens | For each film, `first_vote_on` and `reference_date` give the first and last contributing vote days in UTC within the study window. Dates come from the individual timestamps in the [32M release](https://files.grouplens.org/datasets/movielens/ml-32m-README.html). |
| Live Rotten Tomatoes examples | The date is the day the scorecard was retrieved, as saved with the [original responses](raw/rt_scorecards.json). |

The historical sources differ in when their scores were recorded. For a new round of collection, select a common list of film IDs first and request each source in the same short window. Save the native film ID, source response, score label and units, rater group, rating count, UTC retrieval timestamp and any separately reported source update time. Keep unmatched IDs and missing scores to measure coverage. Report the overlap for every comparison and repeat it on a common set where coverage permits.

IMDb’s [daily ratings file](https://data.imdb.com/non-commercial-datasets/) gives a weighted audience score and vote count by IMDb ID. The [TMDB movie endpoint](https://developer.themoviedb.org/reference/movie-details) is another direct audience source. It requires an API key. MovieLens provides the crosswalk for these IDs and dated votes through October 2023 in its 32M release. For contemporaneous critic scores, check access to a dated feed before choosing a sample size. [Rotten Tomatoes feed requests](https://www.rottentomatoes.com/help_desk/licensing) · [Letterboxd API access](https://letterboxd.com/api-beta/access/)

## ReelViews

James Berardinelli rates films on a four-star scale. The October 31, 2020 Rotten Tomatoes snapshot includes 5,253 rows attributed to him at ReelViews. Collapsing identical film, score and date records leaves 4,684 film paths. Of these, 4,673 have an explicit score out of four. The remaining eleven have a missing score or another denominator. Of the four-star paths, 3,545 match a film with an accepted Rotten Tomatoes identity in this study. Each film contributes once. The remaining 1,128 paths lack an accepted match. [Source rows](raw/reelviews_2020.csv) · [Matched reviews](derived/reelviews_reviews.csv)

The reference date is the snapshot date. The matched file also preserves the date Rotten Tomatoes lists for the review. Some of those dates are placeholders or differ from the date the critic published his review. For *Cats*, Rotten Tomatoes records December 20, 2019 and 2.5/4. ReelViews displays December 19 and 2.5 stars. For *Uncut Gems*, the sites give December 14 and December 13 respectively, both with 3.5 stars. January 1, 2000 appears on 1,709 rows in the source extract. [Cats at ReelViews](https://www.reelviews.net/reelviews/cats) · [Uncut Gems at ReelViews](https://www.reelviews.net/reelviews/uncut-gems)

In the dated download, select `measure = reelviews_stars_4` for these scores. The Google panels display ReelViews on a five-point scale. Both versions are available for 382 films. For example, 120 films show 3/4 in the review snapshot and 4/5 in the panels. The platform comparisons use the four-star reviews. The five-point scores are available in `films.csv` and in the dated download under `series = archived panel score`. Metacritic and Rotten Tomatoes both carry Berardinelli’s reviews. His correlation with either critic aggregate can partly reflect his own contribution.

## Letterboxd

A December 22, 2020 commit freezes 7,771 Letterboxd film records. The collectors selected films by genre, including popular titles, and read the published average and rating count from each film page. The commit day is an upper bound on capture. MovieLens 32M links TMDB movie IDs to IMDb film IDs. We require a unique crosswalk in both directions, the same normalized primary or original title, and a release year within one year. Of 7,771 records, 2,569 pass. Another 5,190 lack a unique link to a film in our study, ten differ on title and two differ on year. The ledger includes every decision. [Collector’s code](https://github.com/sastaffo/LetterBoxd_Movie_Recommnder/tree/98a22666214bf0bbda51de881df070e4642b95c7/letterboxd_film_scraper) · [Frozen film records](raw/letterboxd_2020.csv) · [Match ledger](derived/letterboxd_matches.csv)

The source inventory and pairwise comparisons use one Letterboxd score per film. The December file supplies 2,569 scores and the Google panels supply 2,560 additional films. Both record stars out of five. For the 390 films in both, the comparison uses the December file, and the dated download preserves the panel observation as well. The specific Letterboxd prediction test uses only the December file. The crosswalk supplies identity information. Every predictor score predates the April 2021 start of the outcome window.

## Google approval and the later audience

Each row of the [HTML extract](raw/google_approval_evidence.csv) records the archived query, film title, subtitle, IMDb link identifier and text of the Google approval label. The extract covers eligible panels for the 1,276 four-score prediction films. We check the 1,269 films with a Google score against the independently parsed label, title, IMDb ID and year, allowing the same one-year difference as the film match. The [audit](../tabs/google_panel_audit.csv) preserves duplicate panels, missing evidence and the original displayed labels. A film enters the restricted prediction test if at least one panel verifies all four fields. For 17 films, including *Chinatown*, the saved HTML does not confirm the approval label. They remain in the full comparison.

The 20 largest misses are selected by absolute error in predicting later mean stars from Google alone. The comparison group samples 20 films with a fixed seed from the middle half of those errors. We also report the checks across the full sample. The MovieLens input records counts of votes at least 3, 3.5 and 4 stars in `at_least_3`, `positive` and `at_least_4`. Each threshold uses the same votes. The threshold tests predict the share of votes that qualify, allowing each score its own calibration on other films. Each error is measured in percentage points. [All estimates](../tabs/audience_predictions.csv) · [Predictions of mean stars for each film](../tabs/audience_film_predictions.csv)
