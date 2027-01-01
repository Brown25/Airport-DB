"""Unit tests for the airplane format rules. No database needed."""
import unittest

from tests import validate_airplane

REG_ERROR = "Registration number is required"
MODEL_ERROR = "Model is required"


class ValidateAirplaneTest(unittest.TestCase):
    def test_valid_airplane(self):
        for action in ["Add", "Update"]:
            with self.subTest(action=action):
                form = {"reg_number": "N123AB", "model_number": "737"}
                self.assertEqual(validate_airplane(form, action), [])

    def test_spaces_only_registration_is_rejected(self):
        form = {"reg_number": "   ", "model_number": "737"}
        self.assertEqual(validate_airplane(form, "Add"), [REG_ERROR])

    def test_blank_form_reports_both_fields(self):
        form = {"reg_number": "", "model_number": ""}
        self.assertEqual(validate_airplane(form, "Add"), [REG_ERROR, MODEL_ERROR])

    def test_delete_needs_only_the_registration(self):
        self.assertEqual(validate_airplane({"reg_number": "N1"}, "Delete"), [])


if __name__ == "__main__":
    unittest.main()
