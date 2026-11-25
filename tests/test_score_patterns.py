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

    def test_variance_shares_from_correlation_matrix(self):
        films = pd.read_csv(ROOT / "data/derived/films.csv")[patterns.FIELDS].dropna()
        eigenvalues = np.linalg.eigvalsh(films.corr())[::-1]
        shares, weights = patterns.components(films)
        np.testing.assert_allclose(shares, eigenvalues / 4)
        self.assertTrue((weights[0] > 0).all())
        np.testing.assert_array_equal(np.sign(weights[1]), [1, 1, -1, -1])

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
