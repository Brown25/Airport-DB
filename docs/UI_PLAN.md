# UI improvement plan (plain HTML, CSS and JavaScript)

## Goal
Make the manager web app look and feel more modern, and learn web development iteratively. No frameworks yet (no React, no Material UI). Flask and the database stay exactly as they are.

Rule: finish and commit one step before starting the next. Each step should leave the app working.

## Steps

- [x] **1. CSS only.** Add `static/style.css` and link it from each template. Style tables, forms, buttons and the dashboard links. No JavaScript and no Flask changes.
- [ ] **2. Share the layout.** Create `templates/base.html` (header, nav, CSS link) using Jinja template inheritance. Each page extends it. This removes the copy-pasted HTML.
- [ ] **3. Small JavaScript touches.** One at a time:
  - [ ] confirm dialog before Delete
  - [ ] live search box on a table
  - [ ] click a column header to sort
  - [ ] success message that fades out after a save
- [ ] **4. Click a table row to fill the form.** Replace the separate add, update and delete pages with one page per entity. Still plain JS, and it teaches the DOM.
- [ ] **5. `fetch()` and one JSON route.** Add `/api/employees` in Flask returning JSON. Load the table with `fetch` and no page reload. This is the key step towards a modern UI.
- [ ] **6. Repeat step 5 for the other pages.** Models, airplanes, FAA tests, expertise and airworthiness tests.

## Later (optional)
Once the steps above feel comfortable, consider Vue, React and Material UI as a deliberate choice, not a magic box. The JSON routes from steps 5 and 6 would be reused as they are.

## Where things are
- Pages: `templates/*.html`
- Routes and database code: `manager_app.py`
- Static files (new): `static/`
