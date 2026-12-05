# Django_beta: Product Catalog Entry App

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1.4-092E20?logo=django&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Learning%20Project%20%7C%20v0.1-orange)

A small, working Django application that lets a user add products (title, brand, price, image URL, rating) to a database through a CSRF-protected web form, and manage them through the built-in Django admin.

I built it to learn the Django request cycle end to end: model, migration, URL routing, view, template, and admin. The project is intentionally small. The [Engineering Audit](#engineering-audit-what-works-and-what-i-would-fix) below is a candid review of what is solid and what is not production-ready yet, together with the fixes I plan to make.

---

## At a Glance

| | |
|---|---|
| **Domain** | Product / e-commerce catalog data entry |
| **Stack** | Python, Django 6.1.4, SQLite, HTML templates |
| **Pattern** | Django MVT (Model, View, Template) |
| **Entry point** | `/products/add/` (form) and `/admin/` (management) |
| **Built** | December 2026, 5 commits |
| **Maturity** | Prototype. Core flow works, and hardening is planned |

---

## Features

- **Product model** with a typed schema: `title`, `brand`, `price` (`Decimal`, 10 digits, 2 decimal places), `imageUrl` (`URLField`), `rating` (`Float`). Money is stored as `Decimal` rather than `float`, which avoids rounding errors.
- **Schema versioning** through a Django migration (`0001_initial`), so the database structure is reproducible on any machine.
- **Add-product form** served by a function-based view that handles both `GET` (render the form) and `POST` (validate and save).
- **CSRF protection** through `{% csrf_token %}` in the template and Django's `CsrfViewMiddleware`. A POST without a valid token is rejected with `403`.
- **Server-side presence validation** that rejects submissions with missing fields.
- **Django admin integration**, with the `Product` model registered for browsing, editing and deleting records.
- **Readable admin labels** through `__str__`, so records appear by title instead of `Product object (1)`.
- **Pinned dependencies** in `requirements.txt` for repeatable installs.

---

## How It Works

```mermaid
flowchart LR
    A[Browser] -->|GET /products/add/| B[urls.py]
    B --> C[views.add_product]
    C -->|render| D[add_product.html + CSRF token]
    D -->|POST form data| B
    C -->|all fields present?| E{Validate}
    E -->|no| F[Error message]
    E -->|yes| G[(SQLite: Product)]
    G --> H[Success message]
```

### Data Model

| Field | Type | Notes |
|---|---|---|
| `id` | `AutoField` (PK) | Auto-incrementing primary key |
| `title` | `CharField(255)` | Product name |
| `brand` | `CharField(255)` | Brand name |
| `price` | `DecimalField(10, 2)` | Exact decimal storage |
| `imageUrl` | `URLField` | Defaults to a placeholder URL |
| `rating` | `FloatField` | Defaults to `0.0` |

### Project Structure

```
Django_beta/
├── requirements.txt
└── myproject/
    ├── manage.py
    ├── myproject/              # Project configuration
    │   ├── settings.py
    │   └── urls.py             # Root routes: /admin/, /products/
    └── products/               # The application
        ├── models.py           # Product model
        ├── views.py            # add_product view (GET + POST)
        ├── urls.py             # /products/add/
        ├── admin.py            # Admin registration
        ├── templates/products/
        │   └── add_product.html
        └── migrations/0001_initial.py
```

---

## Getting Started

**Prerequisites:** Python 3.12 or newer (Django 6.x requirement) and Git.

```bash
# 1. Clone
git clone https://github.com/vishnusai2005/Django_beta.git
cd Django_beta

# 2. Create and activate a virtual environment
python -m venv env
source env/bin/activate          # Windows: env\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create the database and an admin user
cd myproject
python manage.py migrate
python manage.py createsuperuser

# 5. Run
python manage.py runserver 0.0.0.0:8000
```

Then open:

- Add-product form: <http://0.0.0.0:8000/products/add/>
- Admin panel: <http://0.0.0.0:8000/admin/>

> **Note:** `ALLOWED_HOSTS` is currently set to `["0.0.0.0"]` only, so `localhost` and `127.0.0.1` return `400 Bad Request` until the setting is widened. This is listed in the audit below.

---

## Engineering Audit: What Works and What I Would Fix

I reviewed this project the way I would review someone else's pull request. I installed the pinned dependencies in a clean environment, ran Django's system checks, and sent a range of valid and invalid requests to the form using Django's test client. Everything below was observed, not assumed.

### Verified working

| Check | Result |
|---|---|
| `manage.py check` | No issues |
| `makemigrations --check` | No model/migration drift |
| `GET /products/add/` | `200`, form renders with CSRF token |
| Valid `POST` | Product saved, success message shown |
| `POST` with a missing field | Rejected with a message, nothing saved |
| `POST` without a CSRF token | `403 Forbidden` |
| Rating of `0` | Correctly accepted (the string `"0"` is truthy) |
| Script tags in `title` | Not executed. The view returns static text and never echoes input |

### Known issues and planned fixes

| Priority | Finding | Evidence | Planned fix |
|---|---|---|---|
| **High** | **Non-numeric `price` or `rating` crashes the view with HTTP 500.** Input is passed straight to `objects.create()` without conversion or error handling. | Sending `price="abc"`, `rating="abc"`, or `rating="nan"` returns `500`. | Replace manual parsing with a `ModelForm`, which validates and converts types and re-renders the form with field-level errors. |
| **High** | **The pushed repository does not run from a fresh clone.** `products/urls.py` and `templates/products/add_product.html` were never committed, but the root `urls.py` includes them. | Cloning `HEAD` and running `manage.py check` fails with `ModuleNotFoundError: No module named 'products.urls'`. | `git add` the missing files and commit. Verify with a fresh clone before announcing the repo. |
| **High** | **Secrets and local state are committed.** `SECRET_KEY` is hard-coded, and `db.sqlite3` (which contains an admin account) is tracked. | `git ls-files` lists `db.sqlite3` and `settings.py`. | Move secrets to environment variables, add `db.sqlite3` to `.gitignore`, and rotate the key and admin password because both are already in history. |
| **Medium** | **Business-rule validation is missing.** Negative prices, ratings above 5, whitespace-only titles, and non-HTTP image URLs (for example `javascript:`) are all saved. | Each of these returned "Product added successfully!". | Add `MinValueValidator` and `MaxValueValidator` on `rating`, a minimum on `price`, and `.strip()` on text input. Restrict URL schemes. |
| **Medium** | **Field limits are not enforced on SQLite.** Titles of 300 characters and 11-digit prices were accepted even though the model declares limits of 255 and 10 digits. | Both inputs saved. SQLite does not enforce these constraints, so the same input would fail on PostgreSQL. | Call `full_clean()` or use a `ModelForm` so Django enforces model constraints on every backend. |
| **Medium** | **`DEBUG = True`** and `ALLOWED_HOSTS = ["0.0.0.0"]` are fixed in settings. | `manage.py check --deploy` reports 6 warnings (`W004`, `W008`, `W009`, `W012`, `W016`, `W018`). | Drive both from environment variables, with `DEBUG` off by default. |
| **Low** | **No `.gitignore`.** `__pycache__/`, `.DS_Store` and the virtual environment are not excluded. | Compiled `.pyc` files appear in the commit history. | Add a standard Python/Django `.gitignore`. |
| **Low** | **No automated tests.** `tests.py` contains only the default stub. | File is empty apart from the import. | Add tests for the cases in the table above (the audit script doubles as a starting suite). |
| **Low** | **Naming and cleanup.** `imageUrl` is camelCase against the PEP 8 convention (`image_url`). The explicit `id = AutoField(...)` is redundant. `settings.py` contains a `MAILERS` block, which is not a Django setting (`EMAIL_BACKEND` is the real one) and has no effect. | Visible in `models.py` and `settings.py`. | Rename the field with a migration, remove the redundant `id`, and replace or delete `MAILERS`. |
| **Low** | **UX is minimal.** The response is a plain-text `HttpResponse`, the form has no styling, and there is no product list page. | `views.py` returns `HttpResponse("Product added successfully!")`. | Redirect to a list page after saving (Post/Redirect/Get) and render a styled template. |

---

## Roadmap

- [ ] Commit the missing `urls.py` and template so a fresh clone runs
- [ ] Migrate the form to a Django `ModelForm` with field-level error messages
- [ ] Add range validation for price and rating
- [ ] Move `SECRET_KEY`, `DEBUG` and `ALLOWED_HOSTS` to environment variables
- [ ] Add `.gitignore` and remove `db.sqlite3` and bytecode from tracking
- [ ] Add a product list page and a Post/Redirect/Get flow
- [ ] Write unit tests with Django's `TestCase`
- [ ] Style the UI and add search and filtering
- [ ] Expose a REST API (Django REST Framework)
- [ ] Add a CI workflow running tests and `manage.py check`
- [ ] Containerize with Docker and deploy with PostgreSQL

---

## What This Project Demonstrates

- **Django fundamentals:** project and app layout, models, migrations, URL routing, function-based views, templates, admin.
- **Security awareness:** CSRF protection in place, and a clear understanding of the gaps (secrets management, input validation, deployment settings).
- **Verification habits:** behavior was tested with a range of valid and invalid inputs rather than assumed, and the failures are documented in this README.
- **Engineering honesty:** the limitations of this prototype are stated openly, each with a concrete fix.
- **Version control:** incremental commits across the build (model, form, validation), with a clear understanding of what still needs cleanup.

---

## Author

**Vishnusai Vydhyam**
Final-year B.Tech (CSE, AI and ML), Mohan Babu University, Tirupati. Seeking ML, Data Science and AI Engineer roles.

[GitHub](https://github.com/vishnusai2005) · [LinkedIn](https://www.linkedin.com/in/vishnusai-vydhyam) · [Hugging Face](https://huggingface.co/v2005)

---

*Built with Django. Feedback and suggestions are welcome through issues.*
