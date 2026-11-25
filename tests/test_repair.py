import hashlib
import importlib.util
import itertools
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location(
    "estimate", ROOT / "scripts/02_estimate.py"
)
estimate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(estimate)


class RepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.films = pd.read_csv(ROOT / "data/derived/films.csv").set_index("imdb_id")
        cls.panels = pd.read_csv(ROOT / "data/derived/panel_rows.csv")
        cls.pairs = pd.read_csv(ROOT / "tabs/platform_pairs.csv")

    def test_fixed_inputs(self):
        for line in (ROOT / "data/input_sha256.txt").read_text().splitlines():
            expected, name = line.split("  ", 1)
            self.assertEqual(
                hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected, name
            )

    def test_units(self):
        self.assertEqual(len(self.panels), 16319)
        self.assertTrue(self.films.index.is_unique)
        self.assertTrue(pd.api.types.is_integer_dtype(self.films.release_year))
        self.assertEqual(
            self.films.panel_rows.sum(), self.panels.decision.eq("eligible").sum()
        )
        self.assertFalse(self.films.film.eq("Hugh Bonneville").any())
        a = self.panels.loc[self.panels["query"].eq("In Cold Blood movie 1996")].iloc[0]
        self.assertNotEqual(a.decision, "eligible")
        self.assertEqual(self.films.loc["tt0061809", "panel_rows"], 1)
        self.assertIn("tt0043274", self.films.index)

    def test_recovery_and_score_types(self):
        self.assertEqual(self.films.loc["tt0044079", "imdb_user_score_10"], 7.9)
        row = self.films.loc["tt0049061"]
        self.assertEqual((row.rt_critics_pct, row.rt_audience_pct), (17, 71))
        row = self.films.loc["tt1196334"]
        self.assertEqual(row.rt_unlabeled_pct, 92)
        self.assertTrue(pd.isna(row.rt_critics_pct) and pd.isna(row.rt_audience_pct))
        cards = json.loads((ROOT / "data/raw/rt_scorecards.json").read_text())
        card = next(c for c in cards if c["url"].endswith("after_last_season"))
        self.assertNotIn("scorePercent", card["critics"])
        self.assertEqual(card["audience"]["scorePercent"], "92%")
        self.assertEqual(pd.read_csv(ROOT / "tabs/recovery.csv").recovered.sum(), 2409)
        self.assertFalse(self.pairs.source_a.str.contains("unlabeled").any())

    def test_shared_films(self):
        small = self.pairs.films.lt(100)
        self.assertTrue(
            self.pairs.loc[small, ["pearson", "spearman", "reversal_pct"]]
            .isna()
            .all()
            .all()
        )
        common = pd.read_csv(ROOT / "tabs/common_films.csv")
        self.assertEqual(len(common), 6)
        self.assertEqual(common.films.nunique(), 1)
        self.assertEqual(
            common.films.iloc[0],
            self.films[
                [
                    "imdb_user_score_10",
                    "rt_audience_pct",
                    "rt_critics_pct",
                    "metacritic_score_100",
                ]
            ]
            .dropna()
            .shape[0],
        )
        self.assertTrue(
            (common.untied_orders + common.ties == common.possible_orders).all()
        )

    def test_count_orders_against_enumeration(self):
        rng = np.random.default_rng(2021)
        a, b = rng.integers(0, 6, size=(2, 100))
        orders = [
            (a[i] - a[j]) * (b[i] - b[j])
            for i, j in itertools.combinations(range(100), 2)
        ]
        got = estimate.compare(pd.Series(a), pd.Series(b))
        self.assertEqual(got["reversals"], sum(v < 0 for v in orders))
        self.assertEqual(got["ties"], orders.count(0))
        self.assertEqual(
            estimate.compare(pd.Series(a[:-1]), pd.Series(b[:-1]))["status"],
            "fewer than 100 shared films",
        )
        self.assertEqual(
            estimate.compare(pd.Series(a * 0), pd.Series(b))["status"], "constant score"
        )
