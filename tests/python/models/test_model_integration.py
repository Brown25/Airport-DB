"""Integration tests: the airplane model routes against a real PostgreSQL database."""
import unittest

from tests import DatabaseTestCase


class ModelRoutesTest(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        for table in ["expert", "airplane", "airplane_model", "employee"]:
            self.query(f"DELETE FROM airport.{table}")
        self.query("INSERT INTO airport.airplane_model VALUES ('737', 180, 41000)")

    def post(self, action, model_number="737", capacity="", weight=""):
        return self.client.post(f"/models/{action}", data={
            "model_number": model_number, "capacity": capacity, "weight": weight})

    def models(self):
        return self.query("SELECT model_number, capacity, weight "
                          "FROM airport.airplane_model ORDER BY model_number")

    def assertRejected(self, response, message):
        self.assertEqual(response.status_code, 200)
        self.assertIn(message.encode(), response.data)
        self.assertEqual(self.models(), [("737", 180, 41000)])

    def test_add(self):
        response = self.post("add", "A320", "150", "42000")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.models(), [("737", 180, 41000), ("A320", 150, 42000)])

    def test_add_duplicate_keeps_what_was_typed(self):
        response = self.post("add", "737", "99", "500")
        self.assertRejected(response, "Model 737 already exists")
        self.assertIn(b'value="99"', response.data)

    def test_add_bad_number(self):
        response = self.post("add", "A320", "-5", "42000")
        self.assertRejected(response, "Capacity must be a whole number")

    def test_update_changes_only_the_filled_box(self):
        self.assertEqual(self.post("update", weight="45000").status_code, 302)
        self.assertEqual(self.models(), [("737", 180, 45000)])

    def test_update_bad_number(self):
        response = self.post("update", weight="1.5")
        self.assertRejected(response, "Weight must be a whole number")

    def test_unknown_model(self):
        for action in ["update", "delete"]:
            with self.subTest(action=action):
                self.assertRejected(self.post(action, "NOPE"), "Model NOPE not found")

    def test_delete(self):
        self.assertEqual(self.post("delete").status_code, 302)
        self.assertEqual(self.models(), [])

    def test_delete_is_blocked_by_airplanes_and_experts(self):
        self.query("INSERT INTO airport.airplane VALUES ('N1', '737'), ('N2', '737')")
        self.query("INSERT INTO airport.employee (ssn, name, password) VALUES ('123456789', 'Ada', 'x')")
        self.query("INSERT INTO airport.expert VALUES ('123456789', '737')")
        response = self.post("delete")
        self.assertRejected(response, "Cannot delete 737: it has 2 airplanes and 1 expert")
        self.assertEqual(self.query("SELECT COUNT(*) FROM airport.airplane"), [(2,)])

    def test_sql_injection_cannot_delete_every_model(self):
        self.assertRejected(self.post("delete", "' OR '1'='1"), "not found")


if __name__ == "__main__":
    unittest.main()
