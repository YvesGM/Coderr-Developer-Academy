# Coderr — Django REST API

Coderr is a backend implementation for the Developer Akademie freelancer
marketplace. The separately supplied Vanilla JavaScript frontend provides the
UI; this repository supplies the documented API, data model, permissions and
tests.

## Technology and compatibility

- Python 3.14 is the intended local interpreter (the original repository used
  CPython 3.14).
- Django 6.1.4 and SQLite, Django REST Framework token authentication,
  django-cors-headers, Pillow for uploads, coverage for local test reporting.
- Academy frontend version **1.2.1** (CHANGELOG, 2025-02-03).
- Frontend fork: https://github.com/YvesGM/project.Coderr
- Original: https://github.com/Developer-Akademie-Backendkurs/project.Coderr
- The frontend is not bundled or changed. Only the backend is submitted.

The Python 3.14 Linux dependencies in requirements.txt match the versions
verified in the developer's local environment on 2026-12-10. The conditional
Windows tzdata dependency remains a range because Windows was not tested.

## Quick start (Linux/macOS)

```bash
git clone https://github.com/YvesGM/Coderr-Developer-Academy.git
cd Coderr-Developer-Academy
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

If you already cloned the repository, use `git pull --ff-only origin main`
instead of cloning again. Reuse an existing .venv if its Python is compatible.
If the old database contains data you need, copy it outside the repository
before pulling: the previously tracked database was removed from the current
tree. Do not delete local data without a backup. Never commit SQLite databases,
tokens, private configuration, media files or virtual environments.

The domain apps are grouped under `apps/` and reusable code under `common/`.
Existing installations can keep their database. App labels and table names
are unchanged. The review adds metadata-only migrations; run
`python manage.py migrate` after pulling.

Windows PowerShell activation: `\.venv\Scripts\Activate.ps1`. Use
`py -3.14 -m venv .venv` if needed.

## Start the frontend

Open the separate Academy frontend with VS Code Live Server (port 5500 or 5501) or an equivalent HTTP server. For example, from its repository:

```bash
python -m http.server 5500 --bind 127.0.0.1
```

Open http://127.0.0.1:5500/index.html. Django runs separately on port 8000.

### Frontend config.js

**No changes are required** to the verified Academy version's
`shared/scripts/config.js`. The backend uses:

- `API_BASE_URL = 'http://127.0.0.1:8000/api/'`
- `STATIC_BASE_URL = 'http://127.0.0.1:8000/'`
- All documented endpoint constants, unchanged.
- `PAGE_SIZE = 6` as the default list pagination size.

The original frontend expects these public, local-only demo accounts:

| Role     | Username | Password |
| -------- | -------- | -------- |
| Customer | andrey   | asdasd   |
| Business | kevin    | asdasd24 |

Before using the guest logins, run `python manage.py seed_demo` after
migrations (before starting the server or in a second activated terminal).
The command creates both
accounts plus a sample offer if the demo provider has none. It does not
replace an existing conflicting account. Use `--accounts-only` if you do not
want the example offer. These intentionally public demo credentials must not
be deployed in a production database.

## API overview

Requests use JSON unless uploading files (multipart/form-data).
Protected requests use `Authorization: Token <token>`.

| Resource                                       | Method(s)          | Access                                      |
| ---------------------------------------------- | ------------------ | ------------------------------------------- |
| /api/registration/                             | POST               | Public                                      |
| /api/login/                                    | POST               | Public                                      |
| /api/profile/{pk}/                             | GET, PATCH         | Authenticated read, owner write             |
| /api/profiles/business/                        | GET                | Authenticated                               |
| /api/profiles/customer/                        | GET                | Authenticated                               |
| /api/offers/                                   | GET, POST          | Public read, business create                |
| /api/offers/{id}/                              | GET, PATCH, DELETE | Authenticated read, owner write/delete      |
| /api/offerdetails/{id}/                        | GET                | Authenticated                               |
| /api/orders/                                   | GET, POST          | Related authenticated list, customer create |
| /api/orders/{id}/                              | PATCH              | Assigned business only                      |
| /api/order-count/{business_user_id}/           | GET                | Authenticated                               |
| /api/completed-order-count/{business_user_id}/ | GET                | Authenticated                               |
| /api/reviews/                                  | GET, POST          | Authenticated read, customer create         |
| /api/reviews/{id}/                             | PATCH, DELETE      | Review author only                          |
| /api/base-info/                                | GET                | Public                                      |

There are 22 original documented method/path combinations, plus the
administrative order deletion requested in the Academy code review.
No payment processing or
server-side logout endpoint is specified. The Academy frontend removes its
locally stored token on logout. Public reads do not depend on session tokens;
protected endpoints still require a valid token. Admin-only Django accounts
must use /admin/ rather than the marketplace login unless assigned a profile.
Orders store purchased terms as snapshots, and reviews target providers
rather than offers.

### Administrative order deletion

Create an administrative account separately:

```bash
python manage.py createsuperuser
```

Sign in at http://127.0.0.1:8000/admin/. Orders may be deleted through
Django admin by users with the applicable deletion permission.

The review also requests `DELETE /api/orders/{id}/` (HTTP 204).
This is an administrative extension, not a marketplace action. It requires a
valid token for an active staff account with `orders_app.delete_order`;
normal customers and providers receive HTTP 403. Create the staff token in
Django admin under Tokens (or with
`python manage.py drf_create_token <username>`). Admin-only accounts still
use the Django admin login rather than the marketplace login.

## Test and review

```bash
python -m pip check
python scripts/check_source.py
ruff check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
coverage erase
coverage run manage.py test
coverage report -m
coverage html
```

Inspect the HTML report in htmlcov/index.html. The Academy's 95% PM-test
coverage is independently assessed during submission; local coverage is not
a substitute for that result.

With the server running, import both files in postman/ into Postman, select
the Coderr - Local environment, and run the **Automated API contract** folder.
The separate manual multipart folder requires choosing a PNG/JPEG file.
The optional administrative deletion folder requires a staff token and uses
the order created by the automated run.
See [Testing](docs/testing.md) for precise instructions.

## Documentation

- [Architecture](docs/architecture.md)
- [Development](docs/development.md)
- [Testing and Postman](docs/testing.md)
- [Requirements and endpoint matrix](docs/requirements-matrix.md)

Django admin is available at http://127.0.0.1:8000/admin/.

## Submission

After local validation, submit only the backend GitHub repository URL on the
Coderr project page in the Academy campus. Do not submit a database or the
frontend. Review the documented compatibility decisions and record actual
test results before submitting.
