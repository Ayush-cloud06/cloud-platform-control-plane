import re
import unittest

from control_evidence import MATRIX, evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.matrix = MATRIX.read_text()
        names = sorted(set(re.findall(r"`(\w+_\w+)`", "\n".join(
            row.split("|")[5] for row in self.matrix.splitlines() if row.startswith("| CP-")
        ))))
        self.events = [
            {"type": "test_run", "test_run": {
                "run": name, "path": "tests/example.tftest.hcl", "status": "pass", "progress": "complete"
            }} for name in names
        ]
        self.events.append({"type": "test_summary", "test_summary": {
            "status": "pass", "passed": len(names), "failed": 0, "errored": 0, "skipped": 0
        }})

    def test_reports_only_observed_controls(self):
        controls = evidence(self.events, self.matrix)["controls"]
        self.assertEqual(controls["CP-13"]["tests"], ["cloudtrail_is_multi_region_validated_and_encrypted"])
        self.assertEqual({c for c, result in controls.items() if result["status"] == "outside_terraform_tests"},
                         {"CP-08", "CP-19", "CP-24", "CP-25"})

    def test_missing_mapped_run(self):
        with self.assertRaisesRegex(ValueError, "missing Terraform run"):
            evidence(self.events, self.matrix.replace("object_lock_can_be_enabled", "missing_run"))

    def test_skipped_failed_or_duplicate_run(self):
        for status in ["skip", "fail", "error", "pass"]:
            with self.subTest(status=status), self.assertRaises(ValueError):
                self.events[0]["test_run"]["status"] = status
                events = self.events if status != "pass" else [self.events[0], *self.events]
                evidence(events, self.matrix)

    def test_incomplete_stream(self):
        for events in ([], self.events[:-1], self.events[1:]):
            with self.assertRaises(ValueError):
                evidence(events, self.matrix)

    def test_missing_control(self):
        with self.assertRaisesRegex(ValueError, "Expected exactly"):
            evidence(self.events, self.matrix.replace("| CP-02 |", "| retired |"))
