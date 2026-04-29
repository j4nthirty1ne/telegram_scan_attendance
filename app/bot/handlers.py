from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from aiogram import F, Router
from aiogram.enums import ChatMemberStatus
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    BufferedInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from sqlalchemy import desc, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.bot.states import CheckInState, RegistrationState
from app.config import get_settings
from app.db.models import AttendanceRecord, Session, Student
from app.db.session import AsyncSessionLocal
from app.services.analytics import fetch_group_pilot_metrics
from app.services.attendance import (
    check_in_student,
    create_session,
    get_classroom_by_group_id,
    get_or_create_classroom,
    get_session_with_class,
    get_student_by_telegram_user_id,
    refresh_session_status,
    register_student,
    set_class_late_window,
    update_class_location,
)
from app.services.qr_image import build_qr_png
from app.services.qr_token import create_session_token, parse_session_token
from app.services.xlsx_export import build_attendance_xlsx


router = Router(name="attendance-router")
settings = get_settings()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def location_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Share Location & Check In", request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def attendance_link_keyboard(deep_link: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Open Attendance", url=deep_link)]]
    )


def parse_session_duration(command: CommandObject | None) -> int:
    if not command or not command.args:
        return settings.default_session_seconds
    args = command.args.strip()
    try:
        value = int(args)
    except ValueError:
        return settings.default_session_seconds
    if value < 30 or value > 3600:
        return settings.default_session_seconds
    return value


def parse_location_args(command: CommandObject | None) -> tuple[float, float, int | None] | None:
    if not command or not command.args:
        return None
    parts = command.args.split()
    if len(parts) not in {2, 3}:
        return None
    try:
        lat = float(parts[0])
        lng = float(parts[1])
        radius = int(parts[2]) if len(parts) == 3 else None
    except ValueError:
        return None
    if radius is not None and radius <= 0:
        return None
    return lat, lng, radius


def parse_late_window_minutes(command: CommandObject | None) -> int | None:
    if not command or not command.args:
        return None
    raw = command.args.strip()
    try:
        value = int(raw)
    except ValueError:
        return None
    if value < 0 or value > 120:
        return None
    return value


def parse_report_days(command: CommandObject | None) -> int | None:
    if not command or not command.args:
        return 14
    raw = command.args.strip()
    try:
        value = int(raw)
    except ValueError:
        return None
    if value < 1 or value > 90:
        return None
    return value


async def is_group_admin_or_owner(message: Message) -> bool:
    if not message.from_user:
        return False
    try:
        member = await message.bot.get_chat_member(message.chat.id, message.from_user.id)
    except Exception:
        return False
    return member.status in {ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR}


@router.message(Command("start_session"))
async def start_session(message: Message, command: CommandObject) -> None:
    if message.chat.type not in {"group", "supergroup"}:
        await message.answer("Use /start_session inside your class group.")
        return
    if not await is_group_admin_or_owner(message):
        await message.answer("Only group admins can start attendance sessions.")
        return

    duration_seconds = parse_session_duration(command)

    async with AsyncSessionLocal() as db:
        classroom = await get_or_create_classroom(
            db=db,
            group_id=message.chat.id,
            group_name=message.chat.title or "Class Group",
            default_radius_m=settings.default_geofence_radius_m,
            default_late_window_min=settings.default_late_window_minutes,
        )
        session = await create_session(
            db=db,
            classroom=classroom,
            created_by_telegram_user_id=message.from_user.id if message.from_user else 0,
            duration_seconds=duration_seconds,
        )

    token = create_session_token(session.id, session.late_expires_at)
    bot_username = settings.bot_username or "your_bot_username"
    deep_link = f"https://t.me/{bot_username}?start={token}"
    qr_png = build_qr_png(deep_link)
    qr_photo = BufferedInputFile(qr_png, filename=f"session_{session.id}.png")

    caption_lines = [
        "Attendance is now open.",
        f"On-time check-in: {duration_seconds // 60} minutes",
        f"Late check-in: {classroom.late_window_minutes} minutes",
        f"Session code: {str(session.id)[:8]}",
        "",
        "How to check in:",
        "1. Scan this QR (or tap Open Attendance).",
        "2. Tap Share Location & Check In.",
        "",
        "Backup link:",
        deep_link,
    ]

    await message.answer_photo(
        photo=qr_photo,
        caption="\n".join(caption_lines),
        reply_markup=attendance_link_keyboard(deep_link),
    )


