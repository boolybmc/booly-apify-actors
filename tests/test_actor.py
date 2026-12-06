import unittest
from src.main import compute_auto_otd_records, run_extraction


class TestBoolyApifyActor(unittest.TestCase):
    def test_auto_otd_ohio_statutory_cap(self) -> None:
        rows = compute_auto_otd_records(state_filter="OH", asking_price=25000.0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["statutory_doc_cap_usd"], 250.0)
        self.assertGreater(rows[0]["junk_overcharge_vs_typical_usd"], 1500.0)

    def test_run_extraction_auto_otd_all_states(self) -> None:
        rows = run_extraction({"mode": "auto_otd_50state", "stateFilter": ""})
        self.assertGreaterEqual(len(rows), 15)


if __name__ == "__main__":
    unittest.main()
