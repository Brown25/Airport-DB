"""Shared imports and database setup for the tests, and the hook that finds them."""
import os
import subprocess
import unittest
from pathlib import Path

import pyodbc

import manager_app
from manager_app import (hash_password, parse_float, validate_airplane,
                         validate_employee, validate_model,
                         verify_password,
                         validate_faa_test,
                         validate_salary_raise,
                         validate_expertise)

__all__ = [
    "DatabaseTestCase",
    "manager_app",
    "hash_password",
    "parse_float",
    "validate_airplane",
    "validate_employee",
    "validate_model",
    "verify_password",
    "validate_faa_test",
    "validate_salary_raise",
    "validate_expertise",
]

SCHEMA_FILE = Path(__file__).resolve().parents[1] / "create_database.sql"


def psql(database, *args, search_path=None):
    env = {**os.environ, "PGPASSWORD": manager_app.DB_PASSWORD}
    if search_path:
        env["PGOPTIONS"] = f"-c search_path={search_path}"
    subprocess.run(
        ["psql", "-q", "-v", "ON_ERROR_STOP=1", "-h", manager_app.DB_HOST,
         "-p", manager_app.DB_PORT, "-U", manager_app.DB_USER, "-d", database, *args],
        env=env, check=True, capture_output=True,
    )


class DatabaseTestCase(unittest.TestCase):
    """Base class for tests that need PostgreSQL.

    Each test class gets its own database, loaded from create_database.sql and
    dropped at the end, so your data is never touched. Needs psql, and a DB_USER
    allowed to create databases. DB_HOST, DB_PORT, DB_USER and DB_PASSWORD work
    as they do in the app. Each test starts logged in.
    """

    @classmethod
    def setUpClass(cls):
        # One name per class: a pooled connection to a dropped database can't be reused
        test_db = f"airport_test_{os.getpid()}_{cls.__name__.lower()}"
        psql("postgres", "-c", f"CREATE DATABASE {test_db}")
        cls.addClassCleanup(psql, "postgres", "-c", f"DROP DATABASE {test_db} WITH (FORCE)")
        psql(test_db, "-c", "CREATE SCHEMA airport")
        psql(test_db, "-f", str(SCHEMA_FILE), search_path="airport")

        original_dsn = manager_app.DSN
        manager_app.DSN = original_dsn.replace(
            f"DATABASE={manager_app.DB_NAME};", f"DATABASE={test_db};")
        cls.addClassCleanup(setattr, manager_app, "DSN", original_dsn)
        manager_app.app.config["TESTING"] = True

    def setUp(self):
        self.client = manager_app.app.test_client()
        with self.client.session_transaction() as session:
            session["username"] = "999999999"

    def query(self, sql):
        cnxn = pyodbc.connect(manager_app.DSN)
        try:
            cur = cnxn.cursor()
            cur.execute(sql)
            rows = [tuple(row) for row in cur.fetchall()] if cur.description else []
            cnxn.commit()
            return rows
        finally:
            cnxn.close()


# The folders under tests/ have no __init__.py, so unittest won't search them
# on its own. It calls this function, which loads every test_*.py file.
def load_tests(loader, tests, pattern):
    root = Path(__file__).parent
    for path in sorted(root.rglob("test_*.py")):
        name = ".".join(path.relative_to(root.parent).with_suffix("").parts)
        tests.addTests(loader.loadTestsFromName(name))
    return tests
