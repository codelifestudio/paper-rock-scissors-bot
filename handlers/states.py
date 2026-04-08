from aiogram.fsm.state import State, StatesGroup

class ProfileUpdate(StatesGroup):
    waiting_for_name = State()