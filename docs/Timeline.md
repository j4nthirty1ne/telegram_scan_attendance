# Telegram QR Attendance - Project Timeline

Created: April 24, 2026  
Version: v1.1  
Project: Telegram Group Attendance Bot

## 1. Timeline Summary

Project kickoff target: **Monday, April 27, 2026**  
Target v1 launch: **Sunday, June 28, 2026**  
Total duration: **9 weeks**

Current status as of April 25, 2026:
- Phase 1 finalized and decisions locked
- Phase 2 started early with Python project foundation scaffold
- Phase 3 started early with auto-report/export implementation
- Phase 4 started early with anti-cheat flow controls
- Phase 5 started early with pilot metrics and reporting tools
- Phase 6 started early with launch runbook and readiness checks

## 2. Technology Baseline (Locked)

- Language: Python 3.12+
- Bot framework: `aiogram`
- API framework: `FastAPI`
- Database: PostgreSQL
- ORM and migrations: `SQLAlchemy` + `Alembic`
- Async DB driver: `asyncpg`
- Token/security: `PyJWT`, `pydantic`, `.env`
- Scheduler: `APScheduler`
- Excel export: `openpyxl` (`.xlsx`)
- Deployment: Docker + docker-compose

## 3. Phase Plan

### Phase 1 - Product Scope and Rules
**Dates:** April 27 - May 3, 2026 (Week 1)
**Status:** Completed (Decisions locked)

**Goal**
- Lock the final user flow and attendance policy before building.

**Key Activities**
- Finalize teacher and student journey.
- Confirm session duration rules (60s default, 75s optional).
- Confirm anti-cheat rules (PIN, location radius, duplicate rules, late policy).
- Define required report columns for `.xlsx` export.

**Deliverables**
- Signed user flow document.
- Signed attendance policy.
- Signed MVP feature scope.

**Exit Criteria**
- No major open questions in core flow.
- Team agrees what is in MVP vs post-MVP.

---

### Phase 2 - Core MVP Build
**Dates:** May 4 - May 17, 2026 (Weeks 2-3)
**Status:** In Progress (Foundation started)

**Goal**
- Deliver working end-to-end attendance flow in Telegram.

**Key Activities**
- Build group command flow (`/start_session`).
- Generate session QR and countdown window.
- Add first-time student registration (name + student ID) or chosen lightweight profile flow.
- Save attendance records and session history.
- Set up Python project foundation (`aiogram`, `FastAPI`, PostgreSQL, Alembic migrations).

**Deliverables**
- Working internal MVP:
- teacher starts session in group
- students scan and check in
- attendance records saved correctly
- Python backend skeleton ready for next phases (bot + API + DB migration pipeline).

**Exit Criteria**
- End-to-end flow works in test group without manual database edits.

---

### Phase 3 - Reporting and Auto Export
**Dates:** May 18 - May 24, 2026 (Week 4)
**Status:** In Progress (Started Early)

**Goal**
- Complete teacher operational workflow with automatic report output.

**Key Activities**
- Auto-close session when timer ends.
- Generate `.xlsx` attendance file sorted by student name.
- Post summary message and export file to Telegram group.

**Deliverables**
- Automatic session summary.
- Automatic `.xlsx` export for each session.

**Exit Criteria**
- 100% of completed test sessions produce valid `.xlsx` report.

---

### Phase 4 - Anti-Cheat Hardening
**Dates:** May 25 - June 7, 2026 (Weeks 5-6)
**Status:** In Progress (Started Early)

**Goal**
- Reduce proxy attendance and suspicious check-ins.

**Key Activities**
- Enforce strict 60-75 second session window.
- Enforce one check-in per Telegram account per session.
- Add teacher-visible PIN challenge.
- Validate check-in location against classroom geofence.
- Add suspicious-attempt flags and logs.

**Deliverables**
- Anti-cheat controls active in staging.
- Suspicious check-in audit list.

**Exit Criteria**
- Invalid scenarios are rejected consistently in test cases.

---

### Phase 5 - Pilot Deployment
**Dates:** June 8 - June 21, 2026 (Weeks 7-8)
**Status:** In Progress (Started Early)

**Goal**
- Validate usability and reliability in real classes.

**Key Activities**
- Run pilot in 1-2 classes.
- Track check-in success rates and failure reasons.
- Collect feedback from teachers and students.
- Apply priority fixes from pilot feedback.

**Deliverables**
- Pilot report:
- usability issues
- rejection causes
- performance observations
- prioritized fix list

**Exit Criteria**
- Pilot classes complete attendance without major blockers.

---

### Phase 6 - Production Launch
**Dates:** June 22 - June 28, 2026 (Week 9)
**Status:** In Progress (Started Early)

**Goal**
- Release stable v1 for broader class usage.

**Key Activities**
- Apply final fixes.
- Prepare teacher quick guide and support process.
- Configure monitoring and incident response checklist.
- Launch to target classes.

**Deliverables**
- v1 production release.
- Admin/teacher operation guide.
- Launch sign-off report.

**Exit Criteria**
- System is stable during live class sessions.
- Teachers can run attendance with minimal support.

## 4. Milestones

1. **M1 (May 3, 2026):** Scope and policy sign-off complete.  
2. **M2 (May 17, 2026):** End-to-end MVP working internally.  
3. **M3 (May 24, 2026):** Auto `.xlsx` reporting complete.  
4. **M4 (June 7, 2026):** Anti-cheat controls complete.  
5. **M5 (June 21, 2026):** Pilot success and fix list closed.  
6. **M6 (June 28, 2026):** Production v1 launch.

## 5. KPI Targets

- Teacher starts attendance with one command in less than 10 seconds.
- At least 90% of students complete check-in within session window.
- 100% of sessions generate `.xlsx` file automatically.
- Proxy/suspicious attempts are flagged for review.

## 6. Risks and Mitigations

- **Risk:** Students fail check-in due to weak network.
- **Mitigation:** Keep short manual fallback process for teacher after session.

- **Risk:** False rejection from location checks.
- **Mitigation:** Set practical geofence radius and allow teacher override in pilot.

- **Risk:** Student identity mismatch in Telegram.
- **Mitigation:** Enforce first-time profile binding to student ID.

## 7. Assumptions

- Every class uses a Telegram group.
- Teacher can display QR in classroom (projector or screen).
- Students have Telegram access during class.

## 8. Change Control

Any change to timeline, scope, or anti-cheat policy must be recorded with:
- change date
- reason
- owner
- impact on milestone dates
