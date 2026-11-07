from __future__ import annotations

import json
import unittest

from analysis import CausalEventRecord, MatchRecord, summarize_causal_events


class CausalEventSummaryTests(unittest.TestCase):
    def test_insert_cancel_ioc_and_right_censored_lifetimes(self) -> None:
        records = [
            CausalEventRecord(0, 0, "Insert", "old", "B", 6, "G"),
            CausalEventRecord(1, 5, "Insert", "old2", "B", 4, "G"),
            CausalEventRecord(2, 10, "Insert", "quote", "B", 10, "G"),
            CausalEventRecord(
                3,
                15,
                "Insert",
                "sweep",
                "A",
                7,
                "F",
                (
                    MatchRecord("sweep", "old", 3),
                    MatchRecord("sweep", "quote", 2),
                ),
            ),
            CausalEventRecord(4, 20, "Cancel", "quote"),
            CausalEventRecord(5, 30, "Insert", "filled", "B", 3, "G"),
            CausalEventRecord(
                6,
                40,
                "Insert",
                "sweep2",
                "A",
                3,
                "F",
                (MatchRecord("sweep2", "filled", 3),),
            ),
            CausalEventRecord(7, 45, "Insert", "open", "B", 4, "G"),
        ]

        result = summarize_causal_events(records, start_us=10, end_us=50)

        buy_limits = result["by_side_and_order_type"]["B"]["G"]
        self.assertEqual(buy_limits["inserts"]["count"], 3)
        self.assertEqual(buy_limits["inserts"]["inserted_volume"], 17)
        self.assertEqual(
            buy_limits["cancels"],
            {
                "count": 1,
                "removed_volume": 8,
                "removed_size_counts": [{"volume": 8, "count": 1}],
            },
        )
        self.assertEqual(
            buy_limits["inserts"]["size_counts"],
            [{"volume": 3, "count": 1}, {"volume": 4, "count": 1}, {"volume": 10, "count": 1}],
        )

        sell_ioc = result["ioc"]["A"]
        self.assertEqual(sell_ioc["count"], 2)
        self.assertEqual(sell_ioc["inserted_volume"], 10)
        self.assertEqual(sell_ioc["matched_volume"], 8)
        self.assertEqual(sell_ioc["discarded_volume"], 2)
        self.assertEqual(
            sell_ioc["matched_size_counts"],
            [{"volume": 3, "count": 1}, {"volume": 5, "count": 1}],
        )
        self.assertEqual(
            sell_ioc["discarded_size_counts"],
            [{"volume": 0, "count": 1}, {"volume": 2, "count": 1}],
        )
        self.assertEqual(
            result["by_side_and_order_type"]["A"]["F"]["inserts"]["count"], 2
        )

        lifetimes = result["limit_lifetimes"]["B"]
        self.assertEqual(lifetimes["observations"], 3)
        self.assertEqual(lifetimes["completed"], 2)
        self.assertEqual(lifetimes["right_censored"], 1)
        self.assertEqual(
            lifetimes["survival"],
            [
                {
                    "duration_us": 5,
                    "at_risk": 3,
                    "observed_terminations": 0,
                    "right_censored": 1,
                    "survival_probability": 1.0,
                },
                {
                    "duration_us": 10,
                    "at_risk": 2,
                    "observed_terminations": 2,
                    "right_censored": 0,
                    "survival_probability": 0.0,
                },
            ],
        )
        self.assertEqual(result["records_in_window"], 6)
        json.dumps(result)

    def test_ioc_volume_balance_and_single_aggressor_count_over_generated_cases(self) -> None:
        for requested in range(1, 21):
            for matched in range(requested + 1):
                makers = []
                matches = []
                first_part = matched // 2
                second_part = matched - first_part
                if first_part:
                    makers.append(CausalEventRecord(len(makers), 0, "Insert", "maker1", "B", first_part, "G"))
                    matches.append(MatchRecord("ioc", "maker1", first_part))
                if second_part:
                    maker_id = "maker2" if first_part else "maker1"
                    makers.append(CausalEventRecord(len(makers), 0, "Insert", maker_id, "B", second_part, "G"))
                    matches.append(MatchRecord("ioc", maker_id, second_part))
                ioc_index = len(makers)
                records = makers + [
                    CausalEventRecord(
                        ioc_index,
                        1,
                        "Insert",
                        "ioc",
                        "A",
                        requested,
                        "F",
                        tuple(matches),
                    )
                ]

                result = summarize_causal_events(records, start_us=1, end_us=2)
                ioc = result["ioc"]["A"]
                self.assertEqual(ioc["count"], 1)
                self.assertEqual(ioc["inserted_volume"], requested)
                self.assertEqual(ioc["matched_volume"], matched)
                self.assertEqual(ioc["discarded_volume"], requested - matched)
                self.assertEqual(
                    ioc["inserted_volume"], ioc["matched_volume"] + ioc["discarded_volume"]
                )

    def test_rejects_rows_at_or_after_exclusive_end(self) -> None:
        suffix = [CausalEventRecord(0, 20, "Insert", "future", "B", 1, "G")]
        with self.assertRaisesRegex(ValueError, "exclusive interval end"):
            summarize_causal_events(suffix, start_us=10, end_us=20)

    def test_rejects_noncausal_timestamp_order(self) -> None:
        out_of_order = [
            CausalEventRecord(0, 2, "Insert", "later", "B", 1, "G"),
            CausalEventRecord(1, 1, "Insert", "earlier", "B", 1, "G"),
        ]
        with self.assertRaisesRegex(ValueError, "nondecreasing"):
            summarize_causal_events(out_of_order, start_us=0, end_us=3)


if __name__ == "__main__":
    unittest.main()
