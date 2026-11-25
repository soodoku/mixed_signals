# Mixed Signals

## How closely do different sources rate the same films?

Across {{common}} films, Rotten Tomatoes and Metacritic agree closely about which films critics like (a correlation of {{criticsr}}). Audience scores on Rotten Tomatoes and IMDb also agree closely ({{audr}}). All four comparisons between critics and audiences are weaker, with correlations from {{lowcross}} to {{highcross}}.

![Correlations between critic and audience scores on the same films](figs/score_correlations.png)

A score means something different on each site. Rotten Tomatoes counts the share of critics who reviewed a film positively. Metacritic gives more weight to some critics’ reviews than to others and summarizes how favorable those reviews were. Rotten Tomatoes also publishes the share of audience members who gave a film a positive rating. IMDb takes a weighted average of users’ ratings on a ten-point scale. The correlations measure how closely the scores rise and fall together across films.

[Paper](ms/main.pdf) · [Film data](data/derived/films.csv) · [Results for all source pairs](tabs/platform_pairs.csv)

## Which films did we compare?

We started with Wikipedia’s annual lists of American films from 1950 through 2020 and matched {{films}} distinct films to IMDb identifiers. A Google film archive deposited in 2021 supplies the IMDb and Metacritic scores. An October 2020 collection supplies the two Rotten Tomatoes scores. For example, it records 17% positive reviews from critics and 71% positive ratings from audiences for *The Catered Affair*. We use Rotten Tomatoes scores only when the source identifies who rated the film.

Every point in the figure uses the same {{common}} films with all four scores. The broader tables use the films that each pair of sources has in common. We report a correlation when both sources scored at least 100 of the same films and both scores vary across those films. [Data sources and matching rules](data/README.md)

## How often does switching sources reverse a ranking?

Take two films that receive different scores on both sites. IMDb users and the Rotten Tomatoes audience put them in opposite order {{audrev}}% of the time. Compare IMDb users with Rotten Tomatoes critics instead, and the rate rises to {{crossrev}}%. [Reversals and ties for all six comparisons](tabs/common_films.csv)

![Share of untied film pairs ranked in opposite order](figs/ranking_disagreement.png)

## Reproduce the analysis

With Python 3.13 or 3.14, XeLaTeX and latexmk installed, run

```sh
make restore
make check
```

The numbered [scripts](scripts) build the film data, estimates, figures, README and paper from the inputs included here. `make analysis` rebuilds the data and exhibits. `make paper` also compiles the manuscript. See the [collection scripts](collection/README.md) for the source downloads and the [data guide](data/README.md) for field definitions and licenses.

[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)