@router.message(Command("set_class_location"))
async def set_class_location(message: Message, command: CommandObject) -> None:
    if message.chat.type not in {"group", "supergroup"}:
        await message.answer("Use /set_class_location in your class group.")
        return
    if not await is_group_admin_or_owner(message):
        await message.answer("Only group admins can change class settings.")
        return

    parsed = parse_location_args(command)
    if not parsed:
        await message.answer(
            "Usage: /set_class_location <lat> <lng> [radius_m]\n"
            "Example: /set_class_location 11.5564 104.9282 100"
        )
        return
    lat, lng, radius = parsed

    async with AsyncSessionLocal() as db:
        await get_or_create_classroom(
            db=db,
            group_id=message.chat.id,
            group_name=message.chat.title or "Class Group",
            default_radius_m=settings.default_geofence_radius_m,
            default_late_window_min=settings.default_late_window_minutes,
        )
        classroom = await update_class_location(
            db=db,
            group_id=message.chat.id,
            lat=lat,
            lng=lng,
            radius_m=radius,
        )

    if not classroom:
        await message.answer("Class not found.")
        return

    await message.answer(
        f"Class location updated.\nLat: {classroom.class_lat}\nLng: {classroom.class_lng}\n"
        f"Radius: {classroom.allowed_radius_m}m"
    )


@router.message(Command("set_late_window"))
async def set_late_window(message: Message, command: CommandObject) -> None:
    if message.chat.type not in {"group", "supergroup"}:
        await message.answer("Use /set_late_window in your class group.")
        return
    if not await is_group_admin_or_owner(message):
        await message.answer("Only group admins can change class settings.")
        return

    minutes = parse_late_window_minutes(command)
    if minutes is None:
        await message.answer("Usage: /set_late_window <minutes>\nAllowed range: 0-120")
        return

    async with AsyncSessionLocal() as db:
        await get_or_create_classroom(
            db=db,
            group_id=message.chat.id,
            group_name=message.chat.title or "Class Group",
            default_radius_m=settings.default_geofence_radius_m,
            default_late_window_min=settings.default_late_window_minutes,
        )
        classroom = await set_class_late_window(db=db, group_id=message.chat.id, late_window_minutes=minutes)

    if not classroom:
        await message.answer("Class not found.")
        return
    await message.answer(f"Late window updated: {classroom.late_window_minutes} minute(s).")


@router.message(Command("export_last_session"))
async def export_last_session(message: Message) -> None:
    if message.chat.type not in {"group", "supergroup"}:
        await message.answer("Use /export_last_session inside your class group.")
        return

    async with AsyncSessionLocal() as db:
        classroom = await get_classroom_by_group_id(db, message.chat.id)
        if not classroom:
            await message.answer("Class is not configured yet. Start a session first.")
            return

        result = await db.execute(
            select(Session)
            .where(Session.class_id == classroom.id)
            .options(joinedload(Session.attendance_records).joinedload(AttendanceRecord.student))
            .order_by(desc(Session.started_at))
            .limit(1)
        )
        latest_session = result.unique().scalars().first()
        if not latest_session:
            await message.answer("No session found for this class.")
            return

        file_bytes = build_attendance_xlsx(latest_session.attendance_records)
        filename = f"attendance_{latest_session.started_at.strftime('%Y%m%d_%H%M%S')}.xlsx"
        document = BufferedInputFile(file_bytes, filename=filename)
        await message.answer_document(document=document, caption="Latest attendance export.")


@router.message(Command("pilot_report"))
async def pilot_report(message: Message, command: CommandObject) -> None:
    if message.chat.type not in {"group", "supergroup"}:
        await message.answer("Use /pilot_report in your class group.")
        return
    if not await is_group_admin_or_owner(message):
        await message.answer("Only group admins can view pilot metrics.")
        return

    days = parse_report_days(command)
    if days is None:
        await message.answer("Usage: /pilot_report [days]\nAllowed range: 1-90")
        return

    async with AsyncSessionLocal() as db:
        metrics = await fetch_group_pilot_metrics(db=db, group_id=message.chat.id, days=days)
        if not metrics:
            await message.answer("Class not found. Start a session first.")
            return

    await message.answer(
        f"Pilot Metrics ({metrics.window_days} days)\n"
        f"Class: {metrics.class_name}\n"
        f"Sessions: {metrics.total_sessions}\n"
        f"Closed Sessions: {metrics.closed_sessions}\n"
        f"Total Check-ins: {metrics.total_records}\n"
        f"Present: {metrics.present_count}\n"
        f"Late: {metrics.late_count}\n"
        f"Rejected: {metrics.rejected_count}\n"
        f"Manual Override: {metrics.manual_override_count}\n"
        f"Unique Students: {metrics.unique_students}\n"
        f"Success Rate: {metrics.success_rate * 100:.1f}%\n"
        f"Rejection Rate: {metrics.rejection_rate * 100:.1f}%"
    )


