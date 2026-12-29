# Epic 1 how-to: HTML and CSS (you write the code)

Stories and acceptance checks live in [ROADMAP_EPICS.md](../ROADMAP_EPICS.md). This guide tells you *how* to build each one. It shows the pattern and the traps, and you type the rest. When you finish a story, ask Claude to review the diff.

Each story follows the learning loop: **learn the idea, build it, check it against the Confirmation list, then explain it back** in your own words (the "teach" step is the part that sticks).

## Before you start (every session)

```bash
docker compose up -d db
DB_HOST=localhost DB_PORT=5433 DB_USER=postgres DB_PASSWORD=devpass python manager_app.py
```

Which database that uses, and how to reset it: [LOCAL_DATABASES.md](LOCAL_DATABASES.md).

Open http://127.0.0.1:5001 and log in as `111111111` / `manager123`. Flask's debug mode reloads Python and templates when you save. For CSS, hard-refresh the browser (`Cmd+Shift+R`).

## Git (GitFlow)

```
main
└── develop
    └── feature/1.1-base-layout-nav     (one branch per story)
```

```bash
git switch feature/1.1-base-layout-nav     # start a story
git add -A && git commit -m "feat: add base layout"   # commit small and often
git switch develop && git merge --no-ff feature/1.1-base-layout-nav   # finish the story
git switch -c feature/1.2-forms-tables-buttons   # next story branches from develop
```

Create the next feature branch from `develop` only after the previous story is merged. Use `git status` before every commit, so you only commit what you meant to.

---

## Story 1.1: Shared layout and nav (layout A)

**Idea to learn: template inheritance.** Write the repeated parts of a page once in `base.html`. Each page says `{% extends "base.html" %}` and fills named gaps called blocks. Jinja merges them before Flask sends the HTML.

### Steps
1. **Create `templates/base.html`.** It needs:
   - `<!DOCTYPE html>`, `<html lang="en">`, a `<head>` with the charset, a viewport meta tag, `<title>{% block title %}Airport{% endblock %}</title>`, and the stylesheet link you already have.
   - The viewport tag is `<meta name="viewport" content="width=device-width, initial-scale=1">`. Without it a phone pretends to be a wide desktop, and Story 1.3's media queries never fire. Add it now, while you're in here.
   - A `<body>` with the nav, then `{% block content %}{% endblock %}`.
