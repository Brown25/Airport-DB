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

**Idea to learn: labels, `required`, and CSS specificity.** Placeholders disappear when you type and aren't read reliably by screen readers. A `<label for="x">` tied to `<input id="x">` stays visible and makes the text click-to-focus.

### Steps
1. **Labels.** For each input, write the label and give the input a matching `id`:
   ```html
   <label for="ssn">SSN <span class="req">*</span></label>
   <input type="text" id="ssn" name="ssn" required>
   ```
   Then style `label { display: block; margin-bottom: 4px; }` and `.req { color: #dc2626; }`.
2. **Remove the `<br>` tags** in the forms. Your stylesheet already hides `form br`, so removing them is cleanup. Spacing comes from `margin-bottom` on inputs.
3. **Employee form: required on Add only.** Same template, three modes, so use Jinja:
   ```jinja
   <input type="text" id="name" name="name" {% if action == 'Add' %}required{% endif %}>
   ```
   Do it for Name and Password, and add the `*` only in Add mode too. Update keeps them optional (a blank password keeps the old one) and Delete shows just the SSN. Change the placeholders to match what the browser enforces.
4. **Danger button.** The submit buttons are different markup in different files (`<input type="submit" value="{{ action }}">` in some, `<button>` in others). Add a class when the action is Delete:
   ```jinja
   class="{{ 'btn-danger' if action == 'Delete' else '' }}"
   ```
   In the CSS, write `button.btn-danger, input[type="submit"].btn-danger { background: var(--danger); }` **after** the base button rule. Specificity is why: a rule with a class beats one with only a tag, and if two rules tie, the later one wins. Try it without the `.btn-danger` selector's extra part and see which colour wins.
5. **Fix M-3 (airplane Delete).** In `airplanes.html`, wrap the model `<select>` in `{% if action != 'Delete' %}...{% endif %}`. `employees.html` already does the same for its extra fields. Reproduce the bug first: open Airplanes, go to the Delete page, try to submit, and confirm the browser refuses.
6. **Tables.** Remove `border="1"` from the `<table>` tags (the stylesheet replaces it) and check each table has `<th>` headers.

### Check yourself (Confirmation)
- Every input has a visible label, and clicking the label focuses the input.
- Add Employee won't submit with an empty Name or Password. Update Employee will.
- Delete buttons are red on every Delete page, Add and Save are blue.
- Delete an airplane from the Delete page. It works now.

### Pitfalls
- A label's `for` must match the input's `id` exactly. A mismatch fails silently.
- Don't use the same `id` twice on a page.
- Jinja `{% if %}` goes *inside* the tag as an attribute, with no quotes around it.

### Teach it back
Explain why `required` in the browser is not enough, and what the server must still check. *(Hint: anyone can send a request without your form.)*

---

## Story 1.3: Dashboard cards and phone layout

**Idea to learn: CSS grid, and media queries.** `auto-fit` plus `minmax` makes a grid that adds columns when there's room, with no breakpoints.

### Steps
1. **Cards.** In `index.html`, replace each `<h4>` plus `<ul>` with a `<div class="card">` inside one `<div class="cards">`. Each card has a title, a one-line description and its links. Keep the `url_for` links as they are.
   ```css
   .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
   .card  { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
   ```
   Watch out for your existing `ul` rule, which uses `display: flex`. If your cards still contain `<ul>`, decide whether to keep the chips or restyle them inside `.card`.
2. **Tables on a phone.** Wrap each `<table>` in `<div class="table-wrap">` and give it `overflow-x: auto;`. A wide table then scrolls inside its box instead of stretching the whole page. (Don't set `display: block` on `table` itself, which breaks column widths.)
3. **Media query.** At `@media (max-width: 700px)`: reduce `body` padding, let the nav wrap, and make the forms full width (`form { max-width: none; }`).
4. **Test.** Open the browser's device toolbar (Chrome or Edge: `Cmd+Option+I`, then `Cmd+Shift+M`), choose 375px, and visit every page. The mockup in [mockups/nav-options.html](../mockups/nav-options.html) shows what "wrapping" looks like.

### Check yourself (Confirmation)
- One card per Area on the dashboard, and its links work.
- At 375px there is no sideways scroll on the page itself, only inside tables.
- You can reach the nav, submit a form and read a table on every page.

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
