from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import AttendanceRecord, AttendanceStatus, Class, Session, SessionStatus, Student
from app.services.geo import haversine_distance_m, inside_radius_m


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def build_session_select(session_id: UUID) -> Select[tuple[Session]]:
    return select(Session).options(joinedload(Session.classroom)).where(Session.id == session_id)


def determine_status(now: datetime, ontime_expires_at: datetime, late_expires_at: datetime) -> AttendanceStatus:
    if now <= ontime_expires_at:
        return AttendanceStatus.present
    if now <= late_expires_at:
        return AttendanceStatus.late
    return AttendanceStatus.rejected


def maybe_pin(pin_required: bool) -> str | None:
    _ = pin_required
    return None


@dataclass
class CheckInResult:
    status: AttendanceStatus
    message: str
    record: AttendanceRecord | None = None


async def get_or_create_classroom(
    db: AsyncSession,
    group_id: int,
    group_name: str,
    default_radius_m: int,
    default_late_window_min: int,
) -> Class:
    result = await db.execute(select(Class).where(Class.telegram_group_id == group_id))
    classroom = result.scalar_one_or_none()
    if classroom:
        return classroom

    classroom = Class(
        name=group_name or f"Class {group_id}",
        telegram_group_id=group_id,
        allowed_radius_m=default_radius_m,
        late_window_minutes=default_late_window_min,
        pin_required=False,
    )
    db.add(classroom)
    await db.commit()
    await db.refresh(classroom)
    return classroom


async def get_classroom_by_group_id(db: AsyncSession, group_id: int) -> Class | None:
    result = await db.execute(select(Class).where(Class.telegram_group_id == group_id))
    return result.scalar_one_or_none()


async def update_class_location(
    db: AsyncSession,
    *,
    group_id: int,
    lat: float,
    lng: float,
    radius_m: int | None = None,
) -> Class | None:
    classroom = await get_classroom_by_group_id(db, group_id)
    if not classroom:
        return None

    classroom.class_lat = lat
    classroom.class_lng = lng
    if radius_m is not None:
        classroom.allowed_radius_m = radius_m
    await db.commit()
    await db.refresh(classroom)
    return classroom


async def set_class_pin_mode(db: AsyncSession, *, group_id: int, pin_required: bool) -> Class | None:
    classroom = await get_classroom_by_group_id(db, group_id)
    if not classroom:
        return None

    classroom.pin_required = pin_required
    await db.commit()
    await db.refresh(classroom)
    return classroom


async def set_class_late_window(db: AsyncSession, *, group_id: int, late_window_minutes: int) -> Class | None:
    classroom = await get_classroom_by_group_id(db, group_id)
    if not classroom:
        return None

    classroom.late_window_minutes = late_window_minutes
    await db.commit()
    await db.refresh(classroom)
    return classroom


async def create_session(
    db: AsyncSession,
    classroom: Class,
    created_by_telegram_user_id: int,
    duration_seconds: int,
) -> Session:
    now = utcnow()
    ontime_expires_at = now + timedelta(seconds=duration_seconds)
    late_expires_at = ontime_expires_at + timedelta(minutes=classroom.late_window_minutes)
    session = Session(
        class_id=classroom.id,
        started_at=now,
        ontime_expires_at=ontime_expires_at,
        late_expires_at=late_expires_at,
        status=SessionStatus.active,
        created_by_telegram_user_id=created_by_telegram_user_id,
        pin_required=False,
        pin_code=None,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


async def get_session_with_class(db: AsyncSession, session_id: UUID) -> Session | None:
    result = await db.execute(build_session_select(session_id))
    return result.scalar_one_or_none()


async def get_student_by_telegram_user_id(db: AsyncSession, telegram_user_id: int) -> Student | None:
    result = await db.execute(select(Student).where(Student.telegram_user_id == telegram_user_id))
    return result.scalar_one_or_none()


async def register_student(
    db: AsyncSession,
    telegram_user_id: int,
    telegram_username: str | None,
    student_id: str | None,
    full_name: str,
) -> Student:
    internal_student_id = (student_id or f"tg_{telegram_user_id}").strip()
    student = Student(
        telegram_user_id=telegram_user_id,
        telegram_username=telegram_username,
        student_id=internal_student_id,
        full_name=full_name.strip(),
    )
    db.add(student)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise
    await db.refresh(student)
    return student


async def check_in_student(
    db: AsyncSession,
    *,
    session_id: UUID,
    student: Student,
    pin_input: str | None = None,
    lat: float | None = None,
    lng: float | None = None,
) -> CheckInResult:
    db_session = await db.execute(build_session_select(session_id))
    session = db_session.scalar_one_or_none()
    if not session:
        return CheckInResult(status=AttendanceStatus.rejected, message="Session not found.")

    now = utcnow()
    if session.status == SessionStatus.closed:
        return CheckInResult(status=AttendanceStatus.rejected, message="Session already closed.")

    existing_result = await db.execute(
        select(AttendanceRecord).where(
            AttendanceRecord.session_id == session.id,
            AttendanceRecord.student_id == student.id,
        )
    )
    existing = existing_result.scalar_one_or_none()
    if existing:
        return CheckInResult(
            status=AttendanceStatus.rejected,
            message=f"Already checked in as {existing.status.value}.",
            record=existing,
        )

    status = determine_status(now, session.ontime_expires_at, session.late_expires_at)
    reject_reason: str | None = None

    if status == AttendanceStatus.rejected:
        reject_reason = "Check-in is outside allowed time window."

    _ = pin_input
    distance_m: float | None = None
    classroom = session.classroom

    if lat is None or lng is None:
        status = AttendanceStatus.rejected
        reject_reason = "Location is required."
    elif not classroom or classroom.class_lat is None or classroom.class_lng is None:
        status = AttendanceStatus.rejected
        reject_reason = "Class location is not configured."
    else:
        distance_m = haversine_distance_m(classroom.class_lat, classroom.class_lng, lat, lng)
        if not inside_radius_m(distance_m, classroom.allowed_radius_m):
            status = AttendanceStatus.rejected
            reject_reason = "Outside allowed classroom area."

    record = AttendanceRecord(
        session_id=session.id,
        student_id=student.id,
        checked_in_at=now,
        lat=lat,
        lng=lng,
        distance_from_class_m=distance_m,
        status=status,
        reject_reason=reject_reason,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    if status == AttendanceStatus.present:
        return CheckInResult(status=status, message="Check-in successful (present).", record=record)
    if status == AttendanceStatus.late:
        return CheckInResult(status=status, message="Check-in successful (late).", record=record)
    return CheckInResult(status=status, message=reject_reason or "Check-in rejected.", record=record)


async def refresh_session_status(db: AsyncSession, session: Session) -> Session:
    now = utcnow()
    if now > session.late_expires_at:
        session.status = SessionStatus.closed
    elif now > session.ontime_expires_at:
        session.status = SessionStatus.late_window
    else:
        session.status = SessionStatus.active
    await db.commit()
    await db.refresh(session)
    return session


async def close_expired_sessions(db: AsyncSession) -> int:
    now = utcnow()
    result = await db.execute(select(Session).where(Session.status != SessionStatus.closed))
    sessions = result.scalars().all()
    updated = 0
    for session in sessions:
        if now > session.late_expires_at:
            session.status = SessionStatus.closed
            updated += 1
        elif now > session.ontime_expires_at and session.status != SessionStatus.late_window:
            session.status = SessionStatus.late_window
            updated += 1
    if updated:
        await db.commit()
    return updated
