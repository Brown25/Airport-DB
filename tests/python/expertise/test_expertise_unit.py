"""Unit tests for the expertise format rules. No database needed."""
import unittest

from tests import validate_expertise

VALID = {"ssn": "123456789", "model_number": "737", "action": "add"}


def errors_for(**changes):
    return validate_expertise({**VALID, **changes})


class ValidateExpertiseTest(unittest.TestCase):
    def test_valid(self):
        for action in ["add", "remove"]:
            with self.subTest(action=action):
                self.assertEqual(errors_for(action=action), [])

    def test_ssn(self):
        for ssn in ["", "   ", "123", "12345678a"]:
            with self.subTest(ssn=ssn):
                self.assertEqual(errors_for(ssn=ssn), ["SSN must be exactly 9 digits"])

    def test_model_is_required(self):
        self.assertEqual(errors_for(model_number=" "), ["Model is required"])

    def test_unknown_action(self):
        self.assertEqual(errors_for(action="oops"), ["Choose Add or Remove"])


if __name__ == "__main__":
    unittest.main()
