# Telegram Group QR Attendance - Simplified Concept

Created: April 23, 2026  
Status: MVP Draft

## 1. Simple Product Idea

Each class already has a Telegram group.  
Add one attendance bot to that group.

Teacher only needs one command:
- `/start_session`

Bot behavior:
- Posts a QR code in group.
- Opens on-time check-in for 60-75 seconds.
- Supports class-configurable late window after on-time window.
- Students scan and check in.
- After late window ends, bot auto-exports student list by name in `.xlsx`.

## 2. User Flow (Very Simple)

1. Teacher sends `/start_session` in class Telegram group.
2. Bot creates session and sends:
- QR code image
- countdown timer (60 or 75 seconds) and late window info
3. Student scans QR.
4. QR opens bot deep link: `https://t.me/<bot_username>?start=<token>`.
5. Student confirms check-in and shares current location.
6. Bot validates token, time, location, and duplicate attempts.
7. When on-time timer ends, bot switches to late mode (based on class setting).
8. When late window ends, bot automatically:
- closes session
- posts summary in group
- sends `.xlsx` attendance file sorted by student name

## 3. Anti-Cheat Requirements (Must Have)

- Time check:
- Check-in only valid during 60-75 second session window.
- Check-ins during on-time window are `present`.
- Check-ins during late window are `late`.
- Check-ins after late window are rejected.

- Location check:
- Student must share live/current location at check-in time.
- Bot compares student location with class location (geofence, default 100m radius).

- Duplicate check:
- One Telegram account can check in only once per session.

- Token security:
- Signed QR token with short expiry.

## 4. Telegram Group Commands

Teacher commands:
- `/start_session` -> start 60-second session (default)
- `/start_session 75` -> start 75-second session
- `/set_class_location` -> set classroom GPS point and radius
- `/set_late_window` -> set class late window (minutes)
- `/set_pin_mode` -> set PIN required or optional for class
- `/export_last_session` -> resend latest `.xlsx`

Student interaction:
- Scan QR
- Tap Start in bot
- Share location

## 5. Output File Requirement

Bot generates one Excel file per session: `.xlsx`

Recommended columns:
- `student_name`
- `student_id`
- `telegram_user_id`
- `telegram_username`
- `check_in_time`
- `latitude`
- `longitude`
- `distance_from_class_m`
- `status` (`present`, `late`, `rejected`)
- `reject_reason`

File behavior:
- Auto-sent when session closes.
- Sorted by `student_name` ascending.

## 6. Data Model (MVP)

### `classes`
- `id`
- `name`
- `telegram_group_id`
- `class_lat`
- `class_lng`
- `allowed_radius_m`

### `students`
- `id`
- `student_name`
- `student_id`
- `telegram_user_id`
- `telegram_username`

### `sessions`
- `id`
- `class_id`
- `started_at`
- `duration_seconds` (60 or 75)
- `expires_at`
- `status` (`active`, `closed`)
- `created_by_teacher_id`

### `attendance_records`
- `id`
- `session_id`
- `student_id`
- `checked_in_at`
- `lat`
- `lng`
- `distance_from_class_m`
- `status`
- `reject_reason`
- unique(`session_id`, `student_id`)

## 7. Tech Stack (Python-First)

### Backend and Bot
- Python 3.12+
- `aiogram` (Telegram bot framework)
- `FastAPI` (internal API and admin endpoints)

### Data Layer
- PostgreSQL
- `SQLAlchemy` (ORM)
- `Alembic` (database migrations)
- `asyncpg` (async PostgreSQL driver)

### Security and Validation
- `PyJWT` (signed session token with short TTL)
- `pydantic` (schema validation and settings)
- `.env` secret management

### Attendance Features
- Geofence validation with Haversine distance calculation
- Session timer and auto-close using `APScheduler` (or Celery later if needed)
- Duplicate protection with unique session/student constraints

### Reporting
- `openpyxl` for `.xlsx` export sorted by `student_name`

### Deployment and Operations
- Docker + docker-compose
- `uvicorn` + `gunicorn` for app runtime
- Structured logging (`logging` JSON format or `structlog`)

## 8. Important Limitation (Telegram)

Telegram bot cannot silently track phone location in background.  
Student must explicitly share location during check-in (or use a Telegram Mini App that requests permission).

## 9. MVP Build Plan (3 Weeks)

### Week 1
- Telegram group bot setup
- DB schema
- `/start_session` + QR + timer

### Week 2
- student check-in flow
- location validation (geofence)
- duplicate and token security checks

### Week 3
- auto-close session
- `.xlsx` export by name
- group summary message + pilot test

## 10. Success Criteria

- Teacher uses only one main command in class.
- 90%+ students check in within session window.
- Auto-export `.xlsx` generated for every session.
- Cheating attempts reduced by time + location validation.
