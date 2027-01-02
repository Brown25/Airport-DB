import os
import pyodbc
import hashlib
import re
from functools import wraps
from flask import Flask, session, request, render_template, redirect, url_for, flash

# Define the DSN for the ODBC connection to the PostgreSQL database.
# Each setting can be overridden with an environment variable (used by Docker and CLI).
# The defaults match the original local setup, so running without any variables still works.

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "airport")
DB_USER = os.environ.get("DB_USER", "rorybrown-bptech") # when a user install postgresql@14 Postgres creates one superuser role named after the Mac account that ran it
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

# Web server settings. Locally the defaults are safe (only this machine, debug on).
# The Dockerfile sets APP_HOST=0.0.0.0 (so the published port works) and APP_DEBUG=0.
APP_HOST = os.environ.get("APP_HOST", "127.0.0.1")
APP_PORT = os.environ.get("APP_PORT", "5001")
APP_DEBUG = os.environ.get("APP_DEBUG", "1") == "1"

DSN = (
    "DRIVER=PostgreSQL Unicode;"
    f"SERVER={DB_HOST};"
    f"PORT={DB_PORT};"
    f"DATABASE={DB_NAME};"
    f"UID={DB_USER};"
    f"PWD={DB_PASSWORD};"
)


app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper

# helper functions
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed):
    return hash_password(password) == hashed


def parse_float(value):
    return float(value) if value.replace('.', '', 1).isdigit() else None


def parse_int(value):
    return int(value) if value.isdigit() else None


def validate_employee(form, action):
    errors = []
    # 1. Read the submitted values
    ssn = form.get('ssn', '').strip()
    name = form.get('name','').strip()
    password = form.get('password','').strip()

    # 2. SSN: exactly 9 digits
    if not ssn.isdigit() or len(ssn) != 9:
        errors.append("SSN must be exactly 9 digits")

    # 3. Name: required on Add; if typed, check length and characters
    if not name:
        if action == 'Add':
            errors.append('Name is required')
    elif len(name) < 2 or len(name) > 100:
        errors.append("Name must be 2 to 100 characters")
    elif not re.fullmatch(r"[A-Za-zÀ-ÿ\s'-]+", name):
        errors.append("Name may only contain letters, spaces, hyphens and apostrophes")

    # 4. Password: required on Add; if typed, check length and content
    if not password:
        if action == 'Add':
            errors.append("Password is required")
    elif len(password) < 8 or len(password) > 16:
         errors.append("Password must be 8 to 16 characters")
    elif not re.search(r"^(?=.*[a-zA-Z])(?=.*\d)", password):
         errors.append("Password must contain at least one letter and number")

    # 5. Return the messages (an empty list means valid)
    return errors

def employee_exists(ssn):
    # 1. Open a connection
    cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
    # 2. Look for the SSN
    cur.execute("SELECT 1 FROM airport.employee WHERE ssn=?", (ssn,))
    row = cur.fetchone()
    row_returned = bool(row)
    # 3. Close the connection
    cur.close()
    cnxn.close()
    # 4. Return True or False
    return row_returned

def validate_airplane(form, action):
    errors = []
    if not form.get('reg_number', '').strip():
        errors.append("Registration number is required")
    # The Delete form has no model field
    if action != 'Delete' and not form.get('model_number', '').strip():
        errors.append("Model is required")
    return errors


def row_exists(sql, params):
    # connects to the db using the settings in DSN,
    #then creates a cursor an object used to send SQL commands the DSN db
    cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
    cur.execute(sql, params)
    found = cur.fetchone() is not None
    cnxn.close()
    return found


def airplane_exists(reg_number):
    return row_exists("SELECT 1 FROM airport.airplane WHERE reg_number=?", (reg_number,))


def model_exists(model_number):
    return row_exists("SELECT 1 FROM airport.airplane_model WHERE model_number=?", (model_number,))


def count_rows(sql, params):
    cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
    cur.execute(sql, params)
    count = cur.fetchone()[0]
    cnxn.close()
    return count


def count_test_results(reg_number):
    return count_rows("SELECT COUNT(*) FROM airport.test_event WHERE reg_number=?", (reg_number,))


MAX_INTEGER = 2147483647  # the largest value a PostgreSQL INTEGER column holds


