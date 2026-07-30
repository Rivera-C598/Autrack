# AuTrack v2 — Design Spec

School requirement (CCS630Q, 2025-2026): 3 transactions implemented via stored procedure (excluding login/register) + 2 views.

## Context

Rewrite of the old Autrack-Django project. Old project used React+Vite+Tailwind frontend calling a DRF API, custom `User` model with plaintext passwords, hardcoded secrets, `csrf_exempt` everywhere, no `requirements.txt`. New project drops the SPA/API split entirely: single Django app, server-rendered templates, Bootstrap 5 via CDN, Django's built-in auth.

## Entities (from ERD)

- **Department**: name, head (FK→User, nullable, `SET_NULL`), field
- **User** (extends `AbstractUser`): department (FK, `PROTECT`), role (Student/Teacher/Admin), contact_no
- **Building**: name, location
- **Classroom**: building (FK, `PROTECT`), department (FK, nullable, `SET_NULL`), room_number, capacity, status (active/inactive)
- **Report**: user (FK, `PROTECT`), report_type (usage/maintenance/activity), generated_date
- **ReportDetail**: report (FK, `CASCADE`), classroom (FK, `CASCADE`) — M:N junction, `unique_together`

### ERD issues found and resolved
- `Department.head` created a circular reference (Dept→User for head, User→Dept for membership). Resolved via Django's string-based forward FK reference — no actual ordering problem in the ORM.
- Original `Report_Details` had no primary key defined. Added Django's implicit `id` PK plus `unique_together(report, classroom)` to prevent duplicate rows.
- Curly-brace ERD fields (`{Role}`, `{Contact_No}`, `{Department_Head}`) treated as `null=True, blank=True`.

### Referential integrity → Django `on_delete`
| Relation | on_delete | Reason |
|---|---|---|
| Department → Users | PROTECT | don't orphan/cascade-delete user accounts |
| Building → Classrooms | PROTECT | classroom must always have valid building |
| Department → Classrooms | SET_NULL | matches ERD doc's stated option |
| Users → Reports | PROTECT | preserve audit trail |
| Report/Classroom → ReportDetail | CASCADE | junction rows are meaningless without both parents |

## Stored procedures (school requirement: 3, excluding login/register)
Mirrors the old project's proven `sp_create_room`/`sp_update_room`/`sp_delete_room_hard` pattern, applied to `Classroom`:
- `sp_create_classroom`
- `sp_update_classroom`
- `sp_delete_classroom`

Stretch (only if time remains): `sp_create_report_with_details` — single transaction inserting a Report plus multiple ReportDetail rows, demonstrating multi-table atomicity. Not required for the grading requirement above.

## Views (school requirement: 2)
- `vw_classrooms_active`
- `vw_classrooms_inactive`

Filtered on `Classroom.status`, same approach as old project's `vw_rooms_active`/`vw_rooms_inactive`.

## Stack
- Django 6.0.7, mysqlclient, MySQL (local, via Workbench, schema `autrack_v2`)
- Bootstrap 5 via CDN — no npm/build step
- Django templates + regular views (no DRF, no CORS — those existed in the old project only to serve the separate React app)
- Django's `AbstractUser` for auth — fixes the old plaintext-password issue, gives working `django admin` login for free

## Timeline (3-day deadline)
| Day | Work |
|---|---|
| 1 | Project scaffold, MySQL connect, User model + auth, admin, base bootstrap layout, login/register views |
| 2 | CRUD views/templates for Classroom (+ related entities as needed), 3 stored procs + 2 views wired via `cursor.callproc` |
| 3 | Testing, seed data, bug fixes, polish, demo prep |

## Status
- [x] Project scaffolded at `C:\Users\user\PycharmProjects\AuTrack`
- [x] Models written, migrations applied to `autrack_v2`
- [x] Superuser created, admin login verified (200 OK)
- [x] Secrets moved to `.env` (python-dotenv)
- [x] Base bootstrap template + register/login/logout/dashboard, verified end to end
- [x] Classroom CRUD views/templates
- [x] 3 stored procs (`sp_create_classroom`, `sp_update_classroom`, `sp_delete_classroom`) + 2 views (`vw_classrooms_active`, `vw_classrooms_inactive`) — created via `manage.py setup_sql`, verified end to end (create/update/delete all confirmed via live HTTP requests, not just code review)

## Extension beyond the teacher's ERD: real room booking

The teacher's ERD (Users/Departments/Buildings/Classrooms/Reports) has no time/schedule entity — it only tracks inventory + after-the-fact reports. That doesn't answer the actual problem this app exists for: "is this room free at this time." The old React project had a `Schedules` page that looked like booking but was `localStorage`-only mock data with no backend — never solved this for real, either.

Added a **Booking** model on top of the ERD:
```
Booking
  classroom FK (PROTECT)
  booked_by FK User (PROTECT)
  date, start_time, end_time
  purpose
  status (confirmed/cancelled)
```
Conflict-checked on create (`start_time__lt=end AND end_time__gt=start` overlap query, `status='confirmed'` only), re-validated inside `transaction.atomic()` with `select_for_update()` so two simultaneous submissions for the same slot can't both succeed. Availability-check page lets anyone see a classroom's booked slots for a given date before booking.

Verified end to end via live HTTP requests: empty-day availability, book a slot, slot shows as taken, overlapping booking rejected, back-to-back non-overlapping booking succeeds, cancel frees the slot again.

## Remaining (not required by grading rubric, nice-to-have if time allows)
- Building/Department CRUD (currently seeded manually, no UI)
- Report + ReportDetail UI
- Bonus stretch: `sp_create_report_with_details` transactional stored proc
