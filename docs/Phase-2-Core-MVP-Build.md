# Phase 2 - Core MVP Build

Project: Telegram Group QR Attendance  
Phase Window: May 4 - May 17, 2026  
Status: Started Early (Foundation in progress)

## 1. Phase Goal

Deliver a working end-to-end internal MVP:
- Teacher starts session from Telegram group
- Student scans QR and checks in
- Attendance record is saved with status (`present`, `late`, `rejected`)

## 2. Scope for Phase 2

- Group command `/start_session [60|75]`
- Session + QR deep-link creation
- First-time student registration (`student_id`, `full_name`)
- Attendance status classification
- Manual export command for latest session `.xlsx`
- Base API endpoint for health and session summary

## 3. Current Build Status

- [x] Python project scaffold created
- [x] Database models created (`classes`, `students`, `sessions`, `attendance_records`)
- [x] Bot command `/start_session` implemented
- [x] QR deep-link flow implemented
- [x] First-time registration implemented
- [x] Check-in status logic implemented (`present`, `late`, `rejected`)
- [x] `.xlsx` export command implemented (`/export_last_session`)
- [x] Basic FastAPI routes added (`/health`, session summary)
- [ ] Auto-send `.xlsx` at session end
- [ ] End-to-end local run verification

## 4. Deliverables Produced

- `requirements.txt`
- `.env.example`
- `README.md`
- `app/` scaffold:
- bot handlers
- database models and session manager
- attendance service
- QR and export services
- FastAPI app

## 5. Immediate Next Actions

1. Configure `.env` with real bot credentials and database URL.
2. Run local integration test in real Telegram test group.
3. Add automatic export posting when session fully closes.
4. Add Phase 4 anti-cheat checks progressively (PIN flow and mandatory location flow).

