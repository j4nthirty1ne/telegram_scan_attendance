from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AttendanceRecord, AttendanceStatus, Class, Session, SessionStatus


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class PilotMetrics:
    group_id: int
    class_name: str
    window_days: int
    total_sessions: int
    closed_sessions: int
    total_records: int
    present_count: int
    late_count: int
    rejected_count: int
    manual_override_count: int
    unique_students: int

    @property
    def success_count(self) -> int:
        return self.present_count + self.late_count + self.manual_override_count

    @property
    def success_rate(self) -> float:
        if self.total_records == 0:
            return 0.0
        return self.success_count / self.total_records

    @property
    def rejection_rate(self) -> float:
        if self.total_records == 0:
            return 0.0
        return self.rejected_count / self.total_records

    def to_dict(self) -> dict:
        return {
            "group_id": self.group_id,
            "class_name": self.class_name,
            "window_days": self.window_days,
            "total_sessions": self.total_sessions,
            "closed_sessions": self.closed_sessions,
            "total_records": self.total_records,
            "present_count": self.present_count,
            "late_count": self.late_count,
            "rejected_count": self.rejected_count,
            "manual_override_count": self.manual_override_count,
            "unique_students": self.unique_students,
            "success_count": self.success_count,
            "success_rate": round(self.success_rate, 4),
            "rejection_rate": round(self.rejection_rate, 4),
        }


async def fetch_group_pilot_metrics(db: AsyncSession, group_id: int, days: int = 14) -> PilotMetrics | None:
    window_days = max(days, 1)

    class_result = await db.execute(select(Class).where(Class.telegram_group_id == group_id))
    classroom = class_result.scalar_one_or_none()
    if not classroom:
        return None

    since_dt = utcnow() - timedelta(days=window_days)
    session_result = await db.execute(
        select(Session.id, Session.status).where(
            Session.class_id == classroom.id,
            Session.started_at >= since_dt,
        )
    )
    session_rows = session_result.all()

    total_sessions = len(session_rows)
    closed_sessions = sum(1 for row in session_rows if row.status == SessionStatus.closed)
    session_ids = [row.id for row in session_rows]

    present_count = 0
    late_count = 0
    rejected_count = 0
    manual_override_count = 0
    total_records = 0
    unique_students: set = set()

    if session_ids:
        record_result = await db.execute(
            select(AttendanceRecord.status, AttendanceRecord.student_id).where(
                AttendanceRecord.session_id.in_(session_ids)
            )
        )
        for status, student_id in record_result.all():
            total_records += 1
            unique_students.add(student_id)
            if status == AttendanceStatus.present:
                present_count += 1
            elif status == AttendanceStatus.late:
                late_count += 1
            elif status == AttendanceStatus.rejected:
                rejected_count += 1
            elif status == AttendanceStatus.manual_override:
                manual_override_count += 1

    return PilotMetrics(
        group_id=group_id,
        class_name=classroom.name,
        window_days=window_days,
        total_sessions=total_sessions,
        closed_sessions=closed_sessions,
        total_records=total_records,
        present_count=present_count,
        late_count=late_count,
        rejected_count=rejected_count,
        manual_override_count=manual_override_count,
        unique_students=len(unique_students),
    )

