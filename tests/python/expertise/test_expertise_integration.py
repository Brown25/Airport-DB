"""Integration tests: the expertise route against a real PostgreSQL database."""
import unittest

from tests import DatabaseTestCase

TECH, CLERK = "111111111", "222222222"


class ExpertiseRoutesTest(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        for table in ["expert", "airplane_model", "employee"]:
            self.query(f"DELETE FROM airport.{table}")
        self.query("INSERT INTO airport.employee (ssn, name, password) VALUES "
                   f"('{TECH}', 'Ada', 'x'), ('{CLERK}', 'Bob', 'x')")
        self.query(f"INSERT INTO airport.technician VALUES ('{TECH}')")
        self.query("INSERT INTO airport.airplane_model VALUES ('737', 180, 41000)")

    def post(self, ssn=TECH, model_number="737", action="add"):
        return self.client.post("/expertise", data={
            "ssn": ssn, "model_number": model_number, "action": action})

    def expertise(self):
        return self.query("SELECT ssn, model_number FROM airport.expert")

    def assertRejected(self, response, message, unchanged):
        self.assertEqual(response.status_code, 200)
        self.assertIn(message.encode(), response.data)
        self.assertEqual(self.expertise(), unchanged)

    def test_add_and_remove(self):
        self.assertEqual(self.post().status_code, 302)
        self.assertEqual(self.expertise(), [(TECH, "737")])
        self.assertEqual(self.post(action="remove").status_code, 302)
        self.assertEqual(self.expertise(), [])

    def test_non_technician_or_unknown_ssn(self):
        for ssn in [CLERK, "999999999"]:
            with self.subTest(ssn=ssn):
                self.assertRejected(self.post(ssn), f"Employee {ssn} is not a technician", [])

    def test_unknown_model(self):
        self.assertRejected(self.post(model_number="NOPE"), "Model NOPE does not exist", [])

    def test_adding_twice_keeps_what_was_typed(self):
        self.post()
        response = self.post()
        self.assertRejected(response, f"{TECH} already has expertise in 737", [(TECH, "737")])
        self.assertIn(f'value="{TECH}"'.encode(), response.data)

    def test_removing_what_is_not_there(self):
        self.assertRejected(self.post(action="remove"), f"{TECH} has no expertise in 737", [])

    def test_old_record_for_a_non_technician_can_be_removed(self):
        self.query(f"INSERT INTO airport.expert VALUES ('{CLERK}', '737')")
        self.assertEqual(self.post(CLERK, action="remove").status_code, 302)
        self.assertEqual(self.expertise(), [])

    def test_sql_injection_is_rejected(self):
        self.post()
        response = self.post("' OR '1'='1", action="remove")
        self.assertRejected(response, "SSN must be exactly 9 digits", [(TECH, "737")])


if __name__ == "__main__":
    unittest.main()