2. **Build the nav** as plain links inside a `<nav>` (not a `<ul>`, because your stylesheet's `ul` rules turn lists into the dashboard chips). Use `url_for(...)` for each link. Look at the function names in `manager_app.py` for the endpoints: `index`, `employee_add`, `model_add`, `airplane_add`, `faa_test_add`, `expertise`, `update_salaries`, `tests`, `logout`.
3. **Show the nav only when logged in.** `session` is available inside templates, so wrap the nav in `{% if session.get('username') %}...{% endif %}`. That's why `login.html` can extend the same base and shows no nav. (This is how the official Flask tutorial does it with `g.user`.)
4. **Highlight the current Area.** `request.endpoint` is the name of the function handling the page, for example `employee_update`. Compare by prefix, and guard against `None`:
   ```jinja
   {% set ep = request.endpoint or '' %}
   <a href="{{ url_for('employee_add') }}"
      class="{{ 'active' if ep.startswith('employee_') else '' }}">Employees</a>
   ```
   Watch for the trap: `update_salaries` starts with `update`, so never test `startswith('update')`. Match `employee_`, `model_`, `airplane_`, `faa_test_`, and compare `expertise`, `update_salaries` and `tests` exactly.
5. **Convert each template.** For every page: delete `<html>`, `<head>` and `<body>`, add `{% extends "base.html" %}` at the top, and wrap the title in `{% block title %}` and the page body in `{% block content %}`. Do `tests.html` first (it's the simplest), then the rest. Leave the Back links where they are.
6. **Add the tab row.** Create `templates/_tabs.html` (the underscore marks it as a fragment, not a page) and `{% include '_tabs.html' %}` near the top of the content block in only the four Area templates: `employees.html`, `models.html`, `airplanes.html` and `faa_tests.html`.
   - Endpoints are named `<area>_<action>`, so split once from the right: `request.endpoint.rsplit('_', 1)` gives, for example, `['faa_test', 'update']`. Jinja can call that string method.
   - Build each tab with `url_for(area + '_add')`, and mark the active one by comparing the action.
   - Style Delete as a danger tab (a CSS class).
7. **Add the CSS** to `static/style.css`: a `nav` bar (flexbox with `flex-wrap`), the `.active` link, and the tab row. You already know the variable names at the top of the file.

### Check yourself (Confirmation)
- Click through all 9 pages. Nav on every page but login, and the right Area is highlighted.
- The tab row appears in the four Areas only, and the active tab follows the page.
- `grep -L "extends" templates/*.html` lists only `base.html`.
- Submit every form once. Nothing should behave differently from before.

### Pitfalls
- **A blank page or `TemplateNotFound`:** check the filename and that it's in `templates/`.
- **`UndefinedError` in a block:** blocks must be at the top level of the child template, not nested inside other tags that the parent doesn't define.
- **Styles look wrong:** your global `h2`, `table` and `form` rules still apply. That's expected.

### Teach it back
Explain in three sentences how `extends`, `block` and `include` differ. *(Interview version: what problem does template inheritance solve?)*

---

## Story 1.2: Consistent tables, forms and buttons

Issues: bugs [#6](https://github.com/Brown25/Airport-DB/issues/6) (short SSN), [#7](https://github.com/Brown25/Airport-DB/issues/7) (duplicate SSN ignored) and [#8](https://github.com/Brown25/Airport-DB/issues/8) (blank Name or Password crashes). Branch: `feature/1.2-forms-tables-buttons`.

**Ideas to learn:** labels, server-side validation, flash messages, and CSS specificity. Placeholders disappear when you type, so use a real `<label for="x">` tied to `<input id="x">`. And the browser can never be trusted to enforce rules, because anyone can send a request without your form. So the server decides what is valid.

### Decision: server validates, the browser does not use `required` on the employee form
Rules, chosen for Story 1.2:

| Field | Rule | Message |
|---|---|---|
| SSN (Add) | exactly 9 digits, not already in use | "SSN must be exactly 9 digits" / "An employee with that SSN already exists" |
| Name (Add) | 2 to 100 characters after trimming | "Name must be 2 to 100 characters" |
| Password (Add) | 8 to 16 characters with a letter and a number | "Password must be 8 to 16 characters" / "Password must contain at least one letter and number" |
| Update | same rules, but a blank Name or Password means keep the old value | |

Why the SSN rule exists: the column is `CHAR(9)`, so Postgres pads a short value with spaces and stores a record nobody can log in with. Why the other rules exist: `name` and `password` are `NOT NULL`, so a blank used to crash the INSERT inside the database. Name's 100 limit is our own choice, since the column is `TEXT`.

### Flow of the request (Add Employee)
```
POST /employee/add
        |
        v
validate_employee(form, 'Add')  -> list of messages
        |
   errors? ---- yes ----> do NOT touch the database
        |                 re-render the form (no redirect):
        | no              keep what the user typed,
        v                 show every message
SSN already in use? -- yes --> same as above, message #7
        |
        no
        v
INSERT employee (+ role)
        |
        v
flash("Employee 123456789 added") and redirect
```
A redirect throws away what the user typed and cannot carry an error on its own, so failures re-render and only success redirects.

### Question to answer before you start (Update)
On the **Update** page, should the SSN check be the opposite of Add's duplicate check? Think it through:

1. On Add the SSN must be **new**. What must be true of the SSN on Update?
2. What should happen when it isn't?
3. What would the message be?

Today `employee_update` and `employee_delete` have the same silent failure as Add: an unknown SSN does nothing and redirects as if it worked. *(Open the answer only after you've written yours.)*

<details>
<summary>Answer</summary>

Yes, it is the opposite. On Update the SSN must **already exist**. If it doesn't, write nothing, re-render with the typed values, and show: "No employee with that SSN". Delete has the same rule and the same message. So one lookup helper (`employee_exists(ssn)`) serves Add (must not exist), Update (must exist) and Delete (must exist).

</details>

### Steps (one commit each)
1. **Groundwork.** In `manager_app.py`, write `validate_employee(form, action)` returning a list of message strings, starting with only the SSN rule. In `base.html`, above `{% block content %}`, loop over `get_flashed_messages()` and print each. Import `flash` and `get_flashed_messages` from Flask. Test by calling the function from the Python shell.
2. **Bug #6 (short SSN).** In `employee_add`, call the function first. If it returns errors, `return render_template('employees.html', employees=employees, action='Add', errors=errors, form=request.form)` and stop. Show `errors` in the template and fill each input with `value="{{ form.get('name', '') }}"`. Test: 3 digits, 10 digits and letters are rejected, and no row is inserted.
3. **Bug #8 (blank Name or Password).** Add the Name and Password rules to the same function. Remove `(Required)` from the placeholders. Test: blank name, short password and a password without a number all show a message.
4. **Bug #7 (duplicate SSN).** Write one helper, `employee_exists(ssn)`, that runs the `SELECT 1 FROM airport.employee WHERE ssn=?` lookup and returns True or False (it replaces the lookup inline in the routes, and Update and Delete reuse it in step 5). In `employee_add`, after validation, if `employee_exists(ssn)` is True, record "An employee with that SSN already exists" and re-render. On success, `flash(...)` and redirect. Test: add the same SSN twice.
5. **Update and Delete.** Use the same validation function in `employee_update` (blank means keep, a value must follow the rules). Call `employee_exists(ssn)` in Update and Delete too, with the opposite rule: if it is False, show "No employee with that SSN" and write nothing.
6. **Labels.** Every employee input gets `<label for="x">` and a matching `id`. Use "Name", not "Username" (login uses the SSN as the username). Then `label { display: block; margin-bottom: 4px; }`.
7. **Remove the `<br>` tags** in the forms. Your stylesheet already hides `form br`, so this is cleanup. Spacing comes from `margin-bottom` on inputs.
8. **Danger button.** The submit buttons differ between files (`<input type="submit" value="{{ action }}">` in some, `<button>` in others). Add a class when the action is Delete:
   ```jinja
   class="{{ 'btn-danger' if action == 'Delete' else '' }}"
   ```
   In the CSS, write `button.btn-danger, input[type="submit"].btn-danger { background: var(--danger); }` **after** the base button rule. Specificity is why: a rule with a class beats one with only a tag, and if two rules tie, the later one wins.
9. **Fix M-3 (airplane Delete).** In `airplanes.html`, wrap the model `<select>` in `{% if action != 'Delete' %}...{% endif %}`. Reproduce the bug first: open Airplanes, go to the Delete page, try to submit, and confirm the browser refuses.
10. **Tables.** Remove `border="1"` from the `<table>` tags and check each table has `<th>` headers.

### Check yourself (Confirmation)
- Every input has a visible label, and clicking the label focuses the input.
- Add Employee with a short SSN, blank Name or weak Password shows messages and inserts nothing, and the form keeps what you typed.
- Adding an existing SSN shows a message. Updating or deleting an unknown SSN shows a message.
- Update Employee with a blank Name and Password still works.
- Delete buttons are red on every Delete page. Add and Save are blue.
- Delete an airplane from the Delete page. It works now.

### Pitfalls
- A label's `for` must match the input's `id` exactly. A mismatch fails silently.
- Don't use the same `id` twice on a page.
- `flash()` needs `app.secret_key`. Your app already sets one for sessions.
- After a failed POST, `render_template` returns status 200. That's fine for now, and you can return 400 later.
- Strip the SSN (`.strip()`) before checking length, or a trailing space counts as a character.

### Teach it back
1. Why is a browser `required` attribute not enough, and what must the server still do?
2. Why does a failed form re-render while a successful one redirects?
3. Why is Update's SSN rule the opposite of Add's?

---

## Story 1.3: Dashboard cards and phone layout

Tracked in [#22](https://github.com/Brown25/Airport-DB/issues/22). Branch: `feature/1.3-dashboard-phone`. Each step below is one ticket.

**Idea to learn: CSS grid, and media queries.** `auto-fit` plus `minmax` makes a grid that adds columns when there's room, with no breakpoints.

### Decisions
- **5 cards:** Employees (with Expertise and Salaries), Airplane Models, Airplanes, FAA Tests and Airworthiness Tests.
- **Links in a card:** a plain list, not chips.
- **Logout:** in the nav only, pushed to the right.

### Steps
1. **Move Logout** ([#13](https://github.com/Brown25/Airport-DB/issues/13)). Delete the Logout link in `index.html`. Give the nav's Logout link a `logout` class in `base.html`. In `style.css`, push it right with `margin-left: auto`. In a flex row, an auto margin takes up the spare space on that side.
2. **Build the Employees card** ([#14](https://github.com/Brown25/Airport-DB/issues/14)). In `index.html`, replace the Employees `<h4>` plus `<ul>` with a `<div class="card">` inside one `<div class="cards">`. It has a title, a one-line description and all 5 links. Keep the `url_for` links as they are.
3. **Style the cards** ([#15](https://github.com/Brown25/Airport-DB/issues/15)).
   ```css
   .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
   .card  { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
   ```
   Your global `ul` rule uses `display: flex`, and `ul li a` draws the chips. Override both inside `.card` to get a plain list.
4. **Add the other four cards** ([#16](https://github.com/Brown25/Airport-DB/issues/16)): Airplane Models, Airplanes, FAA Tests and Airworthiness Tests.
5. **Tables on a phone** ([#17](https://github.com/Brown25/Airport-DB/issues/17)). Wrap all 6 `<table>`s in `<div class="table-wrap">` and give it `overflow-x: auto;`. A wide table then scrolls inside its box instead of stretching the whole page. (Don't set `display: block` on `table` itself, which breaks column widths.)
6. **Media query** ([#18](https://github.com/Brown25/Airport-DB/issues/18)). At `@media (max-width: 700px)`: reduce `body` padding, let the nav wrap, and make the forms full width (`form { max-width: none; }`).
7. **Test** ([#19](https://github.com/Brown25/Airport-DB/issues/19)). Open the browser's device toolbar (Chrome or Edge: `Cmd+Option+I`, then `Cmd+Shift+M`), choose 375px, and visit every page. The mockup in [mockups/nav-options.html](../mockups/nav-options.html) shows what "wrapping" looks like. Also finish the two checks left from Story 1.2: look over every page in a browser, and add then delete a test airplane on the real database.

### Check yourself (Confirmation)
- Five cards on the dashboard, and every link works.
- Logout appears only in the nav, at the right of its row.
- At 375px there is no sideways scroll on the page itself, only inside tables.
- You can reach the nav, submit a form and read a table on every page.

### Acceptance criteria
Written as Given / When / Then. All passed in Rory's testing before the merge.

- [x] **AC1, cards:** Given a logged-in manager, when the dashboard loads, then it shows five cards (Employees, Airplane Models, Airplanes, FAA Tests, Airworthiness Tests), each with a title, a description and its links.
- [x] **AC2, links:** Given the dashboard, when any of the 15 card links is clicked, then the matching page opens.
- [x] **AC3, logout:** Given a logged-in manager on any page, then Logout appears only in the nav, at the right of its row, and clicking it returns to the login page.
- [x] **AC4, no page scroll:** Given a screen 375px wide, when any page loads, then the page does not scroll sideways.
- [x] **AC5, tables:** Given a screen 375px wide, when a table is wider than the screen, then it scrolls sideways inside its own box.
- [x] **AC6, phone layout:** Given a screen 700px wide or less, then the body padding is 12px, forms use the full width and the nav wraps.
- [x] **AC7, desktop:** Given a screen wider than 700px, then the body padding is 24px and forms keep their 420px maximum width.
- [x] **AC8, data (left from 1.2):** Given the real database, when a test airplane is added and then deleted, then it appears in the table and is then gone.

### Pitfalls
- No viewport meta tag (added in 1.1) means the media query never triggers on a real phone.
- `px` widths on inputs fight the grid. Prefer `width: 100%` with `box-sizing: border-box`.

### Teach it back
Explain the difference between `flexbox` (one direction) and `grid` (rows and columns), and when you'd choose each.

---

## When Epic 1 is done
1. Merge the last feature branch into `develop` with `--no-ff`.
2. Click through every page at desktop and 375px widths one last time.
3. Cut `release/0.1.0` from `develop`, merge it into `main`, tag `v0.1.0`, and merge it back into `develop`.
4. Write your recap in the vault (`guided_learning/`): what you learned, what surprised you, and what you'd do differently.

Guides for Epics 2 to 5 are written when we get to them, so they match what you actually built.
