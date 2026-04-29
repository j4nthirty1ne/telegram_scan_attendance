# Phase 4 - Anti-Cheat Hardening

Project: Telegram Group QR Attendance  
Phase Window: May 25 - June 7, 2026  
Status: In Progress (Started Early)

## 1. Goal

Strengthen attendance integrity by enforcing PIN policy, location validation, and class-level anti-cheat controls.

## 2. Implemented

- Added teacher group command: `/set_class_location <lat> <lng> [radius_m]`
- Added teacher group command: `/set_late_window <minutes>`
- Added authorization checks:
- only Telegram group admins/owner can run `/start_session` and `/set_*` commands
- Simplified student flow:
- registered student scans QR, shares location once, then gets result
- first-time student registers once, then location check-in continues
- Added direct attendance link/button in group message for students with scan issues
- Current status outcomes in simple mode: `present`, `rejected`.

## 3. Current User Experience

1. Teacher configures class policies in group.
2. Teacher starts session with `/start_session`.
3. Student scans QR and opens bot in private chat.
4. Student completes identity step (first-time only).
5. Student taps Share Location.
6. Bot marks attendance only if location is inside class radius and session is valid.

## 4. Remaining

- Add suspicious-attempt scoring and admin review log.
- Run end-to-end UAT with a real class group.
- Reintroduce stricter anti-cheat as optional "strict mode" later (Mini App path).

## 5. Acceptance Criteria

- Registered student scan requires one location tap, then marks present if inside radius.
- First-time registration is required once.
- Only authorized group admins can adjust class settings.
