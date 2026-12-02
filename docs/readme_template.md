# Mixed Signals

A single movie can draw thousands of audience ratings on each of several sites. By the end of 2020, *Groundhog Day* had {{groundLetterVotes}} ratings on Letterboxd and {{groundRTVotes}} audience ratings on Rotten Tomatoes. With that many opinions, you might expect sites to agree on which films are good. We have **{{scoreCount}} published scores for {{films}} films**, plus later, individually dated MovieLens votes. [Data, dates and coverage](#data-dates-and-coverage) · [Research paper](ms/main.pdf)

On the same **{{matchedSix}} films** with two critic scores and four audience scores:

- **Do critics and audiences agree?** Metacritic critics correlate at **{{letterMeta}} with Letterboxd** and **{{googleMetaSix}} with Google users**.
- **Do audiences agree with one another?** Letterboxd correlates at **{{letterIMDb}} with IMDb** and **{{letterGoogle}} with Google**. Letterboxd agrees more closely with Metacritic critics than with Google users.
- **Taste persists.** MovieLens viewers with a stronger earlier preference for action rated the same action films about half a star higher in later voting. The two groups gave other films almost identical average ratings.
- **Averaging helps when the sources complement each other.** On {{audienceFilms}} films, an equal blend of IMDb and Letterboxd misses the later MovieLens average by **{{blendStars}} stars**, compared with {{letterStars}} for Letterboxd and {{imdbStars}} for IMDb. On the broader {{mlfilms}}-film test, blending two critic scores with two audience scores misses by {{equal}} stars. IMDb alone misses by {{imdb}}.
- **Ratings agree much more closely within MovieLens.** For each of {{googleFilms}} films, we draw two groups of 50 from the MovieLens viewers who rated it. Across films, the two groups’ approval percentages correlate at **{{randomR}}**. The same first panel and Google approval correlate at **{{googlePanelR}}**.

## Why expect sites to agree?

On Rotten Tomatoes, audiences put *Cats* a point ahead of *Uncut Gems*. On IMDb, *Uncut Gems* won by more than four points out of ten. Looking up a movie and finding verdicts like these prompted the study. If sites ask the same question and draw voters from the same audience for each film, their averages should converge as the votes accumulate. If the sites attract people with different tastes, each average can become more precise while the two audiences still disagree. And a site that asks whether you liked a film can get a different ordering from one that asks how much you liked it.

Two earlier studies give a sense of what to expect. For 500 films that averaged more than 100,000 ratings apiece on both Netflix and IMDb, the sites’ audience scores correlated at 0.60. Another study held the critics and the films fixed. Rotten Tomatoes critics correlated at 0.79 with IMDb users and 0.37 with Amazon users. We can go a step further with MovieLens because it records how each viewer rated each film. [Baugher and Ramos (2017)](https://digitalcommons.kennesaw.edu/amj/vol5/iss3/9/) · [Schoenmueller, Netzer and Stahl (2020)](https://doi.org/10.1177/0022243720941832)

## How much do critics and audiences agree?

These {{matchedSix}} films have December 2020 Letterboxd ratings, historical scores from IMDb, Google and Metacritic, and both Rotten Tomatoes scores. Each entry is a correlation across films. Read down a column to see what changes when the critic source stays fixed and the audience changes. The two critic sources themselves correlate at {{criticsTogether}}.

| Audience | Metacritic critics | Rotten Tomatoes critics |
|---|---:|---:|
{{critic_audience_rows}}

## How much do audiences agree with each other?

All six pairings of the four audiences use those same films. RT means Rotten Tomatoes.

| Audience pair | Correlation |
|---|---:|
{{audience_pair_rows}}

Dropping the requirement for a dated Letterboxd score leaves {{fiveFilms}} films. IMDb and Rotten Tomatoes audiences still correlate at {{fiveAudiences}} and the two critic sources at {{fiveCritics}}. On all {{wideFilms}} films that Google and Metacritic share, their correlation is just {{wideGoogleMeta}}. [All comparisons on the six-score sample](tabs/six_score_agreement.csv) · [Comparisons using each pair’s full overlap](tabs/platform_pairs.csv)

## How much agreement would two random audiences produce?

Take one film. Draw 50 people at random from the MovieLens users who rated it after March 2021, then draw 50 others from the voters who remain. For each group, count the share giving the film at least 3½ stars. Repeat for all {{googleFilms}} films and correlate the two sets of percentages. Now keep the first group and compare it with Google’s published “liked this movie” percentage for exactly the same films.

![Correlation rises with the number of MovieLens voters per film. At 50 voters the two random panels agree much more closely than Google and one random panel.](figs/random_panel_agreement.png)

MovieLens records an anonymous viewer ID, a film ID, a star rating and a timestamp for each vote. The simulation uses each film’s counts of approving votes (3½ stars or higher) and all other votes. Sampling from those counts without replacement gives exactly the same distribution as drawing individual votes. Each point is the median of 1,000 draws. The bands contain the middle 95% of those draws with the films held fixed. Using every available MovieLens vote gives a Google–MovieLens correlation of {{allVoteR}}. Google supplies no voter counts. The experiment shows how repeatable approval is within the observed MovieLens audience. It cannot tell us how many people voted at Google or what either audience would have thought of films they chose to skip. [Simulation results](tabs/random_panel_agreement.csv)

How much does sampling error weaken the correlation with Google? Using all available MovieLens votes on these films, the median film’s standard error is {{medianStarSE}} stars for its mean and {{medianApprovalSE}} percentage points for its approval rate. Correcting for that sampling error moves the Google–MovieLens approval correlation from **{{rawApprovalR}} to {{correctedApprovalR}}**. This leaves uncertainty in Google’s scores unresolved. [Standard errors by film](tabs/movielens_precision.csv)

<details>
<summary>How the correction works</summary>

Treat each film’s voters as independent draws from the MovieLens audience that rates that film. Divide the sample standard deviation of their votes by the square root of the vote count to get the standard error. For approval, score each vote as one or zero. Give each film equal weight. Subtract the average squared standard error from the across-film variance in approval. The fraction of variance remaining is the estimated reliability ({{approvalReliability}}%). Divide the observed correlation by the square root of that fraction. This estimates agreement between underlying MovieLens approval and the published Google score, assuming MovieLens sampling errors are uncorrelated across films and with underlying approval and Google’s scores. Shared reviewers or coordinated voting could violate these assumptions. [Spearman’s correction for attenuation](https://doi.org/10.2307/1412159)

</details>

## What accounts for the divergence?

**How the question is asked.** Google reports a thumbs-up percentage. Metacritic summarizes critic scores. Holding both the voters and their films fixed on MovieLens, a film’s mean stars and its share of votes of at least 3½ stars correlate at {{sameVoteR}}. Holding the {{googleFilms}} films fixed across sites, Metacritic correlates at {{mlCritic}} with MovieLens approval, {{rtCritic}} with Rotten Tomatoes audience approval, and {{gCritic}} with Google approval. A percentage can track a critic score quite closely. [Same-film comparisons](tabs/same_film_agreement.csv) · [Rotten Tomatoes’ definition of approval](https://www.rottentomatoes.com/about)

**Which films audiences favor.** We ranked the {{googleFilms}} films separately on Google and Metacritic, then subtracted each film’s Metacritic rank from its Google rank. Google put action films {{actionRank}} percentile points higher on average and dramas {{dramaRank}} points lower. We used the available genre tags and release decade to predict that gap for films left out of the fit. This reduced squared prediction error by {{genreExplained}}% relative to predicting the average gap. Films within the same categories still diverge. [Gaps by genre](tabs/google_critic_genres.csv) · [Predicted and observed gaps by film](tabs/google_critic_rank_gaps.csv)

**How much viewers differ.** Pick one of the {{googleFilms}} films at random, then two distinct MovieLens users who rated it. Their ratings differ by at least two full stars {{farVotes}}% of the time. To test for a persistent preference, we used votes cast before April 2021 to identify viewers who especially liked or disliked action films relative to how others scored those same titles. We compared the upper and lower quarters of that preference on later votes, requiring ten ratings per group per film. Subtracting the lower group’s rating from the upper group’s gave an average gap of **{{actionLaterGap}} stars on {{actionLaterCount}} action films** and **{{otherLaterGap}} on {{otherLaterCount}} other films**. This identifies a taste difference within MovieLens. The Google panels contain neither viewing histories nor measures of film expertise, so they cannot establish who produced the cross-site difference. [Within-film rating differences](tabs/within_film_disagreement.csv) · [Earlier tastes and later ratings](tabs/later_taste_gaps.csv) · [Methods](data/README.md#random-panels-and-viewer-tastes)

![Later differences in star ratings between viewers with stronger and weaker earlier preferences for action, shown separately for action films and other films.](figs/later_taste_gaps.png)

For *Mission: Impossible* (1996), the two groups later gave 4.05 and 2.99 stars. For *Groundhog Day* (1993), both gave 3.65 stars. Each bar shows the percentage of films in a quarter-star interval. Both groups rated every film shown.

**Do frequent raters agree more with critics?** On {{activityFilms}} films, we drew ten later MovieLens voters per film from each of two groups. Those who had logged at least 200 earlier ratings correlated at {{manyRatingsR}} with Metacritic. Those with 1–20 earlier ratings correlated at {{fewRatingsR}}. Logging many ratings was a poor guide to being more critic-like in this comparison. [Activity and agreement](tabs/viewer_activity_agreement.csv)

**Could the low correlation be a bad match?** For *G-Force* (2009), the archived Google panel really says 83% liked it. That score predicted 3.35 MovieLens stars and later viewers gave it 2.02. The saved HTML confirms the score, title, year and IMDb link for {{verifiedFilms}} of {{googleFilms}} films, including the 20 largest misses. Among those confirmed matches, Google correlates at {{verifiedCriticR}} with Metacritic and {{verifiedMovieLensR}} with MovieLens approval. Its average prediction misses by {{verifiedError}} stars. Google also trails IMDb when the target is the share of MovieLens viewers awarding at least 3, 3½ or 4 stars. [Original panel checks](tabs/google_panel_audit.csv) · [Approval-threshold results](tabs/audience_predictions.csv)

## Which scores are worth averaging?

The {{audienceFilms}} films below have Google approval, December 2020 Letterboxd ratings, all four core scores and at least 100 later MovieLens votes. We predict each film’s later average using conversions learned on other films. For the equal blend, we put the two sources on a common scale before averaging.

| Published score | Average miss in MovieLens stars |
|---|---:|
| Google | {{googleStars}} |
| IMDb | {{imdbStars}} |
| Letterboxd | {{letterStars}} |
| IMDb and Letterboxd, weighted equally | **{{blendStars}}** |
| IMDb and Letterboxd, fitted weights | {{fitStars}} |

[Errors on the same films](tabs/audience_predictions.csv) · [Film-level predictions](tabs/audience_film_predictions.csv)

## Data, dates and coverage

The film list starts with Wikipedia’s annual lists of American films from 1950 through 2020. We matched titles and years in {{rows}} archived Google search results to IMDb identifiers. The analysis covers {{scoreTypes}} score types, counting Rotten Tomatoes audience and critic approval separately. March 3, 2021 is the deposit date for the Google panels. October 31, 2020 is the Rotten Tomatoes snapshot date. The Letterboxd file was committed on December 22, 2020. Those are bounds or snapshot dates. MovieLens records the day of each vote. Its {{votes}} votes in the four-source prediction test span April 2021 through October 2023.

| Most widely covered sources | Films with a score |
|---|---:|
{{majorSources}}

The main comparison uses IMDb users, Metacritic critics and both Rotten Tomatoes scores. Adding Google approval leaves {{fiveFilms}} films with all five scores. Requiring Letterboxd as well leaves {{sixFilms}}. [Coverage for every source](tabs/source_coverage.csv) · [Download scores with their dates](https://raw.githubusercontent.com/soodoku/mixed_signals/master/data/derived/dated_scores.csv) · [Collection and matching rules](data/README.md)

The platform comparisons give priority to the {{nativeLetterFilms}} matched December Letterboxd scores, using panel scores for additional titles. The Letterboxd prediction test uses the December file alone. ReelViews contributes one critic’s four-star ratings for {{reviews}} films. Each pairwise correlation requires at least 100 shared films with varying scores. The low-correlation examples below use at least 500.

| Scores compared | Shared films | Correlation |
|---|---:|---:|
{{lowPairs}}

Google’s approval score also has weak correlations with critics when we hold the films fixed. On the same {{fiveFilms}} films, its “liked this movie” percentage correlates at {{fiveGoogleMeta}} with Metacritic and {{fiveGoogleRT}} with Rotten Tomatoes critics. Across the {{common}} films with both critic scores and both audience scores, the two critic scores correlate at {{criticsr}}, the two audience scores at {{audr}}, and critic–audience pairs range from {{lowcross}} to {{highcross}}. Across all {{goodpairs}} pairs with at least 100 shared films and varying scores, the median is {{medianPair}}. [Same-film comparisons](tabs/common_films.csv) · [Every pair and its overlap](tabs/platform_pairs.csv)

## Further results

<details>
<summary>Films, genres, critics and audiences that disagree</summary>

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

</details>

<details>
<summary>Other tests of averaging and prediction</summary>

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

</details>

## Reproduce the study

With Python 3.13 or 3.14, XeLaTeX and latexmk installed, run

```sh
make restore
make check
```

The [analysis scripts](scripts) rebuild the data, exhibits, README and paper from the committed inputs. [Collection scripts and source downloads](collection/README.md) · [Project text license](https://creativecommons.org/licenses/by/2.0/) · [MovieLens terms](data/raw/movielens_terms.txt)

To refresh the December Letterboxd extract and rebuild, run `make refresh-letterboxd`. To download the frozen ReelViews source, verify its checksum and rebuild the data, results and paper, run `make refresh-reelviews`. An existing download can be supplied with `make refresh-reelviews REELVIEWS_ARCHIVE=/path/to/rt.zip`.
