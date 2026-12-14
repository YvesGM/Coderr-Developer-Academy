# Development

## Purpose

Document the reproducible local development environment and project rules.

## Prerequisites

Python 3.14, Git, an activated .venv, dependencies from requirements.txt,
and a separate checkout of the Academy frontend.

## Implementation

Use the setup commands from README.md. All Django commands are executed from
the backend root with the activated virtual environment. For local startup,
Django reads optional shell environment variables shown in .env.example;
the example is not auto-loaded. Export variables in your shell before
starting Django when you need custom values.

The default development configuration allows localhost/127.0.0.1 and frontend
origins on ports 5500/5501. CORS is limited to those origins. Set
DJANGO_CORS_ORIGINS to a comma-separated origin list if your local frontend
uses another port. Origins do not end in a slash. Do not change the Academy
endpoint constants or API base URL during normal local development.

Domain apps live in apps/ and shared implementations in common/. The app
labels are explicit and remain unchanged. Django migrations are versioned
source files. Create new migrations only when models change. Never commit the generated SQLite database, media,
virtual environment, private configuration or bytecode.

For development, create a superuser using the management command; use admin
to inspect data. The seed_demo command is idempotent for compatible guest
accounts and adds an example offer if the demo provider has no listings.
It refuses to overwrite conflicting accounts.

Follow the Academy rules: explicit serializer fields, short functions,
grouped imports, meaningful names, DRF standard behavior, documented domain
logic and no commented-out code or print calls. Keep authored source files
under 400 lines and aim for at most 14 physical lines per function.
The optional source-check script also verifies docstrings on authored
classes and functions. Ruff uses the checked-in ruff.toml configuration.
The original generated migration classes are exempt from docstring rules;
new migration classes are documented.

## Verification

```bash
python -m pip check
python scripts/check_source.py
ruff check .
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py seed_demo
python manage.py test
```

Check `git status --short` before committing. Local database and media
files should be ignored. To check the resolved dependency set:

```bash
python -m pip freeze
```

The Linux dependencies are pinned to the developer's verified pip freeze
from 2026-12-10. The conditional Windows tzdata range is not locally
verified. Do not update dependencies blindly; first test the resulting
environment.

## Limitations and decisions

The initial repository tracked db.sqlite3 and Python bytecode. These were
removed from the current main tree, not erased from Git history.
Back up local data before pulling the commit. The original settings contained
a development secret key; do not reuse it for any deployment. When DEBUG is
disabled, an explicit DJANGO_SECRET_KEY is required.
