import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "enrich-index-metadata.py"
SPEC = importlib.util.spec_from_file_location("enrich_index_metadata", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class MetadataLabelTests(unittest.TestCase):
    def test_android_tv_launcher_manager_spacing(self):
        value = "Gestisci il launcher predefinito ."
        self.assertEqual(
            MODULE.add_platform_label(value, "Android TV"),
            "Gestisci il launcher predefinito. (Android TV)",
        )

    def test_fire_os_launcher_manager_spacing(self):
        value = "Gestisci il launcher predefinito ."
        self.assertEqual(
            MODULE.add_platform_label(value, "Fire OS 6, 7"),
            "Gestisci il launcher predefinito. (Fire OS 6, 7)",
        )

    def test_dual_platform_has_no_suffix(self):
        value = "App per Android TV e Fire OS."
        self.assertEqual(
            MODULE.add_platform_label(value, "Fire OS, Android TV"),
            "App.",
        )

    def test_existing_platform_note_is_replaced(self):
        self.assertEqual(
            MODULE.add_platform_label("App (Android TV)", "Fire OS"),
            "App (Fire OS)",
        )

    def test_beta_note_moves_after_terminal_period(self):
        self.assertEqual(
            MODULE.add_platform_label(
                "Cerca e guarda serie TV. (versione Beta)",
                "Android TV",
            ),
            "Cerca e guarda serie TV - versione Beta. (Android TV)",
        )

    def test_nonbreaking_and_zero_width_spaces_before_punctuation(self):
        value = "Launcher\u00a0\u200b."
        self.assertEqual(
            MODULE.add_platform_label(value, "Android TV"),
            "Launcher. (Android TV)",
        )

    def test_localized_dictionary_is_processed_recursively(self):
        value = {
            "it-IT": "Launcher predefinito .",
            "en-US": "Default launcher .",
        }
        self.assertEqual(
            MODULE.add_platform_label(value, "Android TV"),
            {
                "it-IT": "Launcher predefinito. (Android TV)",
                "en-US": "Default launcher. (Android TV)",
            },
        )

    def test_non_string_values_are_preserved(self):
        self.assertIsNone(MODULE.add_platform_label(None, "Android TV"))


if __name__ == "__main__":
    unittest.main()
