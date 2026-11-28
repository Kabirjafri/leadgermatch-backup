import unittest
import workflows
import product


class WorkflowBoundaryRegressionTests(unittest.TestCase):
    def test_net_deduplicates_by_id_keeps_first_occurrence(self):
        self.assertEqual(workflows.net([("A-01", 1000), ("A-01", 1000)]), 1000)

    def test_net_keeps_distinct_ids_with_identical_amounts(self):
        self.assertEqual(workflows.net([("a", 500), ("b", 500)]), 1000)

    def test_net_empty_and_zero_events(self):
        self.assertEqual(workflows.net([]), 0)
        self.assertEqual(workflows.net([("z1", 0), ("z1", 0)]), 0)

    def test_state_boundaries(self):
        self.assertEqual(workflows.state(1000, 0), "captured")
        self.assertEqual(workflows.state(1000, 200), "partial")
        self.assertEqual(workflows.state(1000, 1000), "refunded")
        self.assertEqual(workflows.state(1000, -1), "invalid")
        self.assertEqual(workflows.state(1000, 1001), "invalid")
        self.assertEqual(workflows.state(0, 0), "invalid")

    def test_match_zero_present_vs_missing(self):
        self.assertEqual(workflows.match("tx-3", 0, [("TX3", 0)]), "matched")
        self.assertEqual(workflows.match("tx-3", 0, []), "missing")

    def test_match_normalization_and_multiple_rows(self):
        rows = [(" s-1 ", 500), ("S1", 500)]
        self.assertEqual(workflows.match("s-1", 1000, rows), "matched")
        self.assertEqual(workflows.match("s-1", 1100, rows), "short")
        self.assertEqual(workflows.match("s-1", 900, rows), "excess")


class ExceptionTriageFeatureTests(unittest.TestCase):
    def test_default_scenario_triage_and_notes(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "events": [["A", "A-01", "1000"], ["A", "A-01", "1000"], ["B", "B-01", "1000"]],
            "settled": [["S-01", "A", "500"], ["S-02", "A", "500"], ["S-03", "B", "900"]],
            "refunds": [["A", "1000", "0"], ["B", "1000", "200"]],
            "notes": [[" b ", "Gateway ticket #101"]],
        }))
        summary = tables["Shift Handover Summary"][0]
        self.assertEqual(summary, [2, 1, 2000, 1900, 100])

        exceptions = tables["Follow-up exceptions (Priority Ranked)"]
        self.assertEqual(len(exceptions), 1)
        self.assertEqual(exceptions[0][0], "B")
        self.assertEqual(exceptions[0][3], 100)
        self.assertEqual(exceptions[0][4], "short")
        self.assertIn("Short by 100 paise", exceptions[0][5])
        self.assertEqual(exceptions[0][6], "Gateway ticket #101")

    def test_priority_sorting_largest_discrepancy_first_and_excess_label(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "events": [["SMALL", "E1", "1000"], ["BIG", "E2", "1000"], ["OVER", "E3", "1000"]],
            "settled": [["S1", "SMALL", "950"], ["S2", "BIG", "400"], ["S3", "OVER", "1250"]],
            "refunds": [["SMALL", "1000", "0"]],
            "notes": [],
        }))
        exceptions = tables["Follow-up exceptions (Priority Ranked)"]
        self.assertEqual([row[0] for row in exceptions], ["BIG", "OVER", "SMALL"])
        self.assertIn("Excess payout by 250 paise", exceptions[1][5])

    def test_empty_notes_and_malformed_note_validation(self):
        with self.assertRaises(ValueError):
            product.evaluate({
                "events": [["A", "A-01", "1000"]],
                "settled": [["S1", "A", "1000"]],
                "refunds": [["A", "1000", "0"]],
                "notes": [["A"]],
            })


if __name__ == "__main__":
    unittest.main()
