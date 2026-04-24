from aiogram.fsm.state import State, StatesGroup


class RegistrationState(StatesGroup):
    waiting_student_id = State()
    waiting_full_name = State()
