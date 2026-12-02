import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class ScoreDateTests(unittest.TestCase):
    def test_all_historical_scores_have_provenance(self):
        dated = pd.read_csv(ROOT / "data/derived/dated_scores.csv")
        self.assertTrue(dated[["reference_date", "date_basis"]].notna().all().all())
        data = dated[dated.series.eq("historical comparison")]
        self.assertFalse(data.duplicated(["imdb_id", "source"]).any())
        expected = pd.read_csv(ROOT / "tabs/source_coverage.csv").set_index("source")
        pd.testing.assert_series_equal(
            data.groupby("source").size().sort_index(),
            expected.films_with_score.sort_index(),
            check_names=False,
        )
        case = data[data.imdb_id.eq("tt5727208")].set_index("source")
        self.assertEqual(
            case.loc["IMDb users", "date_basis"], "archive publication (upper bound)"
        )
        self.assertEqual(
            case.loc["Rotten Tomatoes audience", "reference_date"], "2020-10-31"
        )

    def test_vote_dates_and_aggregates(self):
        votes = pd.read_csv(ROOT / "data/raw/movielens_2021_2023.csv")
        self.assertTrue((votes.first_vote_on <= votes.last_vote_on).all())
        self.assertTrue(votes.first_vote_on.ge("2021-04-01").all())
        self.assertEqual(votes.last_vote_on.max(), "2023-10-13")
        self.assertTrue(
            votes[votes.ratings.eq(1)]
            .first_vote_on.eq(votes[votes.ratings.eq(1)].last_vote_on)
            .all()
        )
