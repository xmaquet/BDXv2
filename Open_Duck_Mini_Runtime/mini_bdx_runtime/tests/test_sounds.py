import unittest

from mini_bdx_runtime.sounds import expression_sound_names, is_system_sound


class SystemSoundTests(unittest.TestCase):
    def test_system_tokens_are_detected(self):
        self.assertTrue(is_system_sound("BLE_OKAY_mini_BDX.wav"))
        self.assertTrue(is_system_sound("WIFI_OKAY_mini_BDX.wav"))
        self.assertTrue(is_system_sound("WIFI_PROBLEM_mini_BDX.wav"))
        self.assertTrue(is_system_sound("ENERGY_PROBLEM_mini_BDX.wav"))

    def test_expression_sounds_are_kept(self):
        self.assertFalse(is_system_sound("happy1.wav"))
        self.assertFalse(is_system_sound("beep1.wav"))
        self.assertFalse(is_system_sound("motor.wav"))

    def test_expression_names_drop_system_files(self):
        names = expression_sound_names(
            [
                "happy1.wav",
                "BLE_OKAY_mini_BDX.wav",
                "WIFI_PROBLEM_mini_BDX.wav",
                "beep1.wav",
                "ENERGY_PROBLEM_mini_BDX.wav",
            ]
        )
        self.assertEqual(names, ["beep1.wav", "happy1.wav"])


if __name__ == "__main__":
    unittest.main()
