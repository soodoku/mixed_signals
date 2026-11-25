# Mixed Signals

[Paper](ms/main.pdf) · [Film data](data/derived/films.csv) · [Data sources and matching rules](data/README.md) · [All source comparisons](tabs/platform_pairs.csv)

## How closely do different sources rate the same films?

A film can please almost everyone without being anyone’s favorite. Rotten Tomatoes counts the share of critics who gave a positive review. IMDb summarizes the strength of users’ ratings on a ten-point scale. We compare those scores, the Rotten Tomatoes audience score, and the Metacritic critics’ score on the same **{{common}} films**.

Across those films, the correlation is **{{criticsr}}** between the two critic scores and **{{audr}}** between the two audience scores. The four critic–audience correlations range from **{{lowcross}} to {{highcross}}**. Each correlation measures how closely the scores rise and fall together across films. Differences in who votes, how platforms aggregate votes, and when the scores were collected can all affect the comparison.

![Correlations among four labeled sources on the same films](figs/score_correlations.png)

## How often does switching sources reverse a ranking?

Choose two films and compare their order. IMDb users and the Rotten Tomatoes audience reverse **{{audrev}}%** of pairs for which both scores distinguish the films. IMDb users and Rotten Tomatoes critics reverse **{{crossrev}}%**. Ties on either score are counted separately. The [six comparisons](tabs/common_films.csv) include every denominator and the corresponding rank correlation.

![Percentage of untied film pairs ranked in opposite order](figs/ranking_disagreement.png)

## Which films enter the analysis?

Wikipedia’s annual lists of American films supplied the original search terms. The 2021 archive contains **{{rows}} search results**. Checking the query, title, release year and IMDb title type, then combining repeated IDs, yields **{{films}} distinct matched films**. An October 2020 Rotten Tomatoes collection supplies separately labeled scores. The main figure uses the subset with all four scores. The full [pairwise results](tabs/platform_pairs.csv) use the distinct films available for each pair. A comparison needs at least 100 shared films and variation in both scores. Metacritic and ReelViews share {{thin}} films after repair; their estimate is withheld.

The historical Google percentage is preserved in its own field. For *The Catered Affair*, the labeled 2020 source records 17% critics and 71% audience. For *After Last Season*, the Google archive says 92% without identifying the raters. The direct Rotten Tomatoes scorecard collected in November 2026 identifies 92% audience approval and supplies no critic percentage. [Dated example records](tabs/score_examples.csv) · [Collection notes](data/README.md)

## Reproduce

With Python 3.13 or 3.14, XeLaTeX and latexmk installed, run:

```sh
make restore
make check
```

`make analysis` runs the numbered preparation, estimation, figure and reporting stages using frozen inputs. It requires no credentials or live downloads. `make ci-docker` runs the Python checks and rebuilds the data and exhibits in a standard Python image. `make paper` builds the manuscript locally.

| Directory | Contents |
|---|---|
| [collection](collection) | Original Google and Wikipedia scraper, archive extractor, and reference-source extraction code |
| [data](data/README.md) | Source extracts, film-level data and the decision for every historical search result |
| [scripts](scripts) | Data preparation, comparison statistics, figures and generated manuscript values |
| [tabs](tabs) and [figs](figs) | Denominators, estimates, matching diagnostics and publication figures |
| [ms](ms) | Manuscript source and compiled PDF |
| [archive/original](archive/original) | Original R analysis, README, inputs, figures and tables preserved together |

The original project was released under [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). The [source notes](data/README.md) identify the separate data providers.
