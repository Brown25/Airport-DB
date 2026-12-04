import os
import pyodbc
import hashlib
from functools import wraps
from flask import Flask, session, request, render_template, redirect, url_for

# Define the DSN for the ODBC connection to the PostgreSQL database.
# Each setting can be overridden with an environment variable (used by Docker and CLI).
# The defaults match the original local setup, so running without any variables still works.

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "airport")
DB_USER = os.environ.get("DB_USER", "rorybrown-bptech") # when a user install postgresql@14 Postgres creates one superuser role named after the Mac account that ran it
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
APP_PORT = "5001"

DSN = (
    "DRIVER=PostgreSQL Unicode;"
    f"SERVER={DB_HOST};"
    f"PORT={DB_PORT};"
    f"DATABASE={DB_NAME};"
    f"UID={DB_USER};"
    f"PWD={DB_PASSWORD};"
)


app = Flask(__name__)

# Pages an ATC login may open (everything else is manager-only).
ATC_PAGES = ('atc_schedule', 'logout')
app.config['SECRET_KEY'] = os.urandom(24)


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        # ATC employees can only use the runway schedule page; managers can use everything.
        if session.get('role') == 'ATC' and request.endpoint not in ATC_PAGES:
            return redirect(url_for('atc_schedule'))
        return func(*args, **kwargs)
    return wrapper


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed):
    return hash_password(password) == hashed


def parse_float(value):
    return float(value) if value.replace('.', '', 1).isdigit() else None


def parse_int(value):
    return int(value) if value.isdigit() else None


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
        # 2. Select the manager or ATC employee by SSN and retrieve the password and role
        # 3. Close the connection
        cnxn = pyodbc.connect(DSN)
        cursor = cnxn.cursor()
        cursor.execute('''
            SELECT e.password,
                   CASE WHEN m.ssn IS NOT NULL THEN 'Manager' ELSE 'ATC' END AS role
            FROM airport.employee e
            LEFT JOIN airport.manager m ON e.ssn = m.ssn
            LEFT JOIN airport.atc a ON e.ssn = a.ssn
            WHERE e.ssn = ? AND (m.ssn IS NOT NULL OR a.ssn IS NOT NULL)
        ''', (username,))
        user = cursor.fetchone()
        cnxn.close()

        if user and verify_password(password, user[0]):
            session['username'] = username
            session['role'] = user[1]
            if user[1] == 'ATC':
                return redirect(url_for('atc_schedule'))
            return redirect(url_for('index'))
        else:
            return render_template('login.html', message="Authentication error!")

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    session.pop('role', None)
    return redirect(url_for('login'))


