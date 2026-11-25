# Mixed Signals

*I Am Sam* (2001) and *The Souvenir* (2019) both look middling if you average their standing across four published movie scores. Audiences put *I Am Sam* near the top of the list and critics put it near the bottom. For *The Souvenir*, the verdicts run the other way. How often does a single score hide a split like this? And if you want to know what another audience will think, does averaging help?

[Read the paper](ms/main.pdf) · [Explore the films](tabs/film_disagreements.csv) · [See the predictions for each film](tabs/movielens_film_predictions.csv)

## What four scores agree on

Across {{common}} films, one weighted average explains {{shared}}% of the variation in the four scores. Give each score the same spread first, and the weights that capture the most variation are nearly equal. The next {{divide}}% follows a recognizable pattern. It distinguishes films that audiences rated unusually highly relative to critics and films that critics favored. [Principal component results](tabs/components.csv)

To see how large the split can get, rank the films within each source. Average the two audience ranks and the two critic ranks separately. For {{gapcount}} films ({{gappct}}%), the two groups place the same film at least 20 percentile points apart. The figure shows the largest gap in each direction, first between audiences and critics, then between the two audiences.

![I Am Sam and The Souvenir divide critics and audiences. Uncut Gems and Valley Girl divide IMDb and Rotten Tomatoes audiences.](figs/divided_films.png)

Even the word *audience* hides differences. IMDb users gave *Uncut Gems* 7.4/10, high enough for the 82nd percentile. Only 52% of Rotten Tomatoes audience ratings were positive, putting it at the 32nd percentile there. On MovieLens, 1,206 of the 1,573 later raters (77%) gave it at least 3.5 stars. For the 2020 remake of *Valley Girl*, IMDb users gave 5.4/10 while 87% of the Rotten Tomatoes audience approved. The sites draw their own voters and count votes differently. These data cannot tell us how the same people would vote on each site. [Scores, ranks and rating counts](tabs/film_disagreements.csv)

## How many films account for half the disagreement?

Give each film one vote. Within each source, rank it against the other films. Take the distance between the ranks, so a 20-point gap counts the same whichever group likes the film more. Sort films from the largest gap to the smallest and add up those distances.

| Comparison | Share of total distance in the most divided 10% | Films needed to reach half the total |
|---|---:|---:|
| Audiences and critics (two scores each) | {{criticTopShare}}% | {{criticHalfCount}} of {{common}} |
| IMDb users and the Rotten Tomatoes audience | {{audienceTopShare}}% | {{audienceHalfCount}} of {{common}} |

The extremes matter more if a 20-point gap counts four times as much as a 10-point gap. Under that squared measure, the largest 10% account for {{criticSquaredShare}}% of critic–audience disagreement and {{audienceSquaredShare}}% of disagreement between audiences. The principal components tell a similar story. Selecting the films with the largest scores in either direction on each component, the top tenth contributes {{criticComponentTop}}% of the critic–audience component’s variance and {{audComponentTop}}% of the third component’s variance. [Shares for the top 1%, 5% and 10%, including principal component variance](tabs/gap_concentration.csv)

Do other scores flag the same films? Take the {{selectedCount}} largest gaps between IMDb users and Metacritic critics. On Rotten Tomatoes, audiences and critics split in the same direction for {{sameDirection}} of them. Only {{alsoExtreme}} also land in Rotten Tomatoes’ most divided tenth. [Cross-source comparison](tabs/disagreement_across_sources.csv)

## Who likes a musical?

The third principal component captures another {{thirdshare}}% of the variation. Its largest weights pull IMDb and the Rotten Tomatoes audience in opposite directions. The film at one extreme is *Justin Bieber: Never Say Never* (2011). The archived IMDb score was 1.6/10. On Rotten Tomatoes, 65% of audiences and 65% of critics approved.

That split between audiences runs through whole genres. The table gives the average difference between the two audiences’ percentile ranks. The examples are the largest gaps in the indicated direction within each genre.

| Archived genre | Films | Audience that ranks the genre higher, on average | Largest example |
|---|---:|---|---|
| Musical | {{musicalfilms}} | Rotten Tomatoes by {{musicalgap}} points | *Stomp the Yard* (2007), 82% approval on Rotten Tomatoes and 5.5/10 on IMDb |
| Mystery | {{mysteryfilms}} | IMDb by {{mysterygap}} points | *Shutter Island* (2010), 8.2/10 on IMDb and 76% approval on Rotten Tomatoes |

