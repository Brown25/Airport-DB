"""Unit tests for the salary raise rule. No database needed."""
import unittest

from tests import validate_salary_raise

NOT_ABOVE_ZERO = ["Percentage must be a number above 0"]


def errors_for(percentage):
    return validate_salary_raise({"percentage": percentage})


class ValidateSalaryRaiseTest(unittest.TestCase):
    def test_valid(self):
        for value in ["0.01", "5", " 5.5 ", ".5", "25"]:
            with self.subTest(value=value):
                self.assertEqual(errors_for(value), [])

    def test_blank_negative_zero_and_text_are_rejected(self):
        for value in ["", "   ", "-5", "0", "0.001", "abc", "nan", "inf", "1e1", "\u00b2"]:
            with self.subTest(value=value):
                self.assertEqual(errors_for(value), NOT_ABOVE_ZERO)

    def test_limit(self):
        for value in ["25.01", "500"]:
            with self.subTest(value=value):
                self.assertEqual(errors_for(value), ["Percentage cannot be more than 25"])


if __name__ == "__main__":
    unittest.main()