def validate_model(form, action):
    errors = []
    if not form.get('model_number', '').strip():
        errors.append("Model number is required")
    # The Delete form has only the model number
    if action == 'Delete':
        return errors

    for field, label in [('capacity', 'Capacity'), ('weight', 'Weight')]:
        value = form.get(field, '').strip()
        if not value:
            if action == 'Add':
                errors.append(f"{label} is required")
        elif not value.isdecimal():
            errors.append(f"{label} must be a whole number, 0 or more")
        elif int(value) > MAX_INTEGER:
            errors.append(f"{label} is too large")
    return errors


def model_dependents(model_number):
    """Describe the records that block deleting a model, such as ['2 airplanes']."""
    found = []
    for table, noun in [('airplane', 'airplane'), ('expert', 'expert')]:
        count = count_rows(f"SELECT COUNT(*) FROM airport.{table} WHERE model_number=?",
                           (model_number,))
        if count:
            found.append(f"{count} {noun}" if count == 1 else f"{count} {noun}s")
    return found


def validate_faa_test(form, action):
    errors = []
    test_number = form.get('test_number', '').strip()
    if not test_number:
        errors.append("Test number is required")
    elif not test_number.isdecimal() or int(test_number) > MAX_INTEGER:
        errors.append("Test number must be a whole number")
    # The Delete form has only the test number
    if action == 'Delete':
        return errors

    if action == 'Add' and not form.get('name', '').strip():
        errors.append("Name is required")

    max_score = form.get('max_score', '').strip()
    if not max_score:
        if action == 'Add':
            errors.append("Max score is required")
    elif not max_score.isdecimal() or not 0 < int(max_score) <= MAX_INTEGER:
        errors.append("Max score must be a whole number above 0")
    return errors


def faa_test_exists(test_number):
    return row_exists("SELECT 1 FROM airport.faa_test WHERE test_number=?", (test_number,))


def count_faa_results(test_number):
    return count_rows("SELECT COUNT(*) FROM airport.test_event WHERE test_number=?", (test_number,))


MAX_RAISE_PERCENT = 25


def validate_salary_raise(form):
    value = form.get('percentage', '').strip()
    # Digits with an optional decimal point: rejects blank, negative, text, "nan" and "1e3"
    if not re.fullmatch(r"\d+(\.\d*)?|\.\d+", value) or round(float(value), 2) <= 0:
        return ["Percentage must be a number above 0"]
    if float(value) > MAX_RAISE_PERCENT:
        return [f"Percentage cannot be more than {MAX_RAISE_PERCENT}"]
    return []


def validate_expertise(form):
    errors = []
    ssn = form.get('ssn', '').strip()
    if not ssn.isdecimal() or len(ssn) != 9:
        errors.append("SSN must be exactly 9 digits")
    if not form.get('model_number', '').strip():
        errors.append("Model is required")
    # Anything other than "add" used to remove expertise
    if form.get('action') not in ('add', 'remove'):
        errors.append("Choose Add or Remove")
    return errors


def technician_exists(ssn):
    return row_exists("SELECT 1 FROM airport.technician WHERE ssn=?", (ssn,))


def expertise_exists(ssn, model_number):
    return row_exists("SELECT 1 FROM airport.expert WHERE ssn=? AND model_number=?",
                      (ssn, model_number))


def get_employees():
    # 1. Connect to the database using pyodbc and DSN.
    # 2. Retrieve employees with their roles (Manager, Technician, ATC) or blank.
    # 3. Close the connection and return the result.

    employees = []
    try:
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()


        cursor.execute('''
            SELECT 
                e.ssn, e.name, e.address, e.phone, e.salary,
                CASE 
                    WHEN m.ssn IS NOT NULL THEN 'Manager'
                    WHEN t.ssn IS NOT NULL THEN 'Technician'
                    WHEN a.ssn IS NOT NULL THEN 'ATC'
                    ELSE ''
                END AS specialization
            FROM airport.employee e
            LEFT JOIN airport.manager m ON e.ssn = m.ssn
            LEFT JOIN airport.technician t ON e.ssn = t.ssn
            LEFT JOIN airport.atc a ON e.ssn = a.ssn
        ''')

        for row in cursor.fetchall():
            # employees.html reads columns by position: SSN, Name, Address, Phone, Salary, Role
            employees.append((row.ssn, row.name, row.address, row.phone,
                              row.salary, row.specialization))

    except Exception as e:
        print(f"Error in get_employees: {e}")
    finally:
        cnxn.close()
        # Ensure the connection is closed even if an error occurs
    return employees


