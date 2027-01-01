"""Shared imports for the tests, and the hook that finds them."""
from pathlib import Path

import manager_app
from manager_app import hash_password, parse_float, validate_employee, verify_password

__all__ = [
    "manager_app",
    "hash_password",
    "parse_float",
    "validate_employee",
    "verify_password",
]


# The folders under tests/ have no __init__.py, so unittest won't search them
# on its own. It calls this function, which loads every test_*.py file.
def load_tests(loader, tests, pattern):
    root = Path(__file__).parent
    for path in sorted(root.rglob("test_*.py")):
        name = ".".join(path.relative_to(root.parent).with_suffix("").parts)
        tests.addTests(loader.loadTestsFromName(name))
    return tests
