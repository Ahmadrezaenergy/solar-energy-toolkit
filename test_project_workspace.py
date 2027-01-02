import unittest

from project_workspace import (
    add_revision, empty_workspace, list_revisions, merge_workspaces, validate_workspace,
    WORKSPACE_FORMAT, WORKSPACE_VERSION,
)


def sample(name="Rooftop PV", project_id="PV-001", revision="Rev 0"):
    return {
        "project": {
            "project_name": name, "project_id": project_id,
            "project_revision": revision, "project_notes": "Initial survey",
        },
        "loads": [{"Appliance": "Lamp", "Quantity": 2, "Power (W)": 10, "Hours/day": 4}],
        "widget_state": {"sun_hours": 5.0},
        "report_summary": {"daily_wh": 80},
    }


class ProjectWorkspaceTests(unittest.TestCase):
    def test_empty_workspace_schema(self):
        workspace = empty_workspace()
        self.assertEqual(workspace, {"format": WORKSPACE_FORMAT, "version": WORKSPACE_VERSION, "projects": {}})

    def test_add_first_revision(self):
        workspace, key, index = add_revision(empty_workspace(), sample(), "2027-01-02T00:00:00+00:00")
        self.assertEqual((key, index), ("pv-001", 1))
        self.assertEqual(len(workspace["projects"][key]["revisions"]), 1)

    def test_add_multiple_revisions(self):
        workspace, key, _ = add_revision(empty_workspace(), sample())
        updated, _, index = add_revision(workspace, sample(revision="Rev 1"))
        self.assertEqual(index, 2)
        self.assertEqual(len(updated["projects"][key]["revisions"]), 2)

    def test_list_revisions(self):
        workspace, _, _ = add_revision(empty_workspace(), sample())
        items = list_revisions(workspace)
        self.assertEqual(items[0]["project_name"], "Rooftop PV")
        self.assertEqual(items[0]["data"]["loads"][0]["Quantity"], 2)

    def test_reject_wrong_format(self):
        with self.assertRaises(ValueError):
            validate_workspace({"format": "other", "version": 1, "projects": {}})

    def test_reject_missing_project_name(self):
        with self.assertRaises(ValueError):
            add_revision(empty_workspace(), {"project": {"project_name": " "}})

    def test_merge_avoids_duplicate_snapshots(self):
        first, _, _ = add_revision(empty_workspace(), sample())
        second, _, _ = add_revision(empty_workspace(), sample())
        merged = merge_workspaces(first, second)
        self.assertEqual(len(merged["projects"]["pv-001"]["revisions"]), 1)

    def test_merge_preserves_distinct_revisions(self):
        first, _, _ = add_revision(empty_workspace(), sample())
        second, _, _ = add_revision(empty_workspace(), sample(revision="Rev 1"))
        merged = merge_workspaces(first, second)
        self.assertEqual(len(merged["projects"]["pv-001"]["revisions"]), 2)



    def test_duplicate_revision_label_gets_unique_fallback(self):
        workspace, key, _ = add_revision(empty_workspace(), sample(revision="Rev 0"))
        updated, _, _ = add_revision(workspace, sample(revision="Rev 0"))
        labels = [item["revision_label"] for item in updated["projects"][key]["revisions"]]
        self.assertEqual(labels, ["Rev 0", "Rev 2"])

    def test_unicode_project_name_generates_stable_key(self):
        workspace, key, _ = add_revision(empty_workspace(), sample(name="پروژه خورشیدی کابل", project_id=""))
        self.assertNotEqual(key, "untitled-project")
        self.assertIn("پروژه", key)

    def test_merge_keeps_different_projects_separate(self):
        first, _, _ = add_revision(empty_workspace(), sample(project_id="PV-001"))
        second, _, _ = add_revision(empty_workspace(), sample(name="School PV", project_id="PV-002"))
        merged = merge_workspaces(first, second)
        self.assertEqual(len(merged["projects"]), 2)

    def test_reject_non_json_project_values(self):
        bad = sample()
        bad["widget_state"]["unsupported"] = object()
        with self.assertRaises(ValueError):
            add_revision(empty_workspace(), bad)


if __name__ == "__main__":
    unittest.main()
