import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import score_patterns as patterns  # noqa: E402


class ScorePatternTests(unittest.TestCase):
    def test_held_out_targets_do_not_affect_their_predictions(self):
        rng = np.random.default_rng(77)
        x = rng.normal(size=(40, 4))
        y = x[:, 0] + rng.normal(size=40)
        folds = np.arange(40) % 10
        groups = {"blend": ([0, 1, 2, 3], False), "fitted": ([0, 1, 2, 3], True)}
        initial = patterns.predictions(x, y, folds, groups)
        y[folds == 0] += 100
        changed = patterns.predictions(x, y, folds, groups)
        for method in groups:
            np.testing.assert_array_equal(
                initial[method][folds == 0], changed[method][folds == 0]
            )

    def test_concentration_matches_film_level_distances(self):
        films = pd.read_csv(ROOT / "tabs/film_components.csv")
        results = pd.read_csv(ROOT / "tabs/gap_concentration.csv")
        for label, field in [
            ("Audiences versus critics", "audience_minus_critic_percentile"),
            (
                "IMDb versus Rotten Tomatoes audience",
                "imdb_minus_rt_audience_percentile",
            ),
            ("Component 2", "pc2"),
            ("Component 3", "pc3"),
        ]:
            values = films[field].abs().to_numpy()
            for row in results[results.comparison.eq(label)].itertuples():
                mass = values ** (2 if row.weighting == "Squared" else 1)
                ordered = np.sort(mass)[::-1]
                share = ordered[: row.top_films].sum() / mass.sum()
                self.assertAlmostEqual(100 * share, row.share_pct, delta=0.002)
                k = row.films_for_half
                self.assertLess(ordered[: k - 1].sum(), mass.sum() / 2)
                self.assertGreaterEqual(ordered[:k].sum(), mass.sum() / 2)

    def test_variance_shares_from_correlation_matrix(self):
        films = pd.read_csv(ROOT / "data/derived/films.csv")[patterns.FIELDS].dropna()
        eigenvalues = np.linalg.eigvalsh(films.corr())[::-1]
        shares, weights = patterns.components(films)
        np.testing.assert_allclose(shares, eigenvalues / 4)
        self.assertTrue((weights[0] > 0).all())
        np.testing.assert_array_equal(np.sign(weights[1]), [1, 1, -1, -1])

    def test_component_scores_and_genre_counts(self):
        films = pd.read_csv(ROOT / "tabs/film_components.csv").set_index("imdb_id")
        source = pd.read_csv(ROOT / "tabs/film_disagreements.csv").set_index("imdb_id")
        self.assertTrue(source.index.is_unique and films.index.is_unique)
        pd.testing.assert_index_equal(
            source.index.sort_values(), films.index.sort_values()
        )
        gap = "imdb_minus_rt_audience_percentile"
        np.testing.assert_allclose(
            films[gap], source.loc[films.index, gap], atol=0.0001
        )
        scores = films[["pc1", "pc2", "pc3", "pc4"]]
        np.testing.assert_allclose(scores.cov(), np.eye(4), atol=0.00001)
        groups = pd.read_csv(ROOT / "tabs/metadata_groups.csv")
        musicals = (
            films.genre.str.split("/").dropna().map(lambda tags: "Musical" in tags)
        )
        row = groups.query("sample == 'All films' and group == 'Musical'").iloc[0]
        self.assertEqual(musicals.sum(), row.films)
        self.assertAlmostEqual(
            films.loc[musicals[musicals].index, gap].mean(),
            row.mean_imdb_minus_rt_audience,
            places=4,
        )
        self.assertEqual(films.loc["tt0775539", "genre"], "Dance/Musical")
        self.assertEqual(films.loc["tt1130884", "runtime_minutes"], 139)

    def test_movielens_prediction_denominators(self):
        films = pd.read_csv(ROOT / "tabs/movielens_film_predictions.csv")
        votes = pd.read_csv(ROOT / "data/raw/movielens_2021_2023.csv")
        joined = films.merge(votes, on="imdb_id", validate="one_to_one")
        self.assertEqual(len(joined), 1276)
        self.assertEqual(joined.ratings_y.sum(), 924814)
        self.assertTrue(joined.ratings_y.ge(100).all())
        np.testing.assert_allclose(
            joined["movielens_mean_stars"],
            joined.star_sum / joined.ratings_y,
            atol=0.000001,
        )
        self.assertTrue(joined.positive.between(0, joined.ratings_y).all())
