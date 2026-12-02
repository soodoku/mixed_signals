import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class AudienceDataTests(unittest.TestCase):
    def test_letterboxd_ids_scores_and_dates(self):
        films = pd.read_csv(ROOT / "data/derived/films.csv").set_index("imdb_id")
        all_rows = pd.read_csv(ROOT / "data/derived/letterboxd_matches.csv")
        source = pd.read_csv(ROOT / "data/raw/letterboxd_2020.csv")
        self.assertEqual(set(all_rows.letterboxd_id), set(source.letterboxd_id))
        accepted = all_rows.query("decision == 'matched'").set_index("imdb_id")
        self.assertTrue(accepted.index.is_unique)
        self.assertTrue(accepted.tmdb_id.is_unique)
        self.assertEqual(
            set(accepted.index), set(films.letterboxd_snapshot_stars_5.dropna().index)
        )
        dated = pd.read_csv(ROOT / "data/derived/dated_scores.csv")
        scores = dated.query("measure == 'letterboxd_score_5'").set_index("imdb_id")
        pd.testing.assert_series_equal(
            scores.loc[accepted.index, "score"], accepted.stars, check_names=False
        )
        self.assertTrue(
            scores.loc[accepted.index, "reference_date"].eq("2020-12-22").all()
        )
        self.assertEqual(accepted.loc["tt5697572", "rating_count"], 56242)
        self.assertEqual(accepted.loc["tt5727208", "stars"], 4)

    def test_audit_and_common_film_forecasts(self):
        vote = pd.read_csv(ROOT / "data/raw/movielens_2021_2023.csv").set_index(
            "imdb_id"
        )
        self.assertTrue((vote.at_least_4 <= vote.positive).all())
        self.assertTrue((vote.positive <= vote.at_least_3).all())
        self.assertTrue((vote.at_least_3 <= vote.ratings).all())
        audit = pd.read_csv(ROOT / "tabs/google_panel_audit.csv")
        for group in ["20 largest misses", "20 random middle-half misses"]:
            rows = audit[audit.audit_group.eq(group)]
            self.assertEqual(rows.imdb_id.nunique(), 20)
            self.assertTrue(rows.verified.all())
        self.assertFalse(audit.loc[audit.film.eq("Chinatown"), "verified"].any())
        preds = pd.read_csv(ROOT / "tabs/audience_film_predictions.csv")
        verified = preds[preds["sample"].eq("Google with verified panel")]
        self.assertEqual(set(verified.imdb_id), set(audit[audit.verified].imdb_id))
        sample = preds[preds["sample"].eq("Letterboxd and Google")].set_index("imdb_id")
        outcome = vote.star_sum.div(vote.ratings).loc[sample.index]
        errors = (
            pd.read_csv(ROOT / "tabs/audience_predictions.csv")
            .query("sample == 'Letterboxd and Google' and target == 'Mean stars'")
            .set_index("predictor")
        )
        for method in errors.index:
            field = method.lower().replace(" ", "_") + "_prediction"
            self.assertEqual(errors.at[method, "films"], len(sample))
            self.assertAlmostEqual(
                (sample[field] - outcome).abs().mean(),
                errors.at[method, "mae"],
                places=5,
            )
