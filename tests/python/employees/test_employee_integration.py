"""Integration tests: the employee routes against a real PostgreSQL database."""
import unittest

from tests import DatabaseTestCase, manager_app as app_module

SSN = "123456789"


class EmployeeRoutesTest(DatabaseTestCase):
    def setUp(self):
        super().setUp()
        self.query("DELETE FROM airport.employee")

    def post(self, action, **fields):
        form = {"ssn": SSN, "name": "", "password": "", "address": "",
                "phone": "", "salary": "", "specialization": ""}
        form.update(fields)
        return self.client.post(f"/employee/{action}", data=form)

    def add_ada(self, **fields):
        return self.post("add", **{"name": "Ada Lovelace", "password": "engine1842",
                                   "salary": "5000", **fields})

    def employees(self):
        return self.query("SELECT ssn, name, salary FROM airport.employee")

    def test_login_is_required(self):
        response = app_module.app.test_client().get("/employee/add")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.location)

    def test_add_saves_employee_role_and_hashed_password(self):
        response = self.add_ada(specialization="Technician")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.employees(), [(SSN, "Ada Lovelace", 5000)])
        self.assertEqual(self.query("SELECT ssn FROM airport.technician"), [(SSN,)])
        (stored,), = self.query("SELECT password FROM airport.employee")
        self.assertEqual(stored, app_module.hash_password("engine1842"))

    def test_invalid_add_saves_nothing_and_keeps_what_was_typed(self):
        response = self.add_ada(ssn="123")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"SSN must be exactly 9 digits", response.data)
        self.assertIn(b'value="Ada Lovelace"', response.data)
        self.assertNotIn(b"engine1842", response.data)
        self.assertEqual(self.employees(), [])

    def test_duplicate_ssn_is_rejected(self):
        self.add_ada()
        response = self.add_ada(name="Grace Hopper")
        self.assertIn(b"An employee with that SSN already exists", response.data)
        self.assertEqual(self.employees(), [(SSN, "Ada Lovelace", 5000)])

    def test_update_changes_only_the_filled_fields(self):
        self.add_ada()
        self.assertEqual(self.post("update", salary="6000").status_code, 302)
        self.assertEqual(self.employees(), [(SSN, "Ada Lovelace", 6000)])

    def test_update_changes_the_role(self):
        self.add_ada(specialization="Technician")
        self.post("update", specialization="ATC")
        self.assertEqual(self.query("SELECT ssn FROM airport.technician"), [])
        self.assertEqual(self.query("SELECT ssn FROM airport.atc"), [(SSN,)])

    def test_delete_removes_employee_and_role(self):
        self.add_ada(specialization="Manager")
        self.assertEqual(self.post("delete").status_code, 302)
        self.assertEqual(self.employees(), [])
        self.assertEqual(self.query("SELECT ssn FROM airport.manager"), [])

    def test_unknown_ssn_shows_a_message(self):
        for action in ["update", "delete"]:
            with self.subTest(action=action):
                response = self.post(action)
                self.assertEqual(response.status_code, 200)
                self.assertIn(b"No employee with that SSN", response.data)

    @unittest.expectedFailure  # known gap: the text is dropped and NULL is saved
    def test_non_numeric_salary_is_rejected(self):
        self.add_ada(salary="lots")
        self.assertEqual(self.employees(), [])


if __name__ == "__main__":
    unittest.main()
