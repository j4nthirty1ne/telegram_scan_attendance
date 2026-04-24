from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from datetime import timedelta

from aiogram import Bot
from aiogram.types import BufferedInputFile
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import AttendanceRecord, AttendanceStatus, Session, SessionStatus
from app.services.xlsx_export import build_attendance_xlsx


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class SessionSummary:
    present: int = 0
    late: int = 0
    rejected: int = 0
    manual_override: int = 0

    @property
    def total(self) -> int:
        return self.present + self.late + self.rejected + self.manual_override


def summarize_records(records: list[AttendanceRecord]) -> SessionSummary:
    summary = SessionSummary()
    for record in records:
        if record.status == AttendanceStatus.present:
            summary.present += 1
        elif record.status == AttendanceStatus.late:
            summary.late += 1
        elif record.status == AttendanceStatus.rejected:
            summary.rejected += 1
        elif record.status == AttendanceStatus.manual_override:
            summary.manual_override += 1
    return summary


def build_group_summary_text(session: Session, summary: SessionSummary) -> str:
    session_code = str(session.id)[:8]
    lines = [
        f"Attendance session closed: {session_code}",
        f"Present: {summary.present}",
        f"Late: {summary.late}",
        f"Rejected: {summary.rejected}",
        f"Manual Override: {summary.manual_override}",
        f"Total Records: {summary.total}",
    ]
    return "\n".join(lines)


def compute_backoff_seconds(attempt: int) -> int:
    base = 30
    max_delay = 1800
    return min(base * (2 ** max(attempt - 1, 0)), max_delay)


def should_notify_teacher(attempt: int, last_notified_attempt: int) -> bool:
    if attempt <= last_notified_attempt:
        return False
    # Notify on first serious failure and then progressively.
    notify_points = {1, 3, 6, 10, 15}
    return attempt in notify_points


async def notify_teacher_failure(
    bot: Bot,
    session: Session,
    *,
    error_message: str,
    next_retry_at: datetime,
) -> bool:
    teacher_chat_id = session.created_by_telegram_user_id
    if not teacher_chat_id:
        return False

    safe_error = (error_message or "Unknown error")[:300]
    message = (
        f"Attendance report delivery failed for session {str(session.id)[:8]}.\n"
        f"Attempt: {session.report_attempt_count}\n"
        f"Next retry: {next_retry_at.isoformat()}\n"
        f"Error: {safe_error}"
    )

    try:
        await bot.send_message(chat_id=teacher_chat_id, text=message)
        return True
    except Exception:
        return False


async def deliver_closed_session_reports(db: AsyncSession, bot: Bot) -> int:
    now = utcnow()
    result = await db.execute(
        select(Session)
        .where(
            Session.status == SessionStatus.closed,
            Session.report_sent_at.is_(None),
            or_(Session.report_next_retry_at.is_(None), Session.report_next_retry_at <= now),
        )
        .options(
            joinedload(Session.classroom),
            joinedload(Session.attendance_records).joinedload(AttendanceRecord.student),
        )
    )
    sessions = result.unique().scalars().all()

    delivered = 0
    touched = False
    for session in sessions:
        session.report_attempt_count += 1
        session.report_last_attempt_at = now
        touched = True

        classroom = session.classroom
        if not classroom:
            error_message = "Missing classroom configuration for session."
            session.report_last_error = error_message
            delay_seconds = compute_backoff_seconds(session.report_attempt_count)
            next_retry_at = now + timedelta(seconds=delay_seconds)
            session.report_next_retry_at = next_retry_at
            if should_notify_teacher(session.report_attempt_count, session.report_last_notified_attempt):
                notified = await notify_teacher_failure(
                    bot=bot,
                    session=session,
                    error_message=error_message,
                    next_retry_at=next_retry_at,
                )
                if notified:
                    session.report_last_notified_attempt = session.report_attempt_count
            continue

        summary = summarize_records(session.attendance_records)
        summary_text = build_group_summary_text(session, summary)
        xlsx_bytes = build_attendance_xlsx(session.attendance_records)
        file_name = f"attendance_{session.started_at.strftime('%Y%m%d_%H%M%S')}.xlsx"

        try:
            await bot.send_message(chat_id=classroom.telegram_group_id, text=summary_text)
            await bot.send_document(
                chat_id=classroom.telegram_group_id,
                document=BufferedInputFile(xlsx_bytes, filename=file_name),
                caption="Session attendance export (.xlsx)",
            )
        except Exception as exc:
            error_message = str(exc)
            session.report_last_error = error_message
            delay_seconds = compute_backoff_seconds(session.report_attempt_count)
            next_retry_at = now + timedelta(seconds=delay_seconds)
            session.report_next_retry_at = next_retry_at
            if should_notify_teacher(session.report_attempt_count, session.report_last_notified_attempt):
                notified = await notify_teacher_failure(
                    bot=bot,
                    session=session,
                    error_message=error_message,
                    next_retry_at=next_retry_at,
                )
                if notified:
                    session.report_last_notified_attempt = session.report_attempt_count
            continue

        if session.report_sent_at is None:
            session.report_sent_at = utcnow()
        session.report_last_error = None
        session.report_next_retry_at = None
        delivered += 1

    if touched:
        await db.commit()
    return delivered
