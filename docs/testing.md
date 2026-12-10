# Testing

## Purpose

Verify every documented API operation, both user roles, the frontend
integration and error handling before submission.

## Prerequisites

Activate the virtual environment and install requirements. Apply migrations,
run seed_demo and start Django at http://127.0.0.1:8000. Use a disposable
local development database, not production data.

## Implementation

### Automated Django tests

```bash
python scripts/check_source.py
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity 2
coverage erase
coverage run manage.py test
coverage report -m
coverage html
```

The tests in tests/ use DRF APITestCase and isolated database fixtures. They
are not run against the developer's existing SQLite data. They exercise
auth, profile permissions, offer packages, filters, order snapshots,
status counts, review uniqueness and platform aggregates.

### Postman

1. Import postman/Coderr.postman_collection.json and
   postman/Coderr.postman_environment.json in Postman.
2. Select the Coderr - Local environment (base_url has no trailing slash).
3. Open the Coderr API - Developer Akademie collection.
4. Run only the Automated API contract folder in the Collection Runner.
5. Keep the original request order. The first request sets a fresh run_id
   and captures baseline statistics. Registration requests store tokens and
   user IDs; later requests automatically store object IDs.
6. Review every status and response-contract assertion, including negative
   tests. A 400/401/403/404 response is expected for specific negative cases.
7. For manual image tests, open the Manual multipart uploads folder after
   the automated run. In each PATCH request select a local PNG/JPEG under
   Body > form-data, and send it. Do not set a multipart Content-Type
   manually; Postman supplies the correct boundary.
8. The optional final DELETE removes the remaining test offer. Run uploads
   before that deletion. Test users and order snapshots remain because the
   Academy API provides no delete operation for these resources.

The runner requires the demo accounts because two requests verify their
login. It creates four additional unique accounts for each run, so repeat
runs do not depend on hardcoded IDs. Do not run against real user data.

### Manual browser acceptance

Start the unchanged Academy frontend separately and open its index page.
Test both guest accounts and a newly registered account. Check the home
statistics, anonymous search, filters, pagination, authenticated details,
all three package tabs, images/placeholders, provider profile edits and
offer CRUD, customer orders, provider status changes, customer reviews,
review editing/deletion and duplicate rejection, logout and return to login.

Compare the browser Network panel requests with the Academy endpoint
documentation. Any 4xx outside an intentional negative case needs review.

## Verification

Record the output from pip check, Django check, migrations check, the
automated tests, coverage report, Postman runner and browser acceptance.
All actual results must be recorded before submission.

## Limitations and decisions

Django, DRF and the new dependencies could not be installed in the authoring
environment. The automated test suite and Postman scripts were authored but
not executed here. The Academy's separate PM-test coverage of at least 95%
is an acceptance criterion, not a result that can be claimed before running
those tests.
