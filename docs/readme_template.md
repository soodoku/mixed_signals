# Mixed Signals

The analysis covers **{{scoreCount}} published film scores for {{films}} distinct films** drawn from Wikipedia’s annual lists of American films (1950 to 2020). The collection starts with {{rows}} archived Google search results. We matched titles and years to IMDb film IDs and used an October 2020 Rotten Tomatoes snapshot to distinguish audience approval from critic approval. A December 2020 Letterboxd file supplies dated audience averages for {{nativeLetterFilms}} films. The Rotten Tomatoes snapshot also supplies James Berardinelli’s four-star ReelViews ratings for {{reviews}} films. Each count below is the number of films with a score from that source.

| Most widely covered sources | Films with a score |
|---|---:|
{{majorSources}}

The analysis uses {{scoreTypes}} score types in all, counting the two Rotten Tomatoes scores separately. The main comparison uses IMDb users, Metacritic critics and both Rotten Tomatoes scores. Adding Google approval leaves {{fiveFilms}} films with all five scores. Requiring Letterboxd too leaves {{sixFilms}}. [Coverage for every source](tabs/source_coverage.csv) · [Download scores with their dates](https://raw.githubusercontent.com/soodoku/mixed_signals/master/data/derived/dated_scores.csv) · [Collection and matching rules](data/README.md)

**Which scores barely move together?** These are the three lowest Pearson correlations among source pairs that cover at least 500 of the same films. A correlation near zero means that knowing one score tells you little about the other in a straight-line comparison across films.

| Scores compared | Shared films | Correlation |
|---|---:|---:|
{{lowPairs}}

Google’s approval score also has weak correlations with critics when we hold the films fixed. On the same {{fiveFilms}} films, its “liked this movie” percentage correlates at {{fiveGoogleMeta}} with Metacritic and {{fiveGoogleRT}} with Rotten Tomatoes critics. Across the {{common}} films with both critic scores and both audience scores, the two critic scores correlate at {{criticsr}}, the two audience scores at {{audr}}, and critic–audience pairs range from {{lowcross}} to {{highcross}}. Across all {{goodpairs}} pairs with at least 100 shared films and varying scores, the median is {{medianPair}}. [Same-film comparisons](tabs/common_films.csv) · [Every pair and its overlap](tabs/platform_pairs.csv)

**Do four scores beat IMDb alone?** MovieLens supplies a separate test with {{votes}} later user ratings for {{mlfilms}} of the four-score films. An equal blend of all four scores missed the MovieLens average by {{equal}} stars per film. IMDb alone missed by {{imdb}}. [Two-page paper](ms/main.pdf) · [Film-level predictions](tabs/movielens_film_predictions.csv)

**Which audiences are worth averaging?** On the {{audienceFilms}} films with December 2020 Letterboxd scores, Google approval, all four original scores and at least 100 later MovieLens votes, Letterboxd alone misses by {{letterStars}} stars, IMDb by {{imdbStars}}, and Google by {{googleStars}}. An equal blend of IMDb and Letterboxd misses by **{{blendStars}} stars**. We give the two sources equal weight after putting them on a common scale using the training films. Learning their weights gives an average miss of {{fitStars}}. [Errors on identical films](tabs/audience_predictions.csv) · [Film-level predictions](tabs/audience_film_predictions.csv)

The Google panels were archived by March 3, 2021. The Rotten Tomatoes snapshot is dated October 31, 2020. Neither archive gives a capture day for each title. MovieLens records when each vote was cast. [How to read score dates](data/README.md#score-dates)

## Does Google do better at predicting how many viewers liked a film?

For *G-Force* (2009), Google’s archived panel says 83% liked the movie. A model using that score predicted 3.35 MovieLens stars. The later audience gave it 2.02. Across {{googleFilms}} films, Google also had larger errors than IMDb when we asked how many MovieLens users gave a film at least three, three and a half, or four stars.

| MovieLens vote counted as approval | Average miss using Google (percentage points) | Average miss using IMDb (percentage points) |
|---|---:|---:|
{{thresholdRows}}

We read the title, year, IMDb link, approval label and percentage from the archived HTML. They agree with the analysis for {{verifiedFilms}} films, including the 20 largest prediction misses and 20 randomly selected from the middle half. Restricting the test to those {{verifiedFilms}} films gives Google an average miss of {{verifiedError}} stars. The archive gives no Google voter counts or definition mapping a thumbs-up to stars. [Film and panel audit](tabs/google_panel_audit.csv) · [Errors at each threshold](tabs/audience_predictions.csv)

## How closely does one critic agree with Google users?

Google’s archived panels list both ReelViews and Metacritic for only {{thin}} films. Using Berardinelli’s four-star reviews from the October 2020 snapshot brings **{{reviewMeta}} films** into the comparison with Metacritic. On the {{reviewThree}} films with all three measures, Berardinelli’s stars correlate at **{{reviewGoogleR}} with Google approval** and **{{reviewMetaR}} with Metacritic**. Metacritic includes ReelViews among its publications, so the critic comparison can include Berardinelli on both sides. [Metacritic’s ReelViews listing](https://www.metacritic.com/publication/reelviews/) · [Film scores and dates](data/derived/reelviews_reviews.csv) · [Matching and date rules](data/README.md#reelviews)

## When do two audiences disagree?

Which 2019 movie got the better audience rating, *Cats* or *Uncut Gems*? On Rotten Tomatoes, *Cats* won by a point. On IMDb, *Uncut Gems* won by 4.6 points out of ten. Rotten Tomatoes audiences gave *Justin Bieber: Never Say Never* and *Tinker Tailor Soldier Spy* identical approval scores. On IMDb, the two films were 5.5 points apart.

| Film | IMDb users (out of 10) | Rotten Tomatoes audience approval | Rotten Tomatoes critic approval | Metacritic critics (out of 100) |
|---|---:|---:|---:|---:|
{{filmRows}}

## Where does the average hide a split?

Audiences put *I Am Sam* near the 90th percentile. Critics put it near the 15th. Average those ranks and the film looks ordinary. *The Souvenir* lands near the middle by the opposite route.

![The largest splits in both directions. Audiences favored I Am Sam and critics favored The Souvenir. IMDb users favored Uncut Gems and Rotten Tomatoes audiences favored Valley Girl.](figs/divided_films.png)

We rank films within each source, then average the two audience ranks and the two critic ranks separately. For {{gapcount}} films ({{gappct}}%), the groups place the same film at least 20 percentile points apart. The lower panel compares the audiences directly. Its *Valley Girl* is the 2020 remake. And while just 52% of Rotten Tomatoes audience ratings for *Uncut Gems* were positive, 1,206 of the 1,573 later MovieLens raters gave it at least 3.5 stars. [Scores, ranks and rating counts](tabs/film_disagreements.csv)

## How many films account for half the disagreement?

A 20-point rank gap counts the same whichever group liked the film more. Sort the films from the widest gap to the narrowest and add up those distances.

| Whose rankings differ? | Share of total distance in the most divided 10% | Films needed to account for half |
|---|---:|---:|
| Audiences and critics | {{criticTopShare}}% | {{criticHalfCount}} of {{common}} |
| IMDb users and Rotten Tomatoes audiences | {{audienceTopShare}}% | {{audienceHalfCount}} of {{common}} |

The answer changes if a 20-point gap counts four times as much as a 10-point gap. With gaps squared, the most divided tenth accounts for {{criticSquaredShare}}% of the disagreement between critics and audiences and {{audienceSquaredShare}}% between the two audiences. [Top 1%, 5% and 10%](tabs/gap_concentration.csv)

Do the same titles divide people elsewhere? Of the {{selectedCount}} films with the largest gaps between IMDb users and Metacritic critics, {{sameDirection}} split Rotten Tomatoes audiences and critics in the same direction. Only {{alsoExtreme}} made Rotten Tomatoes’ own most-divided tenth. [Cross-source comparison](tabs/disagreement_across_sources.csv)

## Who likes a musical?

IMDb users ranked mysteries {{mysterygap}} percentile points higher, on average, than Rotten Tomatoes audiences did. Musicals went the other way by {{musicalgap}} points. Each dot below is one film. The dots form stacks four percentile points wide. Zero marks agreement on where a film ranks.

![Audience rank differences for musicals and mysteries. Stomp the Yard lies far toward Rotten Tomatoes. Shutter Island lies toward IMDb.](figs/audience_gaps_by_genre.png)

Remove the tenth of all films with the largest audience splits. The musical gap shrinks from {{musicalgap}} to {{musicalTrim}} points. The mystery gap moves from {{mysterygap}} to {{mysteryTrim}}. Critics rank the {{horrorfilms}} horror films {{horrorgap}} points higher than audiences do. Audiences rank the {{sportfilms}} sports films {{sportgap}} points higher than critics do. All four genre differences point the same way in each half of the sample and among pre-2019 films with at least 10 critic reviews and 100 audience ratings on Rotten Tomatoes. A film can carry several genre tags. [Genre results and sample restrictions](tabs/metadata_groups.csv) · [Results after dropping extremes](tabs/trimmed_disagreement.csv)

Principal component analysis puts these differences in perspective. Once we give each published score the same spread, a nearly equal average captures {{shared}}% of their total variation. A second component separates critics from audiences ({{divide}}%). The third gives its largest opposing weights to the two audiences ({{thirdshare}}%). Its most extreme film is the Justin Bieber concert documentary in the opening table. The top tenth of films by distance from the center of each component accounts for {{criticComponentTop}}% of the second component’s variance and {{audComponentTop}}% of the third’s. [Component weights](tabs/components.csv) · [Scores for each film](tabs/film_components.csv)

## Does averaging help predict another audience’s verdict?

MovieLens users cast {{votes}} later ratings across {{mlfilms}} films with at least 100 ratings apiece. We predicted each film’s mean star rating using conversions learned on other films. For an equal blend, we first put each score on a common scale. Every method predicted the same films, and each film counted once.

| Published scores used | Average miss (MovieLens stars) |
|---|---:|
| One score chosen at random | {{randomsite}} |
| All four, weighted equally | {{equal}} |
| Two audience scores, weighted equally | {{audblend}} |
| IMDb alone | {{imdb}} |
| All four, weights learned on other films | {{fitted}} |

Averaging beats picking a score at random. IMDb alone does better still, especially for the {{splitfilms}} films where audiences and critics rank the film at least 20 points apart. There the equal blend misses by {{splitequal}} stars and IMDb by {{splitimdb}}. IMDb also comes closer when predicting the share of MovieLens users giving at least 3.5 stars. Its average miss is {{approvimdb}} percentage points, against {{approvequal}} for the equal blend. [Film predictions](tabs/movielens_film_predictions.csv) · [Results for other rating-count thresholds](tabs/movielens_predictions.csv)

Does a fifth opinion help? For the {{reviewPredictionFilms}} films that also have a ReelViews review, adding Berardinelli’s stars to the equal blend changes its average miss from {{reviewFour}} to {{reviewFive}} stars. With weights learned on other films, the corresponding errors are {{reviewFourFit}} and {{reviewFiveFit}}. IMDb alone misses by {{reviewIMDb}} stars on these same films. [Prediction errors](tabs/movielens_reelviews_predictions.csv) · [Predictions for each film](tabs/movielens_reelviews_film_predictions.csv)

The weights matter when the target changes. We covered up each published score in turn. In all four cases the other score from the same group of raters came closer than an equal blend of the three remaining scores. Learning the three weights on other films improved on both. [Results for each target](tabs/held_out_sources.csv)

## Data and reproduction

The sample starts with Wikipedia’s annual lists of American films from 1950 through 2020. We matched {{films}} distinct films to IMDb identifiers. The {{common}} with all four scores enter the comparison. A Google archive deposited in March 2021 supplies the IMDb and Metacritic scores. An October 2020 Rotten Tomatoes collection identifies which approval percentage belongs to critics and which to audiences. The later votes come from MovieLens 32M, April 2021 through October 2023. [Data sources and matching rules](data/README.md) · [GroupLens MovieLens 32M](https://grouplens.org/datasets/movielens/32m/)

For readers choosing between two movies, IMDb and Rotten Tomatoes audiences rank the pair in opposite order {{audrev}}% of the time when neither score is tied. Compare IMDb users with Rotten Tomatoes critics and that rises to {{crossrev}}%. [Rank reversals](tabs/common_films.csv) · [Other platforms with at least 100 shared films](tabs/platform_pairs.csv)

With Python 3.13 or 3.14, XeLaTeX and latexmk installed, run

```sh
make restore
make check
```

The [analysis scripts](scripts) rebuild the data, exhibits, README and paper from the committed inputs. [Collection scripts and source downloads](collection/README.md) · [Project text license](https://creativecommons.org/licenses/by/2.0/) · [MovieLens terms](data/raw/movielens_terms.txt)

To download the frozen review source, verify its checksum and rebuild the data, results and paper, run `make refresh-reelviews`. An existing download can be supplied with `make refresh-reelviews REELVIEWS_ARCHIVE=/path/to/rt.zip`.
