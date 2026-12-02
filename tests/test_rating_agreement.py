import statistics
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABS = ROOT / "tabs"


class RatingAgreementTests(unittest.TestCase):
    def test_six_site_correlations_use_identical_films(self):
        fields = {
            "RT critics": "rt_critics_pct",
            "Metacritic": "metacritic_score_100",
            "IMDb": "imdb_user_score_10",
            "RT audience": "rt_audience_pct",
            "Google": "google_approval_pct",
            "Letterboxd": "letterboxd_snapshot_stars_5",
        }
        films = pd.read_csv(ROOT / "data/derived/films.csv")
        sample = films.dropna(subset=list(fields.values()))
        pairs = pd.read_csv(TABS / "six_score_agreement.csv")
        expected = {frozenset(pair) for pair in combinations(fields, 2)}
        observed = {frozenset(pair) for pair in zip(pairs["first"], pairs["second"])}
        self.assertEqual(expected, observed)
        self.assertEqual(len(pairs), len(expected))
        for row in pairs.itertuples():
            self.assertEqual(row.films, len(sample))
            correlation = statistics.correlation(
                sample[fields[row.first]], sample[fields[row.second]]
            )
            self.assertAlmostEqual(row.pearson, correlation, places=7)

    def test_random_panels_against_finite_population_moments(self):
        audit = pd.read_csv(TABS / "within_film_disagreement.csv").set_index("imdb_id")
        votes = (
            pd.read_csv(ROOT / "data/raw/movielens_2021_2023.csv")
            .set_index("imdb_id")
            .loc[audit.index]
        )
        p = votes.positive / votes.ratings
        n = votes.ratings
        bench = pd.read_csv(TABS / "random_panel_agreement.csv")
        for row in bench[bench.comparison.eq("Two MovieLens panels")].itertuples():
            k = row.voters_per_movielens_panel
            # Disjoint panels have negative covariance conditional on the movie.
            between = p.var(ddof=0)
            joint = between - (p * (1 - p) / (n - 1)).mean()
            var = between + (p * (1 - p) * (n - k) / (k * (n - 1))).mean()
            self.assertAlmostEqual(row.median_r, joint / var, delta=0.007)
            self.assertLess(row.lower_r, row.median_r)
            self.assertLess(row.median_r, row.upper_r)

    def test_individual_votes(self):
        hist = pd.read_csv(ROOT / "data/raw/movielens_star_counts.csv")
        frame = pd.read_csv(TABS / "within_film_disagreement.csv").set_index("imdb_id")
        film = "tt5697572"
        h = hist[hist.imdb_id.eq(film)]
        scores = np.repeat(h.rating.to_numpy(), h.votes.to_numpy())
        precision = pd.read_csv(TABS / "movielens_precision.csv").set_index("imdb_id")
        for column, values in [
            ("mean_stars_se", scores),
            ("approval_se_pct_points", 100 * (scores >= 3.5)),
        ]:
            expected_se = values.std(ddof=1) / np.sqrt(len(values))
            self.assertAlmostEqual(precision.at[film, column], expected_se, places=7)
        pairs = list(combinations(scores, 2))
        direct = 100 * sum(abs(a - b) >= 2 for a, b in pairs) / len(pairs)
        self.assertAlmostEqual(
            direct, frame.at[film, "two_star_difference_pct"], places=6
        )

    def test_taste_groups_have_observed_later_votes(self):
        groups = pd.read_csv(TABS / "later_taste_gaps.csv").set_index("imdb_id")
        votes = pd.read_csv(ROOT / "data/raw/movielens_2021_2023.csv").set_index(
            "imdb_id"
        )
        self.assertTrue(
            (
                groups.lower_votes + groups.upper_votes
                <= votes.loc[groups.index, "ratings"]
            ).all()
        )
        self.assertTrue(groups.upper_mean_stars.between(0.5, 5).all())
        self.assertTrue(groups.lower_mean_stars.between(0.5, 5).all())
