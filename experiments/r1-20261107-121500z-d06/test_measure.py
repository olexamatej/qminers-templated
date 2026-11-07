import unittest

from measure import D02_GRID_COLUMNS, adapt_d02_grid_row, iter_d02_grid_rows


def make_d02_row(**overrides):
    row = {column: "1" for column in D02_GRID_COLUMNS}
    row.update(
        {
            "timestamp_us": "100000",
            "source_timestamp_us": "96177",
            "mid": "9999.5",
            "bid": "9999",
            "ask": "10000",
            "ofi_cumulative": "311",
            "signed_volume_cumulative": "-45",
            "bid_missing": "0",
            "ask_missing": "0",
            "ofi_valid_transitions": "15",
        }
    )
    row.update(overrides)
    return row


class D02AdapterTests(unittest.TestCase):
    def test_maps_timestamps_features_and_empty_cell_missingness(self):
        row = adapt_d02_grid_row(make_d02_row(mid="", bid_depth_2=""))

        self.assertEqual(row["grid_time_us"], 100_000)
        self.assertEqual(row["source_time_us"], 96_177)
        self.assertEqual(row["event_ofi_cum"], 311.0)
        self.assertEqual(row["market_signed_trade_volume_cum"], -45.0)
        self.assertIsNone(row["mid"])
        self.assertTrue(row["missingness"]["mid"])
        self.assertTrue(row["missingness"]["bid_depth_2"])
        self.assertFalse(row["missingness"]["bid"])

    def test_side_missing_flags_must_match_price_cells(self):
        row = make_d02_row(bid="", bid_missing="1")
        adapted = adapt_d02_grid_row(row)
        self.assertIsNone(adapted["bid"])
        self.assertTrue(adapted["missingness"]["bid"])

        with self.assertRaisesRegex(ValueError, "bid_missing flag disagrees"):
            adapt_d02_grid_row(make_d02_row(bid="", bid_missing="0"))

    def test_adapter_rejects_nonfinite_values_and_unknown_flag_encodings(self):
        with self.assertRaisesRegex(ValueError, "must be finite"):
            adapt_d02_grid_row(make_d02_row(mid="nan"))
        with self.assertRaisesRegex(ValueError, "encoded as 0 or 1"):
            adapt_d02_grid_row(make_d02_row(ask_missing="false"))

    def test_reader_requires_the_exact_declared_column_order(self):
        from io import StringIO

        with self.assertRaisesRegex(ValueError, "columns differ"):
            list(iter_d02_grid_rows(StringIO("timestamp_us,mid\n100000,1\n")))

    def test_reader_rejects_truncated_rows_without_confusing_them_for_empty_cells(self):
        from io import StringIO

        header = ",".join(D02_GRID_COLUMNS)
        values = [make_d02_row()[column] for column in D02_GRID_COLUMNS[:-1]]
        csv_text = header + "\n" + ",".join(values) + "\n"
        with self.assertRaisesRegex(ValueError, "fewer cells"):
            list(iter_d02_grid_rows(StringIO(csv_text)))


if __name__ == "__main__":
    unittest.main()
