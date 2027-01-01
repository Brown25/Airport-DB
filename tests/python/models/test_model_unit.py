"""Unit tests for the airplane model format rules. No database needed."""
import unittest

from tests import validate_model

VALID = {"model_number": "737", "capacity": "180", "weight": "41000"}


def errors_for(action="Add", **changes):
    return validate_model({**VALID, **changes}, action)


class ValidateModelTest(unittest.TestCase):
    def test_valid_model(self):
        self.assertEqual(errors_for(), [])

    def test_model_number_is_required(self):
        self.assertEqual(errors_for(model_number="   "), ["Model number is required"])

    def test_add_requires_capacity_and_weight(self):
        self.assertEqual(errors_for(capacity="", weight=" "),
                         ["Capacity is required", "Weight is required"])

    def test_update_allows_blank_capacity_and_weight(self):
        self.assertEqual(errors_for("Update", capacity="", weight=""), [])

    def test_whole_numbers_only(self):
        for value in ["-1", "1.5", "abc", "\u00b2"]:
            for action in ["Add", "Update"]:
                with self.subTest(value=value, action=action):
                    self.assertEqual(errors_for(action, capacity=value),
                                     ["Capacity must be a whole number, 0 or more"])

    def test_boundaries(self):
        self.assertEqual(errors_for(capacity="0", weight="2147483647"), [])
        self.assertEqual(errors_for(weight="2147483648"), ["Weight is too large"])

    def test_delete_needs_only_the_model_number(self):
        self.assertEqual(validate_model({"model_number": "737"}, "Delete"), [])


if __name__ == "__main__":
    unittest.main()
