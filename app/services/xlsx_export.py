from __future__ import annotations

from io import BytesIO
from typing import Iterable

from openpyxl import Workbook

from app.db.models import AttendanceRecord


def _sort_key(record: AttendanceRecord) -> tuple[str, str]:
    student_name = ""
    student_id = ""
    if record.student:
        student_name = record.student.full_name or ""
        student_id = record.student.student_id or ""
    return student_name.lower(), student_id.lower()


def build_attendance_xlsx(records: Iterable[AttendanceRecord]) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Attendance"

    headers = [
        "student_name",
        "student_id",
        "telegram_user_id",
        "telegram_username",
        "check_in_time",
        "latitude",
        "longitude",
        "distance_from_class_m",
        "status",
        "reject_reason",
        "override_reason",
    ]
    sheet.append(headers)

    sorted_records = sorted(records, key=_sort_key)
    for record in sorted_records:
        student = record.student
        sheet.append(
            [
                student.full_name if student else None,
                student.student_id if student else None,
                student.telegram_user_id if student else None,
                student.telegram_username if student else None,
                record.checked_in_at.isoformat() if record.checked_in_at else None,
                record.lat,
                record.lng,
                record.distance_from_class_m,
                record.status.value if record.status else None,
                record.reject_reason,
                record.override_reason,
            ]
        )

    output = BytesIO()
    workbook.save(output)
    return output.getvalue()

