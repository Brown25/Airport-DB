"""Integration tests: the FAA test routes against a real PostgreSQL database."""
import unittest

from tests import DatabaseTestCase


class FaaTestRoutesTest(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        for table in ["test_event", "faa_test", "airplane", "airplane_model", "employee"]:
            self.query(f"DELETE FROM airport.{table}")
        self.query("INSERT INTO airport.faa_test VALUES (1, 'Brakes', 100)")

    def post(self, action, test_number="1", name="", max_score=""):
        return self.client.post(f"/faa_tests/{action}", data={
            "test_number": test_number, "name": name, "max_score": max_score})

    def faa_tests(self):
        return self.query("SELECT test_number, name, max_score "
                          "FROM airport.faa_test ORDER BY test_number")

    def assertRejected(self, response, message):
        self.assertEqual(response.status_code, 200)
        self.assertIn(message.encode(), response.data)
        self.assertEqual(self.faa_tests(), [(1, "Brakes", 100)])

    def test_add(self):
        self.assertEqual(self.post("add", "2", "Engine", "50").status_code, 302)
        self.assertEqual(self.faa_tests(), [(1, "Brakes", 100), (2, "Engine", 50)])

    def test_add_duplicate_keeps_what_was_typed(self):
        response = self.post("add", "1", "Engine", "50")
        self.assertRejected(response, "Test 1 already exists")
        self.assertIn(b'value="Engine"', response.data)

    def test_add_bad_input(self):
        self.assertRejected(self.post("add", "abc", "Engine", "50"),
                            "Test number must be a whole number")

    def test_update_changes_only_the_filled_box(self):
        self.assertEqual(self.post("update", max_score="80").status_code, 302)
        self.assertEqual(self.faa_tests(), [(1, "Brakes", 80)])

    def test_unknown_test(self):
        for action in ["update", "delete"]:
            with self.subTest(action=action):
                self.assertRejected(self.post(action, "77"), "Test 77 not found")

    def test_delete(self):
        self.assertEqual(self.post("delete").status_code, 302)
        self.assertEqual(self.faa_tests(), [])

    def test_delete_is_blocked_by_results(self):
        self.query("INSERT INTO airport.employee (ssn, name, password) VALUES ('123456789', 'Ada', 'x')")
        self.query("INSERT INTO airport.airplane_model VALUES ('737', 180, 41000)")
        self.query("INSERT INTO airport.airplane VALUES ('N1', '737')")
        self.query("INSERT INTO airport.test_event VALUES (1, '123456789', 'N1', '2026-01-01', NULL, 90)")
        self.assertRejected(self.post("delete"), "Cannot delete test 1: it has 1 result")

    def test_sql_injection_is_rejected(self):
        self.assertRejected(self.post("delete", "1 OR 1=1"),
                            "Test number must be a whole number")


if __name__ == "__main__":
    unittest.main()
