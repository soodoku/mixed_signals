# Mixed Signals

The analysis covers **54,752 published film scores for 13,934 distinct films** drawn from Wikipedia’s annual lists of American films (1950 to 2020). The collection starts with 16,319 archived Google search results. We matched titles and years to IMDb film IDs and used an October 2020 Rotten Tomatoes snapshot to distinguish audience approval from critic approval. A December 2020 Letterboxd file supplies dated audience averages for 2,569 films. The Rotten Tomatoes snapshot also supplies James Berardinelli’s four-star ReelViews ratings for 3,545 films. Each count below is the number of films with a score from that source.

| Most widely covered sources | Films with a score |
|---|---:|
| IMDb users | 13,933 |
| Google users | 11,341 |
| Rotten Tomatoes critics | 7,379 |
| Rotten Tomatoes audience | 7,377 |
| Letterboxd | 5,129 |
| Metacritic critics | 3,689 |
| ReelViews (James Berardinelli) | 3,545 |

The analysis uses 20 score types in all, counting the two Rotten Tomatoes scores separately. The main comparison uses IMDb users, Metacritic critics and both Rotten Tomatoes scores. Adding Google approval leaves 3,110 films with all five scores. Requiring Letterboxd too leaves 1,016. [Coverage for every source](tabs/source_coverage.csv) · [Download scores with their dates](https://raw.githubusercontent.com/soodoku/mixed_signals/master/data/derived/dated_scores.csv) · [Collection and matching rules](data/README.md)

**Which scores barely move together?** These are the three lowest Pearson correlations among source pairs that cover at least 500 of the same films. A correlation near zero means that knowing one score tells you little about the other in a straight-line comparison across films.

| Scores compared | Shared films | Correlation |
|---|---:|---:|
| Rotten Tomatoes critics and Vudu | 707 | 0.09 |
| Google users and ReelViews (James Berardinelli) | 3,522 | 0.17 |
| Metacritic critics and Google users | 3,628 | 0.17 |

Google’s approval score also has weak correlations with critics when we hold the films fixed. On the same 3,110 films, its “liked this movie” percentage correlates at 0.18 with Metacritic and 0.23 with Rotten Tomatoes critics. Across the 3,148 films with both critic scores and both audience scores, the two critic scores correlate at 0.90, the two audience scores at 0.86, and critic–audience pairs range from 0.65 to 0.77. Across all 41 pairs with at least 100 shared films and varying scores, the median is 0.48. [Same-film comparisons](tabs/common_films.csv) · [Every pair and its overlap](tabs/platform_pairs.csv)

**Do four scores beat IMDb alone?** MovieLens supplies a separate test with 924,814 later user ratings for 1,276 of the four-score films. An equal blend of all four scores missed the MovieLens average by 0.159 stars per film. IMDb alone missed by 0.117. [Two-page paper](ms/main.pdf) · [Film-level predictions](tabs/movielens_film_predictions.csv)

**Which audiences are worth averaging?** On the 619 films with December 2020 Letterboxd scores, Google approval, all four original scores and at least 100 later MovieLens votes, Letterboxd alone misses by 0.105 stars, IMDb by 0.119, and Google by 0.287. An equal blend of IMDb and Letterboxd misses by **0.093 stars**. We give the two sources equal weight after putting them on a common scale using the training films. Learning their weights gives an average miss of 0.093. [Errors on identical films](tabs/audience_predictions.csv) · [Film-level predictions](tabs/audience_film_predictions.csv)

The Google panels were archived by March 3, 2021. The Rotten Tomatoes snapshot is dated October 31, 2020. Neither archive gives a capture day for each title. MovieLens records when each vote was cast. [How to read score dates](data/README.md#score-dates)

## Does Google do better at predicting how many viewers liked a film?

For *G-Force* (2009), Google’s archived panel says 83% liked the movie. A model using that score predicted 3.35 MovieLens stars. The later audience gave it 2.02. Across 1,269 films, Google also had larger errors than IMDb when we asked how many MovieLens users gave a film at least three, three and a half, or four stars.

| MovieLens vote counted as approval | Average miss using Google (percentage points) | Average miss using IMDb (percentage points) |
|---|---:|---:|
| 3 stars | 9.59 | 4.81 |
| 3.5 stars | 13.22 | 5.38 |
| 4 stars | 13.00 | 5.48 |

We read the title, year, IMDb link, approval label and percentage from the archived HTML. They agree with the analysis for 1,252 films, including the 20 largest prediction misses and 20 randomly selected from the middle half. Restricting the test to those 1,252 films gives Google an average miss of 0.297 stars. The archive gives no Google voter counts or definition mapping a thumbs-up to stars. [Film and panel audit](tabs/google_panel_audit.csv) · [Errors at each threshold](tabs/audience_predictions.csv)

## How closely does one critic agree with Google users?

Google’s archived panels list both ReelViews and Metacritic for only 3 films. Using Berardinelli’s four-star reviews from the October 2020 snapshot brings **1,558 films** into the comparison with Metacritic. On the 1,549 films with all three measures, Berardinelli’s stars correlate at **0.21 with Google approval** and **0.71 with Metacritic**. Metacritic includes ReelViews among its publications, so the critic comparison can include Berardinelli on both sides. [Metacritic’s ReelViews listing](https://www.metacritic.com/publication/reelviews/) · [Film scores and dates](data/derived/reelviews_reviews.csv) · [Matching and date rules](data/README.md#reelviews)

## When do two audiences disagree?

Which 2019 movie got the better audience rating, *Cats* or *Uncut Gems*? On Rotten Tomatoes, *Cats* won by a point. On IMDb, *Uncut Gems* won by 4.6 points out of ten. Rotten Tomatoes audiences gave *Justin Bieber: Never Say Never* and *Tinker Tailor Soldier Spy* identical approval scores. On IMDb, the two films were 5.5 points apart.

| Film | IMDb users (out of 10) | Rotten Tomatoes audience approval | Rotten Tomatoes critic approval | Metacritic critics (out of 100) |
|---|---:|---:|---:|---:|
| *Cats* (2019) | 2.8 | 53% | 20% | 32 |
| *Uncut Gems* (2019) | 7.4 | 52% | 92% | 91 |
| *Justin Bieber: Never Say Never* (2011) | 1.6 | 65% | 65% | 52 |
| *Tinker Tailor Soldier Spy* (2011) | 7.1 | 65% | 83% | 85 |

## Where does the average hide a split?

Audiences put *I Am Sam* near the 90th percentile. Critics put it near the 15th. Average those ranks and the film looks ordinary. *The Souvenir* lands near the middle by the opposite route.

![The largest splits in both directions. Audiences favored I Am Sam and critics favored The Souvenir. IMDb users favored Uncut Gems and Rotten Tomatoes audiences favored Valley Girl.](figs/divided_films.png)

We rank films within each source, then average the two audience ranks and the two critic ranks separately. For 883 films (28%), the groups place the same film at least 20 percentile points apart. The lower panel compares the audiences directly. Its *Valley Girl* is the 2020 remake. And while just 52% of Rotten Tomatoes audience ratings for *Uncut Gems* were positive, 1,206 of the 1,573 later MovieLens raters gave it at least 3.5 stars. [Scores, ranks and rating counts](tabs/film_disagreements.csv)

## How many films account for half the disagreement?

A 20-point rank gap counts the same whichever group liked the film more. Sort the films from the widest gap to the narrowest and add up those distances.

| Whose rankings differ? | Share of total distance in the most divided 10% | Films needed to account for half |
|---|---:|---:|
| Audiences and critics | 28.4% | 687 of 3,148 |
| IMDb users and Rotten Tomatoes audiences | 33.9% | 579 of 3,148 |

The answer changes if a 20-point gap counts four times as much as a 10-point gap. With gaps squared, the most divided tenth accounts for 49.0% of the disagreement between critics and audiences and 61.9% between the two audiences. [Top 1%, 5% and 10%](tabs/gap_concentration.csv)

Do the same titles divide people elsewhere? Of the 315 films with the largest gaps between IMDb users and Metacritic critics, 302 split Rotten Tomatoes audiences and critics in the same direction. Only 141 made Rotten Tomatoes’ own most-divided tenth. [Cross-source comparison](tabs/disagreement_across_sources.csv)

## Who likes a musical?

IMDb users ranked mysteries 6.5 percentile points higher, on average, than Rotten Tomatoes audiences did. Musicals went the other way by 8.0 points. Each dot below is one film. The dots form stacks four percentile points wide. Zero marks agreement on where a film ranks.

![Audience rank differences for musicals and mysteries. Stomp the Yard lies far toward Rotten Tomatoes. Shutter Island lies toward IMDb.](figs/audience_gaps_by_genre.png)

Remove the tenth of all films with the largest audience splits. The musical gap shrinks from 8.0 to 1.4 points. The mystery gap moves from 6.5 to 5.2. Critics rank the 314 horror films 7.0 points higher than audiences do. Audiences rank the 79 sports films 8.0 points higher than critics do. All four genre differences point the same way in each half of the sample and among pre-2019 films with at least 10 critic reviews and 100 audience ratings on Rotten Tomatoes. A film can carry several genre tags. [Genre results and sample restrictions](tabs/metadata_groups.csv) · [Results after dropping extremes](tabs/trimmed_disagreement.csv)

Principal component analysis puts these differences in perspective. Once we give each published score the same spread, a nearly equal average captures 83% of their total variation. A second component separates critics from audiences (11%). The third gives its largest opposing weights to the two audiences (3.5%). Its most extreme film is the Justin Bieber concert documentary in the opening table. The top tenth of films by distance from the center of each component accounts for 47.6% of the second component’s variance and 57.9% of the third’s. [Component weights](tabs/components.csv) · [Scores for each film](tabs/film_components.csv)

## Does averaging help predict another audience’s verdict?

MovieLens users cast 924,814 later ratings across 1,276 films with at least 100 ratings apiece. We predicted each film’s mean star rating using conversions learned on other films. For an equal blend, we first put each score on a common scale. Every method predicted the same films, and each film counted once.

| Published scores used | Average miss (MovieLens stars) |
|---|---:|
| One score chosen at random | 0.185 |
| All four, weighted equally | 0.159 |
| Two audience scores, weighted equally | 0.136 |
| IMDb alone | 0.117 |
| All four, weights learned on other films | 0.117 |

Averaging beats picking a score at random. IMDb alone does better still, especially for the 342 films where audiences and critics rank the film at least 20 points apart. There the equal blend misses by 0.197 stars and IMDb by 0.128. IMDb also comes closer when predicting the share of MovieLens users giving at least 3.5 stars. Its average miss is 5.4 percentage points, against 6.5 for the equal blend. [Film predictions](tabs/movielens_film_predictions.csv) · [Results for other rating-count thresholds](tabs/movielens_predictions.csv)

Does a fifth opinion help? For the 962 films that also have a ReelViews review, adding Berardinelli’s stars to the equal blend changes its average miss from 0.167 to 0.174 stars. With weights learned on other films, the corresponding errors are 0.120 and 0.121. IMDb alone misses by 0.121 stars on these same films. [Prediction errors](tabs/movielens_reelviews_predictions.csv) · [Predictions for each film](tabs/movielens_reelviews_film_predictions.csv)

The weights matter when the target changes. We covered up each published score in turn. In all four cases the other score from the same group of raters came closer than an equal blend of the three remaining scores. Learning the three weights on other films improved on both. [Results for each target](tabs/held_out_sources.csv)

## Data and reproduction

The sample starts with Wikipedia’s annual lists of American films from 1950 through 2020. We matched 13,934 distinct films to IMDb identifiers. The 3,148 with all four scores enter the comparison. A Google archive deposited in March 2021 supplies the IMDb and Metacritic scores. An October 2020 Rotten Tomatoes collection identifies which approval percentage belongs to critics and which to audiences. The later votes come from MovieLens 32M, April 2021 through October 2023. [Data sources and matching rules](data/README.md) · [GroupLens MovieLens 32M](https://grouplens.org/datasets/movielens/32m/)

For readers choosing between two movies, IMDb and Rotten Tomatoes audiences rank the pair in opposite order 12.1% of the time when neither score is tied. Compare IMDb users with Rotten Tomatoes critics and that rises to 19.2%. [Rank reversals](tabs/common_films.csv) · [Other platforms with at least 100 shared films](tabs/platform_pairs.csv)

With Python 3.13 or 3.14, XeLaTeX and latexmk installed, run

```sh
make restore
make check
```

The [analysis scripts](scripts) rebuild the data, exhibits, README and paper from the committed inputs. [Collection scripts and source downloads](collection/README.md) · [Project text license](https://creativecommons.org/licenses/by/2.0/) · [MovieLens terms](data/raw/movielens_terms.txt)

To download the frozen review source, verify its checksum and rebuild the data, results and paper, run `make refresh-reelviews`. An existing download can be supplied with `make refresh-reelviews REELVIEWS_ARCHIVE=/path/to/rt.zip`.