def get_airplane_models():
    cnxn = pyodbc.connect(DSN)
    cursor = cnxn.cursor()
    # models.html reads columns by position (model number, capacity, weight) and
    # airplanes.html uses model[0] for its dropdown, so return full rows, not bare strings.
    cursor.execute('''
        SELECT model_number, capacity, weight
        FROM airport.airplane_model
        ORDER BY model_number
    ''')
    models = [tuple(row) for row in cursor.fetchall()]
    cnxn.close()
    return models


def get_airplanes():
    # 1. Connect to the database
    # 2. Retrieve all airplanes (reg_number, model_number)
    # 3. Close the connection
    cnxn = pyodbc.connect(DSN)
    cursor = cnxn.cursor()
    cursor.execute('''
        SELECT reg_number, model_number
        FROM airport.airplane
    ''')
    airplanes = [(r.reg_number, r.model_number) for r in cursor.fetchall()]
    cnxn.close()
    return airplanes


def get_faa_tests():
    cnxn = pyodbc.connect(DSN)
    cursor = cnxn.cursor()
    cursor.execute('''
        SELECT test_number, name, max_score
        FROM airport.faa_test
    ''')
    faa_tests = [(r.test_number, r.name, r.max_score) for r in cursor.fetchall()]
    cnxn.close()
    return faa_tests


def get_airworthiness_tests():
    cnxn = pyodbc.connect(DSN)
    cursor = cnxn.cursor()
    cursor.execute('''
        SELECT test_number, ssn, reg_number, date, duration, score
        FROM airport.test_event
    ''')
    tests = [(r.test_number, r.ssn, r.reg_number, r.date, r.duration, r.score)
             for r in cursor.fetchall()]
    cnxn.close()
    return tests


@app.route('/')
@login_required
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        # 1. Connect to the DB and create cursor object to execuet SQL queries
        # 2. Select manager based on SSN and retrieve the password
        # 3. Close the connection
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('''
            SELECT e.password
            FROM airport.employee e
            JOIN airport.manager m ON e.ssn = m.ssn
            WHERE e.ssn = ?
        ''', (username,))
        user = cursor.fetchone()
        cnxn.close()

        if user and verify_password(password, user[0]):
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', message="Authentication error!")

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


