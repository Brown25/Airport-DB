"""Integration tests: the employee routes against a real PostgreSQL database.

Each run creates its own database, loads create_database.sql and drops it at the
end, so your data is never touched. Needs psql, and a DB_USER allowed to create
databases. DB_HOST, DB_PORT, DB_USER and DB_PASSWORD work as they do in the app.
"""
import os
import subprocess
import unittest
from pathlib import Path

import pyodbc

from tests import manager_app as app_module

SCHEMA_FILE = Path(__file__).resolve().parents[3] / "create_database.sql"
TEST_DB = f"airport_test_{os.getpid()}"
SSN = "123456789"


def psql(database, *args, search_path=None):
    env = {**os.environ, "PGPASSWORD": app_module.DB_PASSWORD}
    if search_path:
        env["PGOPTIONS"] = f"-c search_path={search_path}"
    subprocess.run(
        ["psql", "-q", "-v", "ON_ERROR_STOP=1", "-h", app_module.DB_HOST,
         "-p", app_module.DB_PORT, "-U", app_module.DB_USER, "-d", database, *args],
        env=env, check=True, capture_output=True,
    )


class EmployeeRoutesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        psql("postgres", "-c", f"CREATE DATABASE {TEST_DB}")
        cls.addClassCleanup(psql, "postgres", "-c", f"DROP DATABASE {TEST_DB} WITH (FORCE)")
        psql(TEST_DB, "-c", "CREATE SCHEMA airport")
        psql(TEST_DB, "-f", str(SCHEMA_FILE), search_path="airport")

        original_dsn = app_module.DSN
        app_module.DSN = original_dsn.replace(
            f"DATABASE={app_module.DB_NAME};", f"DATABASE={TEST_DB};")
        cls.addClassCleanup(setattr, app_module, "DSN", original_dsn)
        app_module.app.config["TESTING"] = True

    def setUp(self):
        self.query("DELETE FROM airport.employee")
        self.client = app_module.app.test_client()
        with self.client.session_transaction() as session:
            session["username"] = "999999999"

    def query(self, sql):
        cnxn = pyodbc.connect(app_module.DSN)
        try:
            cur = cnxn.cursor()
            cur.execute(sql)
            rows = [tuple(row) for row in cur.fetchall()] if cur.description else []
            cnxn.commit()
            return rows
        finally:
            cnxn.close()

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
