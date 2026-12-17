"""Asset-free checks for the achievement initializer rule artifact."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

try:
    from . import build_achievement_initializer_rule as builder
except ImportError:
    import build_achievement_initializer_rule as builder

ARTIFACT = (
    Path(__file__).resolve().parents[1] / "config/achievement_initializer_rule.json"
)
ORDINALS = (
    Path(__file__).resolve().parents[1] / "config/achievement_completion_ordinals.json"
)


class AchievementInitializerRuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.document = json.loads(ARTIFACT.read_text(encoding="ascii"))

    def test_published_artifact_validates(self) -> None:
        self.assertEqual(builder.validate_artifact(self.document), [])

    def test_every_proven_sheet_id_has_a_parent_or_is_a_master(self) -> None:
        rows = json.loads(ORDINALS.read_text(encoding="ascii"))["rows"]
        parents = {int(key) for key in self.document["parents"]}
        masters = set(self.document["master_ids"])
        for row in rows:
            if row["status"] != "proven":
                continue
            achievement = row["achievement_id"]
            self.assertTrue(
                achievement in masters or achievement in parents, achievement
            )

    def test_known_parents(self) -> None:
        parents = self.document["parents"]
        self.assertEqual(parents["101"], 100)
        self.assertEqual(parents["201"], 200)
        self.assertNotIn("200", parents)

    def test_non_master_parent_is_refused(self) -> None:
        broken = copy.deepcopy(self.document)
        broken["parents"]["101"] = 101
        self.assertTrue(builder.validate_artifact(broken))

    def test_master_with_parent_is_refused(self) -> None:
        broken = copy.deepcopy(self.document)
        broken["parents"]["100"] = 200
        self.assertTrue(builder.validate_artifact(broken))


if __name__ == "__main__":
    unittest.main()
