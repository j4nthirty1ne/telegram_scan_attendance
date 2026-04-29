from aiogram.fsm.state import State, StatesGroup


class RegistrationState(StatesGroup):
    waiting_full_name = State()


class CheckInState(StatesGroup):
    waiting_location = State()
