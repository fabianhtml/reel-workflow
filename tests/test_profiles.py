from __future__ import annotations

import unittest

from reel_workflow.profiles import build_blueprint, list_profiles, load_profile


class ProfileTests(unittest.TestCase):
    def test_list_profiles(self) -> None:
        profiles = list_profiles()
        profile_ids = [profile.id for profile in profiles]

        self.assertIn("testimonial", profile_ids)
        self.assertIn("tutorial", profile_ids)
        self.assertIn("interview", profile_ids)
        self.assertIn("promotional", profile_ids)

    def test_build_blueprint(self) -> None:
        profile = load_profile("tutorial")
        blueprint = build_blueprint(profile, title="Tutorial de prueba")

        self.assertEqual(blueprint["title"], "Tutorial de prueba")
        self.assertEqual(blueprint["profile"]["id"], "tutorial")
        self.assertEqual(blueprint["sections"][0]["status"], "pending")
        self.assertGreater(len(blueprint["sections"]), 1)


if __name__ == "__main__":
    unittest.main()
