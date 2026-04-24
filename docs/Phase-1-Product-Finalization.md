# Phase 1 - Product Finalization (Week 1)

Project: Telegram Group QR Attendance  
Phase Window: April 27 - May 3, 2026  
Status: In Progress

## 1. Phase 1 Objective

Lock the final user flow and attendance policy so Phase 2 can build without unclear requirements.

## 2. Required Sign-Off Outputs

Phase 1 is complete only when all items below are signed:

- User flow v1 (teacher + student + exception flow)
- Attendance policy v1 (time, PIN, location, duplicates, late rules)
- Report format v1 (`.xlsx` columns and sorting)
- MVP scope lock (in-scope and out-of-scope)

## 3. Locked User Flow (v1)

1. Teacher sends `/start_session` in class Telegram group.
2. Bot posts QR and session timer (60s default, 75s optional).
3. Student scans QR and opens bot.
4. Student confirms check-in and shares current location.
5. Bot validates token, time window, PIN, location radius, and duplicate attempt.
6. Bot returns accepted/rejected result with reason.
7. Session closes automatically at timer end.
8. Bot posts summary and sends `.xlsx` sorted by student name.
9. Teacher reviews and can do controlled manual adjustments.

## 4. Attendance Policy (v1 Defaults)

### 4.1 Session Timing

- Default duration: 60 seconds
- Optional duration: 75 seconds
- Check-ins within active window: `present`
- Check-ins after active window but inside late window: `late`
- Check-ins after late window: `rejected`
- Late window is configurable by class (recommended default: 10 minutes)

### 4.2 Identity Rule

- First-time user must register:
- `student_id`
- `full_name`
- System binds profile to `telegram_user_id`

### 4.3 Anti-Cheat Rule

- One Telegram account can check in once per session.
- Teacher PIN is optional by class (enable/disable per class policy).
- Location must be inside class geofence.

### 4.4 Location Rule

- Class location defined per group/class.
- Default geofence radius: 100 meters (adjustable by school policy).
- Outside radius: rejected with explicit reason.

### 4.5 Manual Override Rule

- Teacher can add manual attendance after session close with reason logging.
- Every override is auditable.

## 5. MVP Scope Lock

### In Scope (Phase 2 Build)

- Telegram group flow with `/start_session`
- QR check-in in 60/75 second window
- First-time registration (student ID + full name)
- PIN + location + duplicate anti-cheat
- Auto close session
- Auto `.xlsx` export by student name

### Out of Scope (Post-MVP)

- Face recognition
- Parent notifications
- Multi-school role hierarchy
- Advanced analytics dashboard

## 6. `.xlsx` Report Spec (v1)

Output must include:

- `student_name`
- `student_id`
- `telegram_user_id`
- `telegram_username`
- `check_in_time`
- `latitude`
- `longitude`
- `distance_from_class_m`
- `status` (`present`, `late`, `rejected`, `manual_override`)
- `reject_reason`
- `override_reason`

Sorting:

- Primary sort: `student_name` ascending

## 7. Acceptance Criteria for Phase 1

- No core flow ambiguity remains.
- Policy decisions are clear enough for direct implementation.
- Every rejection condition has a user-facing message.
- Reporting columns are final and approved.
- MVP boundaries are explicitly documented and accepted.

## 8. Day-by-Day Execution Plan

### Day 1 (Apr 27)

- Confirm class operation assumptions.
- Review and approve user flow v1.

### Day 2 (Apr 28)

- Finalize attendance policy (time, PIN, location, late rule).
- Finalize manual override policy.

### Day 3 (Apr 29)

- Finalize registration fields and identity binding.
- Finalize duplicate/suspicious attempt handling.

### Day 4 (Apr 30)

- Finalize `.xlsx` report structure.
- Finalize summary message format for group.

### Day 5 (May 1)

- Lock MVP scope and non-goals.
- Produce sign-off package for Phase 2 handoff.

### Day 6-7 (May 2-May 3)

- Buffer for unresolved decisions.
- Final review and approval checkpoint.

## 9. Decision Log (Locked on April 24, 2026)

- Late policy: `mark late` (with class-configurable late window)
- PIN policy: `optional by class`
- Default geofence radius: `100m`
- Remaining open item: maximum allowed manual overrides per session

## 10. Sign-Off Table

- Product Owner: Pending
- Academic Lead/Teacher Representative: Pending
- Engineering Lead: Pending
- Operations/Admin: Pending

Phase 1 completion date: Pending
