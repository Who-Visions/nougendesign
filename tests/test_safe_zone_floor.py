import unittest

from tools.safe_zones import check_design


def spec(x, y, **overrides):
    tokens = {"--canvas-w": "1080", "--canvas-h": "1920",
              "--nameplate-x": str(x), "--nameplate-y": str(y)}
    tokens.update(overrides)
    return {"tokens": tokens}


class PlatformSafeZoneFloorTest(unittest.TestCase):
    def test_zero_left_margin_cannot_relax_floor(self):
        result = check_design(spec(20, 500, **{"--safe-left": "0"}))
        self.assertTrue(result["checked"])
        self.assertFalse(result["passed"])
        self.assertIn("left", result["findings"][0])

    def test_button_overrides_cannot_shrink_exclusion(self):
        for overrides in ({"--safe-button-x": "1000", "--safe-button-y": "1100"},
                          {"--safe-button-x": "750", "--safe-button-y": "1100"},
                          {"--safe-button-x": "1000", "--safe-button-y": "800"}):
            with self.subTest(overrides=overrides):
                result = check_design(spec(800, 900, **overrides))
                self.assertFalse(result["passed"])
                self.assertIn("button-column", result["findings"][0])

    def test_custom_left_and_single_button_threshold_can_tighten(self):
        self.assertTrue(check_design(spec(150, 500))["passed"])
        self.assertFalse(check_design(spec(150, 500, **{"--safe-left": "160"}))["passed"])
        self.assertTrue(check_design(spec(760, 900))["passed"])
        self.assertFalse(check_design(spec(760, 900, **{"--safe-button-x": "750"}))["passed"])

    def test_nonfinite_override_does_not_crash_or_weaken_floor(self):
        self.assertFalse(check_design(spec(20, 500, **{"--safe-left": "inf"}))["passed"])