@app.route('/employee/add', methods=['GET', 'POST'])
@login_required
def employee_add():
    employees = get_employees()

    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        name = request.form['name'].strip() or None
        password = request.form['password'].strip() or None
        address = request.form['address'].strip() or None
        phone = request.form['phone'].strip() or None
        salary = request.form['salary'].strip()
        specialization = request.form.get('specialization')

        salary = parse_float(salary)
        password_hashed = hash_password(password) if password else None

        # 1. Connect to DB
        # 2. Check if this SSN already exists
        # 3. If not, insert into employee and handle specialization
        # 4. Close connection

        # … parse form …
        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        # 1. Check for existing SSN
        cur.execute("SELECT 1 FROM airport.employee WHERE ssn=?", (ssn,))
        if not cur.fetchone():
            # 2. Insert new employee
            cur.execute('''
                INSERT INTO airport.employee
                  (ssn,name,password,address,phone,salary)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (ssn, name, password_hashed, address, phone, salary))
            # 3. Assign specialization
            if specialization == 'Manager':
                cur.execute("INSERT INTO airport.manager(ssn) VALUES(?)", (ssn,))
            elif specialization == 'Technician':
                cur.execute("INSERT INTO airport.technician(ssn) VALUES(?)", (ssn,))
            elif specialization == 'ATC':
                cur.execute("INSERT INTO airport.atc(ssn) VALUES(?)", (ssn,))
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

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("SELECT 1 FROM airport.employee WHERE ssn=?", (ssn,))
        if cur.fetchone():
            # Update only non-empty fields
            fields, params = [], []
            if name:
                fields.append("name=?");    params.append(name)
            if password_hashed:
                fields.append("password=?"); params.append(password_hashed)
            if address:
                fields.append("address=?"); params.append(address)
            if phone:
                fields.append("phone=?");    params.append(phone)
            if salary is not None:
                fields.append("salary=?");  params.append(salary)
            if fields:
                sql = f"UPDATE airport.employee SET {','.join(fields)} WHERE ssn=?"
                cur.execute(sql, (*params, ssn))
                
            # Reset specialization only when a role was chosen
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


@app.route('/expertise', methods=['GET', 'POST'])
@login_required
def expertise():
    cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
    if request.method == 'POST':
        ssn = request.form['ssn'].strip()
        model_number = request.form['model_number'].strip()
        action = request.form['action']
        if action == "add":
            cur.execute("INSERT INTO airport.expert(ssn,model_number) VALUES(?,?)",
                        (ssn, model_number))
        else:
            cur.execute("DELETE FROM airport.expert WHERE ssn=? AND model_number=?",
                        (ssn, model_number))
        cnxn.commit()
    # Fetch technicians + existing expertise
    cur.execute('''
      SELECT t.ssn, e.name,
        (SELECT string_agg(x.model_number, ',')
         FROM airport.expert x WHERE x.ssn=t.ssn)
      FROM airport.technician t
      JOIN airport.employee e ON e.ssn=t.ssn
    ''')
    technicians = cur.fetchall()
    # Fetch models for dropdown
    cur.execute("SELECT model_number, capacity, weight FROM airport.airplane_model")
    models = cur.fetchall()
    cnxn.close()
    # Format for template
    formatted_technicians = [
        (t[0], t[1], t[2] or '') for t in technicians
    ]

    return render_template('expertise.html',
                           technicians=formatted_technicians,
                           models=models)


@app.route('/update_salaries', methods=['GET', 'POST'])
@login_required
def update_salaries():
    if request.method == 'POST':
        percentage = parse_float(request.form['percentage'].strip())
        if percentage is not None:
            percentage = round(percentage, 2) / 100
            cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
            # CAST: the ODBC driver sends the float as text, and PostgreSQL otherwise
            # infers "integer" from "1 + ?" and rejects values like 0.1.
            cur.execute("UPDATE airport.employee SET salary = salary * (1 + CAST(? AS NUMERIC))",
                        (percentage,))
            cnxn.commit()
            cnxn.close()
        return redirect(url_for('index'))

    return render_template('salary.html')


@app.route('/models/add', methods=['GET', 'POST'])
@login_required
def model_add():
    if request.method == 'POST':
        model_number = request.form['model_number'].strip()
        capacity = parse_int(request.form['capacity'].strip())
        weight = parse_float(request.form['weight'].strip())

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute(
            "INSERT INTO airport.airplane_model(model_number,capacity,weight) VALUES(?,?,?)",
            (model_number, capacity, weight)
        )
        cnxn.commit()
        cnxn.close()

    return render_template('models.html',
                           models=get_airplane_models(),
                           action="Add")


@app.route('/models/update', methods=['GET', 'POST'])
@login_required
def model_update():
    if request.method == 'POST':
        model_number = request.form['model_number'].strip()
        capacity = request.form['capacity'].strip() or None
        weight = request.form['weight'].strip() or None
        capacity = parse_int(capacity) if capacity else None
        weight = parse_float(weight) if weight else None

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        if capacity is not None:
            cur.execute("UPDATE airport.airplane_model SET capacity=? WHERE model_number=?",
                        (capacity, model_number))
        if weight is not None:
            cur.execute("UPDATE airport.airplane_model SET weight=? WHERE model_number=?",
                        (weight, model_number))
        cnxn.commit()
        cnxn.close()

    return render_template('models.html',
                           models=get_airplane_models(),
                           action="Update")

@app.route('/models/delete', methods=['GET', 'POST'])
@login_required
def model_delete():
    if request.method == 'POST':
        model_number = request.form['model_number'].strip()

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("DELETE FROM airport.airplane_model WHERE model_number=?",
                    (model_number,))
        cnxn.commit()
        cnxn.close()

    return render_template('models.html',
                           models=get_airplane_models(),
                           action="Delete")


@app.route('/airplanes/add', methods=['GET', 'POST'])
@login_required
def airplane_add():
    if request.method == 'POST':
        reg_number = request.form['reg_number'].strip()
        model_number = request.form['model_number'].strip()
        cnxn = pyodbc.connect(DSN)
        cur = cnxn.cursor()
        # Check if reg_number already exists
        cur.execute("SELECT 1 FROM airport.airplane WHERE reg_number=?", (reg_number,))
        if not cur.fetchone():
            cur.execute("INSERT INTO airport.airplane(reg_number,model_number) VALUES(?,?)",
                        (reg_number, model_number))
            cnxn.commit()
        else:
            print(f"Registration number {reg_number} already exists. Skipping insert.")
        cnxn.close()

    return render_template('airplanes.html',
                           airplanes=get_airplanes(),
                           models=get_airplane_models(),
                           action="Add")


@app.route('/airplanes/update', methods=['GET', 'POST'])
@login_required
def airplane_update():
    if request.method == 'POST':
        reg_number = request.form['reg_number'].strip()
        model_number = request.form['model_number'].strip()

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("UPDATE airport.airplane SET model_number=? WHERE reg_number=?",
                    (model_number, reg_number))
        cnxn.commit()
        cnxn.close()

    return render_template('airplanes.html',
                           airplanes=get_airplanes(),
                           models=get_airplane_models(),
                           action="Update")


@app.route('/airplanes/delete', methods=['GET', 'POST'])
@login_required
def airplane_delete():
    if request.method == 'POST':
        reg_number = request.form['reg_number'].strip()

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("DELETE FROM airport.airplane WHERE reg_number=?",
                    (reg_number,))
        cnxn.commit()
        cnxn.close()

    return render_template('airplanes.html',
                           airplanes=get_airplanes(),
                           action="Delete")


@app.route('/faa_tests/add', methods=['GET', 'POST'])
@login_required
def faa_test_add():
    if request.method == 'POST':
        test_number = request.form['test_number'].strip()
        name = request.form['name'].strip()
        max_score = parse_float(request.form['max_score'].strip())

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("INSERT INTO airport.faa_test(test_number,name,max_score) VALUES(?,?,?)",
                    (test_number, name, max_score))
        cnxn.commit()
        cnxn.close()

    return render_template('faa_tests.html',
                           faa_tests=get_faa_tests(),
                           action="Add")


@app.route('/faa_tests/update', methods=['GET', 'POST'])
@login_required
def faa_test_update():
    if request.method == 'POST':
        test_number = request.form['test_number'].strip()
        name = request.form['name'].strip() or None
        max_score = request.form['max_score'].strip() or None
        max_score = parse_float(max_score) if max_score else None

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        if name:
            cur.execute("UPDATE airport.faa_test SET name=? WHERE test_number=?",
                        (name, test_number))
        if max_score is not None:
            cur.execute("UPDATE airport.faa_test SET max_score=? WHERE test_number=?",
                        (max_score, test_number))
        cnxn.commit()
        cnxn.close()

    return render_template('faa_tests.html',
                           faa_tests=get_faa_tests(),
                           action="Update")


@app.route('/faa_tests/delete', methods=['GET', 'POST'])
@login_required
def faa_test_delete():
    if request.method == 'POST':
        test_number = request.form['test_number'].strip()

        cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
        cur.execute("DELETE FROM airport.faa_test WHERE test_number=?",
                    (test_number,))
        cnxn.commit()
        cnxn.close()

    return render_template('faa_tests.html',
                           faa_tests=get_faa_tests(),
                           action="Delete")

@app.route('/tests')
@login_required
def tests():
    return render_template('tests.html', tests=get_airworthiness_tests())


def db_error_message(error):
    # PostgreSQL errors arrive as "... ERROR: <message> (...)"; keep just the message.
    text = str(error)
    if 'duplicate key' in text and 'runway' in text:
        return 'That runway already has a movement scheduled at that time.'
    if 'ERROR:' in text:
        text = text.split('ERROR:', 1)[1]
    return text.split(';\\n', 1)[0].split(';\n', 1)[0].strip()


@app.route('/atc', methods=['GET', 'POST'])
@login_required
def atc_schedule():
    message = None
    error = None
    is_atc = session.get('role') == 'ATC'

    cnxn = pyodbc.connect(DSN); cur = cnxn.cursor()
    if request.method == 'POST':
        action = request.form.get('action')
        slot_id = parse_int(request.form.get('slot_id', '').strip())
        try:
            if action == 'cancel' and slot_id is not None:
                cur.execute("DELETE FROM airport.runway_slot WHERE slot_id=?", (slot_id,))
                cnxn.commit()
                message = f"Slot {slot_id} cancelled."
            elif not is_atc:
                error = "Only an ATC employee can schedule takeoffs and landings."
            else:
                when = request.form['scheduled_time'].strip().replace('T', ' ')
                cur.execute("SELECT airport.schedule_runway_slot(?, ?, ?, ?, ?, CAST(? AS TIMESTAMP))",
                            (slot_id, session['username'],
                             request.form['reg_number'].strip(),
                             request.form['operation'],
                             request.form['runway'].strip().upper(),
                             when))
                saved = cur.fetchone()[0]
                cnxn.commit()
                message = f"Slot {saved} {'updated' if slot_id else 'scheduled'}."
        except pyodbc.Error as e:
            cnxn.rollback()
            error = db_error_message(e)

    # Upcoming slots with each airplane's current airworthiness status
    cur.execute('''
        SELECT r.slot_id, r.scheduled_time, r.operation, r.runway, r.reg_number,
               s.model_number, s.test_name, s.score, s.max_score, s.test_date,
               s.cleared, e.name AS atc_name
        FROM airport.runway_slot r
        JOIN airport.airworthiness_status s ON s.reg_number = r.reg_number
        JOIN airport.employee e ON e.ssn = r.atc_ssn
        WHERE r.scheduled_time >= CURRENT_DATE
        ORDER BY r.scheduled_time
    ''')
    slots = cur.fetchall()

    # Airplanes for the dropdown, cleared ones first
    cur.execute('''
        SELECT reg_number, model_number, test_name, score, max_score, test_date, cleared
        FROM airport.airworthiness_status
        ORDER BY cleared DESC, reg_number
    ''')
    airplanes = cur.fetchall()
    cnxn.close()

    return render_template('atc.html', slots=slots, airplanes=airplanes,
                           message=message, error=error, is_atc=is_atc)


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=int(APP_PORT))

'''
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

'''