@router.message(CommandStart())
async def handle_start(message: Message, command: CommandObject, state: FSMContext) -> None:
    if message.chat.type != "private":
        await message.answer("Open this command in private chat with the bot.")
        return

    token = (command.args or "").strip()
    if not token:
        await message.answer("Scan class QR to start attendance check-in.")
        return

    session_id = parse_session_token(token)
    if not session_id:
        await message.answer("Invalid token.")
        return

    async with AsyncSessionLocal() as db:
        session = await get_session_with_class(db, session_id)
        if not session:
            await message.answer("Session not found.")
            return
        session = await refresh_session_status(db, session)
        if session.status.value == "closed" or utcnow() > session.late_expires_at:
            await message.answer("Session already closed.")
            return

        telegram_user_id = message.from_user.id if message.from_user else 0
        student = await get_student_by_telegram_user_id(db, telegram_user_id)
        if not student:
            await state.set_state(RegistrationState.waiting_full_name)
            await state.update_data(session_id=str(session.id))
            await message.answer("First-time setup: send your full name.")
            return

        await state.set_state(CheckInState.waiting_location)
        await state.update_data(session_id=str(session.id))
        await message.answer(
            "Tap Share Location & Check In.",
            reply_markup=location_keyboard(),
        )


@router.message(RegistrationState.waiting_full_name)
async def collect_full_name_and_checkin(message: Message, state: FSMContext) -> None:
    full_name = (message.text or "").strip()
    if not full_name:
        await message.answer("Full name cannot be empty. Send your full name.")
        return

    data = await state.get_data()
    session_id_raw = data.get("session_id")
    if not session_id_raw:
        await state.clear()
        await message.answer("Session context expired. Please scan QR again.")
        return

    try:
        session_id = UUID(session_id_raw)
    except ValueError:
        await state.clear()
        await message.answer("Session context invalid. Please scan QR again.")
        return

    telegram_user_id = message.from_user.id if message.from_user else 0
    telegram_username = message.from_user.username if message.from_user else None

    async with AsyncSessionLocal() as db:
        try:
            await register_student(
                db=db,
                telegram_user_id=telegram_user_id,
                telegram_username=telegram_username,
                student_id=None,
                full_name=full_name,
            )
        except IntegrityError:
            await state.clear()
            await message.answer("Registration failed: Student ID or Telegram account already registered.")
            return

    await state.set_state(CheckInState.waiting_location)
    await state.update_data(session_id=str(session_id))
    await message.answer(
        "Registration complete. Tap Share Location & Check In.",
        reply_markup=location_keyboard(),
    )


@router.message(CheckInState.waiting_location, F.location)
async def collect_location_and_checkin(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    session_id_raw = data.get("session_id")
    if not session_id_raw:
        await state.clear()
        await message.answer("Session context missing. Please scan QR again.", reply_markup=ReplyKeyboardRemove())
        return

    try:
        session_id = UUID(session_id_raw)
    except ValueError:
        await state.clear()
        await message.answer("Session context invalid. Please scan QR again.", reply_markup=ReplyKeyboardRemove())
        return

    telegram_user_id = message.from_user.id if message.from_user else 0
    location = message.location

    async with AsyncSessionLocal() as db:
        student = await get_student_by_telegram_user_id(db, telegram_user_id)
        if not student:
            await state.clear()
            await message.answer(
                "Student profile not found. Please scan QR and register again.",
                reply_markup=ReplyKeyboardRemove(),
            )
            return

        result = await check_in_student(
            db=db,
            session_id=session_id,
            student=student,
            lat=location.latitude,
            lng=location.longitude,
        )
        await message.answer(result.message, reply_markup=ReplyKeyboardRemove())

    await state.clear()


@router.message(CheckInState.waiting_location)
async def waiting_location_reminder(message: Message) -> None:
    await message.answer(
        "Please tap Share Location & Check In.",
        reply_markup=location_keyboard(),
    )


@router.message(Command("my_status"))
async def my_status(message: Message) -> None:
    if message.chat.type != "private":
        await message.answer("Use /my_status in private chat.")
        return

    telegram_user_id = message.from_user.id if message.from_user else 0
    async with AsyncSessionLocal() as db:
        student_result = await db.execute(select(Student).where(Student.telegram_user_id == telegram_user_id))
        student = student_result.scalar_one_or_none()
        if not student:
            await message.answer("You are not registered yet. Scan class QR first.")
            return

        record_result = await db.execute(
            select(AttendanceRecord)
            .where(AttendanceRecord.student_id == student.id)
            .order_by(desc(AttendanceRecord.checked_in_at))
            .limit(1)
            .options(joinedload(AttendanceRecord.session))
        )
        record = record_result.scalar_one_or_none()
        if not record:
            await message.answer("No attendance records found yet.")
            return

        await message.answer(
            f"Last status: {record.status.value}\n"
            f"Checked in: {record.checked_in_at.isoformat()}\n"
            f"Reason: {record.reject_reason or '-'}"
        )
