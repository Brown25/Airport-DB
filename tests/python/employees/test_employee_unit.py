"""Unit tests for the employee rules. No database needed."""
import unittest

from tests import hash_password, parse_float, validate_employee, verify_password

SSN_ERROR = "SSN must be exactly 9 digits"
NAME_LENGTH_ERROR = "Name must be 2 to 100 characters"
NAME_CHARS_ERROR = "Name may only contain letters, spaces, hyphens and apostrophes"
PASSWORD_LENGTH_ERROR = "Password must be 8 to 16 characters"
PASSWORD_CONTENT_ERROR = "Password must contain at least one letter and number"

VALID = {"ssn": "123456789", "name": "Ada Lovelace", "password": "engine1842"}


def errors_for(action="Add", **changes):
    return validate_employee({**VALID, **changes}, action)


class ValidateEmployeeTest(unittest.TestCase):
    def test_valid_employee(self):
        self.assertEqual(errors_for(), [])

    def test_ssn(self):
        for ssn in ["", "12345678", "1234567890", "12345678a", "123-45-678"]:
            with self.subTest(ssn=ssn):
                self.assertEqual(errors_for(ssn=ssn), [SSN_ERROR])

    def test_surrounding_spaces_are_ignored(self):
        self.assertEqual(errors_for(ssn=" 123456789 ", name="  Ada  "), [])

    def test_name_length_boundaries(self):
        for length, expected in [(1, [NAME_LENGTH_ERROR]), (2, []),
                                 (100, []), (101, [NAME_LENGTH_ERROR])]:
            with self.subTest(length=length):
                self.assertEqual(errors_for(name="a" * length), expected)

    def test_name_characters(self):
        for name in ["Anne-Marie O'Neil", "José Núñez"]:
            with self.subTest(name=name):
                self.assertEqual(errors_for(name=name), [])
        for name in ["R2D2", "Ada!", "<script>"]:
            with self.subTest(name=name):
                self.assertEqual(errors_for(name=name), [NAME_CHARS_ERROR])

    def test_password_length_boundaries(self):
        for length, expected in [(7, [PASSWORD_LENGTH_ERROR]), (8, []),
                                 (16, []), (17, [PASSWORD_LENGTH_ERROR])]:
            with self.subTest(length=length):
                password = "a1".ljust(length, "x")
                self.assertEqual(errors_for(password=password), expected)

    def test_password_needs_a_letter_and_a_number(self):
        for password in ["abcdefgh", "12345678"]:
            with self.subTest(password=password):
                self.assertEqual(errors_for(password=password), [PASSWORD_CONTENT_ERROR])

    def test_add_requires_name_and_password(self):
        self.assertEqual(errors_for(name="   ", password=""),
                         ["Name is required", "Password is required"])

    def test_update_and_delete_need_only_the_ssn(self):
        for action in ["Update", "Delete"]:
            with self.subTest(action=action):
                self.assertEqual(validate_employee({"ssn": "123456789"}, action), [])

    def test_update_still_checks_what_was_typed(self):
        self.assertEqual(errors_for("Update", name="x"), [NAME_LENGTH_ERROR])


class HelperTest(unittest.TestCase):
    def test_parse_float(self):
        self.assertEqual(parse_float("1200.50"), 1200.5)
        for value in ["", "abc", "-1", "1.2.3"]:
            with self.subTest(value=value):
                self.assertIsNone(parse_float(value))

    def test_password_hashing(self):
        hashed = hash_password("engine1842")
        self.assertNotEqual(hashed, "engine1842")
        self.assertTrue(verify_password("engine1842", hashed))
        self.assertFalse(verify_password("wrong1234", hashed))


if __name__ == "__main__":
    unittest.main()
