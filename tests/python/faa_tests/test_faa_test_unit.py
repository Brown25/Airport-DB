"""Unit tests for the FAA test format rules. No database needed."""
import unittest

from tests import validate_faa_test

VALID = {"test_number": "1", "name": "Brakes", "max_score": "100"}


def errors_for(action="Add", **changes):
    return validate_faa_test({**VALID, **changes}, action)


class ValidateFaaTestTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(errors_for(), [])

    def test_test_number_must_be_a_whole_number(self):
        for value in ["abc", "-1", "1.5", "2147483648"]:
            with self.subTest(value=value):
                self.assertEqual(errors_for(test_number=value),
                                 ["Test number must be a whole number"])

    def test_add_requires_every_field(self):
        self.assertEqual(errors_for(test_number=" ", name=" ", max_score=""),
                         ["Test number is required", "Name is required",
                          "Max score is required"])

    def test_max_score_must_be_above_zero(self):
        for value in ["0", "-1", "99.5", "abc"]:
            for action in ["Add", "Update"]:
                with self.subTest(value=value, action=action):
                    self.assertEqual(errors_for(action, max_score=value),
                                     ["Max score must be a whole number above 0"])
        self.assertEqual(errors_for(max_score="1"), [])

    def test_update_allows_blank_name_and_max_score(self):
        self.assertEqual(errors_for("Update", name="", max_score=""), [])

    def test_delete_needs_only_the_test_number(self):
        self.assertEqual(validate_faa_test({"test_number": "1"}, "Delete"), [])


if __name__ == "__main__":
    unittest.main()
