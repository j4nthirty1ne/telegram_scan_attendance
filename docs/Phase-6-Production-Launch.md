# Phase 6 - Production Launch

Project: Telegram Group QR Attendance  
Phase Window: June 22 - June 28, 2026  
Status: In Progress (Started Early)

## 1. Goal

Ship stable v1 to production with clear operation procedures, support ownership, and rollback safety.

## 2. Launch Deliverables

- Production runbook
- Go-live checklist
- Incident escalation flow
- Rollback criteria and rollback steps
- Launch sign-off record

## 3. Pre-Launch Checklist

- Pilot KPIs reviewed and accepted
- Latest database migrations applied (`alembic upgrade head`)
- Bot token and secrets configured in production `.env`
- Group admin permissions validated in at least one real class
- Auto summary + `.xlsx` export verified
- Retry + teacher alert behavior verified
- API readiness endpoint verified (`/health/ready`)

## 4. Launch-Day Execution

1. Freeze non-critical code changes.
2. Deploy API and bot services.
3. Run smoke tests:
- `/health`
- `/health/ready`
- `/start_session` in staging/prod pilot group
4. Monitor first live sessions closely.
5. Confirm auto summary and `.xlsx` delivery.

## 5. Rollback Triggers

- Bot cannot create sessions
- Check-ins fail for majority of students
- `.xlsx` export repeatedly fails with no recovery
- Data integrity issues in attendance records

## 6. Rollback Plan

1. Stop current release traffic.
2. Redeploy previous stable version.
3. Verify bot command response and check-in flow.
4. Announce temporary fallback to manual attendance if needed.
5. Record incident and prepare hotfix.

## 7. Post-Launch Success Criteria

- Teachers can run attendance without engineering support.
- Session close reports are delivered consistently.
- Rejection reasons are understandable and actionable.
- No critical production incidents during first launch week.
