"""Integration tests: the salary raise route against a real PostgreSQL database."""
import unittest

from tests import DatabaseTestCase


class SalaryRoutesTest(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        self.query("DELETE FROM airport.employee")
        self.query("INSERT INTO airport.employee (ssn, name, password, salary) VALUES "
                   "('111111111', 'Ada', 'x', 1000), ('222222222', 'Bob', 'x', NULL)")

    def post(self, percentage, **options):
        return self.client.post("/update_salaries", data={"percentage": percentage}, **options)

    def salaries(self):
        return [row[0] for row in
                self.query("SELECT salary FROM airport.employee ORDER BY ssn")]

    def test_raise_shows_a_confirmation(self):
        response = self.post("10", follow_redirects=True)
        self.assertIn(b"Raised 1 salary by 10%", response.data)
        self.assertEqual(self.salaries(), [1100, None])

    def test_success_redirects(self):
        self.assertEqual(self.post("0.1").status_code, 302)
        self.assertEqual(self.salaries(), [1001, None])

    def test_rejected_input_changes_nothing_and_is_kept(self):
        for value in ["-5", "500", "0 OR 1=1"]:
            with self.subTest(value=value):
                response = self.post(value)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"Percentage", response.data)
                self.assertIn(f'value="{value}"'.encode(), response.data)
                self.assertEqual(self.salaries(), [1000, None])


if __name__ == "__main__":
    unittest.main()
