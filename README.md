# AuTrack

Classroom inventory + room booking system. Django + MySQL + Bootstrap.

## Prerequisites

- Python 3.10+ (tested on 3.14)
- MySQL Server (with MySQL Workbench for managing the DB)
- Git

## Setup on a new computer

```bash
git clone <repo-url> AuTrack
cd AuTrack

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
```

### Environment variables

Copy `.env.example` to `.env` and fill in your local MySQL credentials:

```bash
copy .env.example .env         # Windows
# cp .env.example .env         # macOS/Linux
```

```
SECRET_KEY=<any random string>
DEBUG=True
DB_NAME=autrack_v2
DB_USER=root
DB_PASSWORD=<your mysql password>
DB_HOST=127.0.0.1
DB_PORT=3306                   # or 3307 etc — whatever your MySQL instance uses
```

### Database

In MySQL Workbench, create an empty schema matching `DB_NAME` (e.g. `autrack_v2`) — just the schema, no tables. Django creates the tables via migrations.

```bash
python manage.py migrate
```

### Stored procedures + views (school requirement: 3 procs, 2 views)

These live in the database itself, not in Django's migrations — a one-time setup command installs them:

```bash
python manage.py setup_sql
```

This creates `sp_create_classroom`, `sp_update_classroom`, `sp_delete_classroom`, `vw_classrooms_active`, `vw_classrooms_inactive` directly in MySQL. Safe to re-run — it drops and recreates them each time (e.g. after editing `core/management/commands/setup_sql.py`).

### Admin account

```bash
python manage.py createsuperuser
```

### Run it

```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000/ — log in with the superuser you just created, or register a Teacher account.

## Project structure

- `core/` — the single Django app: models, views, forms, admin, the `setup_sql` management command
- `sql/` — reference copies of the stored-procedure/view SQL (for viewing/pasting in Workbench; `setup_sql` is the actual install path)
- `templates/` — Bootstrap 5 templates (no frontend build step, no npm)
- `docs/superpowers/specs/` — design notes from when this was built

## Roles

- **Admin** = Django's `is_staff` flag. Manages Classrooms, Departments, Buildings, Users. Set via `/admin/` or the Users page.
- **Teacher** = everyone else. Books rooms, checks availability, files reports. This is what public registration creates.
