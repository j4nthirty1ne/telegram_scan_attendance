from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select, text
from sqlalchemy.orm import joinedload

from app.db.models import AttendanceRecord, AttendanceStatus, Session
from app.db.session import AsyncSessionLocal
from app.services.analytics import fetch_group_pilot_metrics


router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def health_ready() -> dict[str, str]:
    async with AsyncSessionLocal() as db:
        await db.execute(text("SELECT 1"))
    return {"status": "ready"}


@router.get("/sessions/{session_id}")
async def get_session_summary(session_id: str) -> dict:
    try:
        session_uuid = UUID(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid session_id") from exc

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Session)
            .where(Session.id == session_uuid)
            .options(joinedload(Session.attendance_records).joinedload(AttendanceRecord.student))
        )
        session = result.unique().scalar_one_or_none()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        present_count = 0
        late_count = 0
        rejected_count = 0
        for record in session.attendance_records:
            if record.status == AttendanceStatus.present:
                present_count += 1
            elif record.status == AttendanceStatus.late:
                late_count += 1
            elif record.status == AttendanceStatus.rejected:
                rejected_count += 1

        return {
            "session_id": str(session.id),
            "status": session.status.value,
            "started_at": session.started_at.isoformat(),
            "ontime_expires_at": session.ontime_expires_at.isoformat(),
            "late_expires_at": session.late_expires_at.isoformat(),
            "counts": {
                "present": present_count,
                "late": late_count,
                "rejected": rejected_count,
                "total_records": len(session.attendance_records),
            },
        }


@router.get("/stats/records")
async def record_count() -> dict[str, int]:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(func.count(AttendanceRecord.id)))
        total = result.scalar_one()
    return {"attendance_records": int(total)}


@router.get("/pilot/classes/{group_id}/metrics")
async def pilot_class_metrics(group_id: int, days: int = 14) -> dict:
    if days < 1 or days > 90:
        raise HTTPException(status_code=400, detail="days must be between 1 and 90")

    async with AsyncSessionLocal() as db:
        metrics = await fetch_group_pilot_metrics(db=db, group_id=group_id, days=days)
        if not metrics:
            raise HTTPException(status_code=404, detail="Class not found")
        return metrics.to_dict()
