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

    def test_reelviews_matches_source_and_preserves_both_scales(self):
        reviews = pd.read_csv(ROOT / "data/derived/reelviews_reviews.csv")
        self.assertTrue(reviews.imdb_id.is_unique)
        self.assertTrue(reviews.rt_path.is_unique)
        films = pd.read_csv(ROOT / "data/derived/films.csv")
        joined = reviews.merge(
            films, on=["imdb_id", "rt_path", "reelviews_stars_4"], validate="one_to_one"
        )
        self.assertEqual(len(reviews), len(joined))
        self.assertTrue(joined.rt_match.eq("matched").all())
        raw = pd.read_csv(ROOT / "data/raw/reelviews_2020.csv")
        source = raw[raw.review_score.str.endswith("/4", na=False)].drop_duplicates()
        check = reviews.merge(
            source,
            left_on="rt_path",
            right_on="rotten_tomatoes_link",
            validate="one_to_one",
        )
        self.assertEqual(len(reviews), len(check))
        self.assertTrue(check.review_date.eq(check.rt_listed_review_date).all())
        self.assertTrue(
            check.review_score.str[:-2].astype(float).eq(check.reelviews_stars_4).all()
        )
        self.assertEqual(
            reviews.set_index("imdb_id").at["tt5697572", "reelviews_stars_4"], 2.5
        )
        dated = pd.read_csv(ROOT / "data/derived/dated_scores.csv")
        stars = dated[dated.measure.eq("reelviews_stars_4")].set_index("imdb_id")
        self.assertTrue(stars.reference_date.eq("2020-10-31").all())
        self.assertTrue(stars.date_basis.eq("source snapshot as of").all())
        pd.testing.assert_series_equal(
            stars.score,
            reviews.set_index("imdb_id").reelviews_stars_4,
            check_names=False,
        )
        self.assertTrue(stars.series.eq("historical comparison").all())
        panel = dated[dated.measure.eq("reelviews_score_5")]
        self.assertTrue(panel.series.eq("archived panel score").all())
        meta = joined.dropna(subset=["metacritic_score_100"])
        pairs = pd.read_csv(ROOT / "tabs/platform_pairs.csv")
        pair = pairs[
            (pairs.source_a == "Metacritic critics")
            & (pairs.source_b == "ReelViews (James Berardinelli)")
        ].iloc[0]
        self.assertEqual(pair.films, len(meta))
        self.assertAlmostEqual(
            pair.pearson, meta.metacritic_score_100.corr(meta.reelviews_stars_4)
        )
