"""Integration tests: the airplane routes against a real PostgreSQL database."""
import unittest

from tests import DatabaseTestCase


class AirplaneRoutesTest(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        for table in ["test_event", "faa_test", "airplane", "airplane_model", "employee"]:
            self.query(f"DELETE FROM airport.{table}")
        self.query("INSERT INTO airport.airplane_model VALUES ('737', 180, 41000), ('A320', 150, 42000)")
        self.query("INSERT INTO airport.airplane VALUES ('N1', '737')")

    def post(self, action, **form):
        return self.client.post(f"/airplanes/{action}", data=form)

    def airplanes(self):
        return self.query("SELECT reg_number, model_number FROM airport.airplane ORDER BY reg_number")

    def add_test_result(self):
        self.query("INSERT INTO airport.employee (ssn, name, password) VALUES ('123456789', 'Ada', 'x')")
        self.query("INSERT INTO airport.faa_test VALUES (1, 'Brakes', 100)")
        self.query("INSERT INTO airport.test_event VALUES (1, '123456789', 'N1', '2026-01-01', NULL, 90)")

    def assertRejected(self, response, message):
        self.assertEqual(response.status_code, 200)
        self.assertIn(message.encode(), response.data)
        self.assertEqual(self.airplanes(), [("N1", "737")])

    def test_add(self):
        response = self.post("add", reg_number=" N2 ", model_number="A320")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.airplanes(), [("N1", "737"), ("N2", "A320")])

    def test_add_blank_registration(self):
        response = self.post("add", reg_number="   ", model_number="737")
        self.assertRejected(response, "Registration number is required")

    def test_add_duplicate_keeps_what_was_typed(self):
        response = self.post("add", reg_number="N1", model_number="A320")
        self.assertRejected(response, "Airplane N1 already exists")
        self.assertIn(b'value="N1"', response.data)
        self.assertIn(b'<option value="A320" selected>', response.data)

    def test_unknown_model(self):
        for action, reg in [("add", "N2"), ("update", "N1")]:
            with self.subTest(action=action):
                response = self.post(action, reg_number=reg, model_number="NOPE")
                self.assertRejected(response, "Model NOPE does not exist")

    def test_update(self):
        response = self.post("update", reg_number="N1", model_number="A320")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.airplanes(), [("N1", "A320")])

    def test_unknown_registration(self):
        for action in ["update", "delete"]:
            with self.subTest(action=action):
                response = self.post(action, reg_number="N9", model_number="737")
                self.assertRejected(response, "Airplane N9 not found")

    def test_delete(self):
        self.assertEqual(self.post("delete", reg_number="N1").status_code, 302)
        self.assertEqual(self.airplanes(), [])

    def test_delete_is_blocked_by_test_results(self):
        self.add_test_result()
        response = self.post("delete", reg_number="N1")
        self.assertRejected(response, "Cannot delete N1: it has 1 test result")
        self.assertEqual(self.query("SELECT COUNT(*) FROM airport.test_event"), [(1,)])

    # SQL injection: the ? placeholders must treat typed text as a value, never as SQL

    def test_injection_cannot_delete_or_update_every_airplane(self):
        for action in ["update", "delete"]:
            with self.subTest(action=action):
                response = self.post(action, reg_number="' OR '1'='1", model_number="A320")
                self.assertRejected(response, "not found")

    def test_injection_in_the_model_number_is_just_an_unknown_model(self):
        response = self.post("add", reg_number="N2", model_number="' OR '1'='1")
        self.assertRejected(response, "does not exist")

    def test_injection_on_add_is_stored_as_plain_text(self):
        attack = "N2'); DELETE FROM airport.airplane; --"
        response = self.post("add", reg_number=attack, model_number="737")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.airplanes(), [("N1", "737"), (attack, "737")])


if __name__ == "__main__":
    unittest.main()