@app.route('/employee/add', methods=['GET', 'POST'])
@login_required
def employee_add():
    employees = get_employees()

    if request.method == 'POST':
        # 1. Read the form values
        ssn = request.form['ssn'].strip()
        name = request.form['name'].strip() or None
        password = request.form['password'].strip() or None
        address = request.form['address'].strip() or None
        phone = request.form['phone'].strip() or None
        salary = request.form['salary'].strip()
        password_hashed = hash_password(password) if password else None
        specialization = request.form.get('specialization')
        salary = parse_float(salary)
       
        # 2. Check the format rules
        errors =  validate_employee(request.form,'Add')
        if errors:
            return render_template('employees.html', employees=employees, action='Add', errors=errors)
        # 3. Reject a duplicate SSN
        if employee_exists(ssn):
            return render_template('employees.html', employees=employees, action='Add', errors=["An employee with that SSN already exists"])

        # 4. Connect to the database
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        # 5. Insert the new employee
        cur.execute('''
            INSERT INTO airport.employee
              (ssn,name,password,address,phone,salary)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (ssn, name, password_hashed, address, phone, salary))
        # 6. Assign the specialization
        if specialization == 'Manager':
            cur.execute("INSERT INTO airport.manager(ssn) VALUES(?)", (ssn,))
        elif specialization == 'Technician':
            cur.execute("INSERT INTO airport.technician(ssn) VALUES(?)", (ssn,))
        elif specialization == 'ATC':
            cur.execute("INSERT INTO airport.atc(ssn) VALUES(?)", (ssn,))
        # 7. Save, close and redirect
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('employee_add'))

    return render_template('employees.html', employees=employees, action='Add')


@app.route('/employee/update', methods=['GET', 'POST'])
@login_required
def employee_update():
    employees = get_employees()

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        name = request.form['name'].strip() or None
        password = request.form['password'].strip() or None
        address = request.form['address'].strip() or None
        phone = request.form['phone'].strip() or None
        salary = parse_float(request.form['salary'].strip())
        specialization = request.form.get('specialization')
        password_hashed = hash_password(password) if password else None

          # 1. Check the format rules
        errors = validate_employee(request.form, 'Update')
        if errors:
            return render_template('employees.html', employees=employees, action='Update', errors=errors)

        # 2. Reject an SSN that doesn't exist
        if not employee_exists(ssn):
            return render_template('employees.html', employees=employees, action='Update', errors=["No employee with that SSN"])

        # 3. Connect to the database
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()

        # 4. Update only the non-empty fields
        fields, params = [], []
        if name:
            fields.append("name=?");     params.append(name)
        if password_hashed:
            fields.append("password=?"); params.append(password_hashed)
        if address:
            fields.append("address=?");  params.append(address)
        if phone:
            fields.append("phone=?");    params.append(phone)
        if salary is not None:
            fields.append("salary=?");   params.append(salary)
        if fields:
            sql = f"UPDATE airport.employee SET {','.join(fields)} WHERE ssn=?"
            cur.execute(sql, (*params, ssn))

        # 5. Reset the specialization only when a role was chosen
        if specialization:
            cur.execute("DELETE FROM airport.manager WHERE ssn=?", (ssn,))
            cur.execute("DELETE FROM airport.technician WHERE ssn=?", (ssn,))
            cur.execute("DELETE FROM airport.atc WHERE ssn=?", (ssn,))
            if specialization == 'Manager':
                cur.execute("INSERT INTO airport.manager(ssn) VALUES(?)", (ssn,))
            elif specialization == 'Technician':
                cur.execute("INSERT INTO airport.technician(ssn) VALUES(?)", (ssn,))
            elif specialization == 'ATC':
                cur.execute("INSERT INTO airport.atc(ssn) VALUES(?)", (ssn,))

        # 6. Save, close and redirect
        cnxn.commit()
        cnxn.close()

        return redirect(url_for('employee_update'))

    return render_template('employees.html', employees=employees, action='Update')


@app.route('/employee/delete', methods=['GET', 'POST'])
@login_required
def employee_delete():
    employees = get_employees()

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        errors = validate_employee(request.form, 'Delete')
        if errors:
            return render_template('employees.html', employees=employees, action='Delete', errors=errors)
        
        if not employee_exists(ssn):
            return render_template('employees.html', employees=employees, action='Delete', errors=["No employee with that SSN"])
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        # Delete specializations first
        cur.execute("DELETE FROM airport.manager WHERE ssn=?", (ssn,))
        cur.execute("DELETE FROM airport.technician WHERE ssn=?", (ssn,))
        cur.execute("DELETE FROM airport.atc WHERE ssn=?", (ssn,))
        # Then delete employee
        cur.execute("DELETE FROM airport.employee WHERE ssn=?", (ssn,))
        cnxn.commit()
        cnxn.close()

        return redirect(url_for('employee_delete'))

    return render_template('employees.html', employees=employees, action='Delete')


def expertise_page(errors=None):
    cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
    # Fetch technicians + existing expertise
    cur.execute('''
      SELECT t.ssn, e.name,
        (SELECT string_agg(x.model_number, ',')
         FROM airport.expert x WHERE x.ssn=t.ssn)
      FROM airport.technician t
      JOIN airport.employee e ON e.ssn=t.ssn
    ''')
    technicians = [(t[0], t[1], t[2] or '') for t in cur.fetchall()]
    cnxn.close()
    return render_template('expertise.html',
                           technicians=technicians,
                           models=get_airplane_models(),
                           errors=errors)


@app.route('/expertise', methods=['GET', 'POST'])
@login_required
def expertise():
    if request.method == 'POST':
        ssn = request.form.get('ssn', '').strip()
        model_number = request.form.get('model_number', '').strip()
        action = request.form.get('action')

        errors = validate_expertise(request.form)
        if not errors:
            exists = expertise_exists(ssn, model_number)
            # A record saved for a non-technician can still be removed
            if not technician_exists(ssn) and not (action == 'remove' and exists):
                errors.append(f"Employee {ssn} is not a technician")
            elif not model_exists(model_number):
                errors.append(f"Model {model_number} does not exist")
            elif action == 'add' and exists:
                errors.append(f"{ssn} already has expertise in {model_number}")
            elif action == 'remove' and not exists:
                errors.append(f"{ssn} has no expertise in {model_number}")
        if errors:
            return expertise_page(errors)

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        if action == 'add':
            cur.execute("INSERT INTO airport.expert(ssn,model_number) VALUES(?,?)",
                        (ssn, model_number))
        else:
            cur.execute("DELETE FROM airport.expert WHERE ssn=? AND model_number=?",
                        (ssn, model_number))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('expertise'))

    return expertise_page()


@app.route('/update_salaries', methods=['GET', 'POST'])
@login_required
def update_salaries():
    if request.method == 'POST':
        errors = validate_salary_raise(request.form)
        if errors:
            return render_template('salary.html', errors=errors)

        percentage = round(float(request.form['percentage'].strip()), 2)
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        # CAST: the ODBC driver sends the float as text, and PostgreSQL otherwise
        # infers "integer" from "1 + ?" and rejects values like 0.1.
        cur.execute("UPDATE airport.employee SET salary = salary * (1 + CAST(? AS NUMERIC)) "
                    "WHERE salary IS NOT NULL",
                    (percentage / 100,))
        count = cur.rowcount
        cnxn.commit()
        cnxn.close()

        noun = "salary" if count == 1 else "salaries"
        flash(f"Raised {count} {noun} by {percentage:g}%")
        # Redirect so that a refresh can't apply the raise twice
        return redirect(url_for('update_salaries'))

    return render_template('salary.html')


def models_page(action, errors=None):
    return render_template('models.html',
                           models=get_airplane_models(),
                           action=action,
                           errors=errors)


@app.route('/models/add', methods=['GET', 'POST'])
@login_required
def model_add():
    if request.method == 'POST':
        model_number = request.form.get('model_number', '').strip()

        errors = validate_model(request.form, 'Add')
        if not errors and model_exists(model_number):
            errors.append(f"Model {model_number} already exists")
        if errors:
            return models_page('Add', errors)

        capacity = parse_int(request.form['capacity'].strip())
        weight = parse_int(request.form['weight'].strip())
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute(
            "INSERT INTO airport.airplane_model(model_number,capacity,weight) VALUES(?,?,?)",
            (model_number, capacity, weight)
        )
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('model_add'))

    return models_page('Add')


@app.route('/models/update', methods=['GET', 'POST'])
@login_required
def model_update():
    if request.method == 'POST':
        model_number = request.form.get('model_number', '').strip()

        errors = validate_model(request.form, 'Update')
        if not errors and not model_exists(model_number):
            errors.append(f"Model {model_number} not found")
        if errors:
            return models_page('Update', errors)

        # A blank box means "leave this value as it is"
        capacity = parse_int(request.form.get('capacity', '').strip())
        weight = parse_int(request.form.get('weight', '').strip())
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        if capacity is not None:
            cur.execute("UPDATE airport.airplane_model SET capacity=? WHERE model_number=?",
                        (capacity, model_number))
        if weight is not None:
            cur.execute("UPDATE airport.airplane_model SET weight=? WHERE model_number=?",
                        (weight, model_number))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('model_update'))

    return models_page('Update')


@app.route('/models/delete', methods=['GET', 'POST'])
@login_required
def model_delete():
    if request.method == 'POST':
        model_number = request.form.get('model_number', '').strip()

        errors = validate_model(request.form, 'Delete')
        if not errors:
            if not model_exists(model_number):
                errors.append(f"Model {model_number} not found")
            else:
                dependents = model_dependents(model_number)
                if dependents:
                    errors.append(f"Cannot delete {model_number}: it has {' and '.join(dependents)}")
        if errors:
            return models_page('Delete', errors)

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("DELETE FROM airport.airplane_model WHERE model_number=?",
                    (model_number,))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('model_delete'))

    return models_page('Delete')


def airplanes_page(action, errors=None):
    return render_template('airplanes.html',
                           airplanes=get_airplanes(),
                           models=get_airplane_models(),
                           action=action,
                           errors=errors)


@app.route('/airplanes/add', methods=['GET', 'POST'])
@login_required
def airplane_add():
    if request.method == 'POST':
        reg_number = request.form.get('reg_number', '').strip()
        model_number = request.form.get('model_number', '').strip()

        errors = validate_airplane(request.form, 'Add')
        if not errors:
            if airplane_exists(reg_number):
                errors.append(f"Airplane {reg_number} already exists")
            if not model_exists(model_number):
                errors.append(f"Model {model_number} does not exist")
        if errors:
            return airplanes_page('Add', errors)

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("INSERT INTO airport.airplane(reg_number,model_number) VALUES(?,?)",
                    (reg_number, model_number))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('airplane_add'))

    return airplanes_page('Add')


@app.route('/airplanes/update', methods=['GET', 'POST'])
@login_required
def airplane_update():
    if request.method == 'POST':
        reg_number = request.form.get('reg_number', '').strip()
        model_number = request.form.get('model_number', '').strip()

        errors = validate_airplane(request.form, 'Update')
        if not errors:
            if not airplane_exists(reg_number):
                errors.append(f"Airplane {reg_number} not found")
            if not model_exists(model_number):
                errors.append(f"Model {model_number} does not exist")
        if errors:
            return airplanes_page('Update', errors)

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("UPDATE airport.airplane SET model_number=? WHERE reg_number=?",
                    (model_number, reg_number))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('airplane_update'))

    return airplanes_page('Update')


@app.route('/airplanes/delete', methods=['GET', 'POST'])
@login_required
def airplane_delete():
    if request.method == 'POST':
        reg_number = request.form.get('reg_number', '').strip()

        errors = validate_airplane(request.form, 'Delete')
        if not errors:
            if not airplane_exists(reg_number):
                errors.append(f"Airplane {reg_number} not found")
            else:
                results = count_test_results(reg_number)
                if results:
                    noun = "test result" if results == 1 else "test results"
                    errors.append(f"Cannot delete {reg_number}: it has {results} {noun}")
        if errors:
            return airplanes_page('Delete', errors)

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("DELETE FROM airport.airplane WHERE reg_number=?",
                    (reg_number,))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('airplane_delete'))

    return airplanes_page('Delete')


def faa_tests_page(action, errors=None):
    return render_template('faa_tests.html',
                           faa_tests=get_faa_tests(),
                           action=action,
                           errors=errors)


@app.route('/faa_tests/add', methods=['GET', 'POST'])
@login_required
def faa_test_add():
    if request.method == 'POST':
        test_number = request.form.get('test_number', '').strip()

        errors = validate_faa_test(request.form, 'Add')
        if not errors and faa_test_exists(test_number):
            errors.append(f"Test {test_number} already exists")
        if errors:
            return faa_tests_page('Add', errors)

        name = request.form['name'].strip()
        max_score = parse_int(request.form['max_score'].strip())
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("INSERT INTO airport.faa_test(test_number,name,max_score) VALUES(?,?,?)",
                    (test_number, name, max_score))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('faa_test_add'))

    return faa_tests_page('Add')


@app.route('/faa_tests/update', methods=['GET', 'POST'])
@login_required
def faa_test_update():
    if request.method == 'POST':
        test_number = request.form.get('test_number', '').strip()

        errors = validate_faa_test(request.form, 'Update')
        if not errors and not faa_test_exists(test_number):
            errors.append(f"Test {test_number} not found")
        if errors:
            return faa_tests_page('Update', errors)

        # A blank box means "leave this value as it is"
        name = request.form.get('name', '').strip()
        max_score = parse_int(request.form.get('max_score', '').strip())
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        if name:
            cur.execute("UPDATE airport.faa_test SET name=? WHERE test_number=?",
                        (name, test_number))
        if max_score is not None:
            cur.execute("UPDATE airport.faa_test SET max_score=? WHERE test_number=?",
                        (max_score, test_number))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('faa_test_update'))

    return faa_tests_page('Update')


@app.route('/faa_tests/delete', methods=['GET', 'POST'])
@login_required
def faa_test_delete():
    if request.method == 'POST':
        test_number = request.form.get('test_number', '').strip()

        errors = validate_faa_test(request.form, 'Delete')
        if not errors:
            if not faa_test_exists(test_number):
                errors.append(f"Test {test_number} not found")
            else:
                results = count_faa_results(test_number)
                if results:
                    noun = "result" if results == 1 else "results"
                    errors.append(f"Cannot delete test {test_number}: it has {results} {noun}")
        if errors:
            return faa_tests_page('Delete', errors)

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("DELETE FROM airport.faa_test WHERE test_number=?",
                    (test_number,))
        cnxn.commit()
        cnxn.close()
        return redirect(url_for('faa_test_delete'))

    return faa_tests_page('Delete')


@app.route('/tests')
@login_required
def tests():
    return render_template('tests.html', tests=get_airworthiness_tests())


if __name__ == '__main__':
    app.run(debug=APP_DEBUG, host=APP_HOST, port=int(APP_PORT))

'''
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

'''