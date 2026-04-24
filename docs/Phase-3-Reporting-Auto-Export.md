# Phase 3 - Reporting and Auto Export

Project: Telegram Group QR Attendance  
Phase Window: May 18 - May 24, 2026  
Status: Started Early (In progress)

## 1. Phase Goal

Complete teacher workflow by automating end-of-session reporting in Telegram group.

## 2. Scope

- Auto-close session when late window ends
- Post session summary in class group
- Send `.xlsx` attendance export in class group
- Avoid duplicate report sends

## 3. Implemented

- Added Alembic migration chain for schema management:
- initial schema revision
- session report retry fields revision
- Added persistent report tracking field on session (`report_sent_at`)
- Added retry state tracking on session:
- `report_attempt_count`
- `report_last_attempt_at`
- `report_last_error`
- `report_next_retry_at`
- `report_last_notified_attempt`
- Added reporting service to:
- find closed sessions without delivered report
- build attendance summary counts (`present`, `late`, `rejected`, `manual_override`)
- generate `.xlsx` file sorted by student name
- send summary + file to class Telegram group
- mark report as delivered
- Added exponential backoff retry for failed sends (30s base, capped)
- Added teacher failure alert after repeated delivery failures
- Integrated reporting into background scheduler job

## 4. Remaining in Phase 3

- End-to-end runtime verification in Telegram test group
- Optional formatting improvements for group summary message

## 5. Acceptance Criteria

- When session closes, group receives summary automatically
- Group receives `.xlsx` export automatically
- Same session report is not sent more than once