The largest audience splits contribute much more to the musical result. Remove the tenth of all films with the widest IMDb–Rotten Tomatoes audience gaps, keeping each film’s original percentile rank. The musical difference falls from {{musicalgap}} to {{musicalTrim}} points. The mystery difference falls from {{mysterygap}} to {{mysteryTrim}}. [Genre means after removing the most divided films](tabs/trimmed_disagreement.csv)

Horror and sports films divide a different pair of judges. Critics ranked the {{horrorfilms}} horror films {{horrorgap}} points higher than audiences did, on average. Audiences ranked the {{sportfilms}} sports films {{sportgap}} points higher than critics did. All four genre patterns point the same way in two disjoint halves of the films and among pre-2019 releases with at least 10 Rotten Tomatoes critic reviews and 100 audience ratings. Films can carry more than one genre tag. [All genre, runtime, age-rating and decade comparisons](tabs/metadata_groups.csv) · [Film-level scores and metadata](tabs/film_components.csv)

## Does averaging predict what another audience will think?

MovieLens users cast {{votes}} later ratings for {{mlfilms}} films with at least 100 ratings apiece. We used each film’s average star rating as the target. We put films into ten groups and predicted each group using scale conversions and weights learned from the other nine. All methods saw the same films. Each film counts once in the results.

| Published scores used | Average miss in MovieLens stars |
|---|---:|
| One score chosen at random | {{randomsite}} |
| All four, weighted equally | {{equal}} |
| Two audience scores, weighted equally | {{audblend}} |
| IMDb alone | {{imdb}} |
| All four, weights learned on other films | {{fitted}} |

An equal blend beats picking a score at random. But if the choice is between that blend and IMDb, IMDb comes closer. The cost of averaging is especially visible for the {{splitfilms}} films where critics and audiences rank the film at least 20 points apart. There, the four-score blend misses by {{splitequal}} stars on average and IMDb misses by {{splitimdb}}. Changing the target to the share of MovieLens users giving at least 3.5 stars produces the same ordering. IMDb misses by {{approvimdb}} percentage points and the equal blend by {{approvequal}}. [Prediction results and rating-count thresholds](tabs/movielens_predictions.csv)

The answer depends on whose judgment you want. As a separate check, we covered up each of the four published scores in turn. In all four cases, the other source from the same group of raters came closer on average than an equal blend of the three available scores. Fitting the weights on other films improved on the same-group source in all four cases. [Held-out source results](tabs/held_out_sources.csv)

## Films and sources

We matched {{films}} films from Wikipedia’s annual lists of American films (1950–2020) to IMDb identifiers. The comparison uses the {{common}} with all four scores. A Google film archive deposited in March 2021 supplies the IMDb weighted audience rating and the Metacritic weighted critic score. An October 2020 Rotten Tomatoes collection supplies the percentages of critics and audience members who rated the film positively. The independent audience ratings come from MovieLens 32M, April 2021 through October 2023. Each prediction describes the average among MovieLens members who rated that film. [Data sources, matching and licenses](data/README.md) · [GroupLens MovieLens 32M](https://grouplens.org/datasets/movielens/32m/)

One other way to read the scores is to take two films that received different scores on both sites. IMDb users and the Rotten Tomatoes audience put them in opposite order {{audrev}}% of the time. For IMDb users and Rotten Tomatoes critics, the rate is {{crossrev}}%. [Film-pair reversals and ties](tabs/common_films.csv) · [Comparisons across all platforms with at least 100 shared films](tabs/platform_pairs.csv)

## Reproduce the analysis

With Python 3.13 or 3.14, XeLaTeX and latexmk installed, run

```sh
make restore
make check
```

The [scripts](scripts) rebuild the film data, estimates, figures, README and paper from the committed inputs. [Collection scripts and source downloads](collection/README.md) · [CC BY 2.0 for project text](https://creativecommons.org/licenses/by/2.0/) · [MovieLens data terms](data/raw/movielens_terms.txt)
