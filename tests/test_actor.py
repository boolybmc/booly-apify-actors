import json
import unittest
from pathlib import Path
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

    def test_apify_schemas_v1_strict_fields(self) -> None:
        root = Path(__file__).resolve().parent.parent
        actor = json.loads((root / ".actor" / "actor.json").read_text(encoding="utf-8"))
        self.assertEqual(actor["actorSpecification"], 1)
        self.assertEqual(actor["input"], "./input_schema.json")
        self.assertEqual(actor["output"], "./output_schema.json")
        self.assertEqual(actor["storages"]["dataset"], "./dataset_schema.json")

        inp = json.loads((root / ".actor" / "input_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(inp["schemaVersion"], 1)
        allowed_types = {"string", "boolean", "integer", "object", "array"}
        for name, prop in inp["properties"].items():
            self.assertIn("title", prop, f"{name} missing title")
            self.assertIn("description", prop, f"{name} missing description")
            self.assertIn(prop.get("type"), allowed_types, f"{name} invalid type")

        out = json.loads((root / ".actor" / "output_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(out["actorOutputSchemaVersion"], 1)
        self.assertIn("results", out["properties"])
        self.assertEqual(out["properties"]["results"]["type"], "string")
        self.assertIn("{{links.apiDefaultDatasetUrl}}", out["properties"]["results"]["template"])

        ds = json.loads((root / ".actor" / "dataset_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(ds["actorSpecification"], 1)
        self.assertIn("overview", ds["views"])
        self.assertGreaterEqual(len(ds["fields"]["properties"]), 20)


if __name__ == "__main__":
    unittest.main()
