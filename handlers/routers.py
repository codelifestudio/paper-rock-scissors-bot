import random
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from base.database import db
from handlers.states import ProfileUpdate

router = Router()
game_buffer = {} # {user_id: [wins, losses, draws]}

@router.message(Command("start"))
async def start_handler(message: types.Message):
    db.add_user(message.from_user.id, message.from_user.full_name)
    count = db.get_user_count()
    await message.answer(f"Salem {message.from_user.full_name}\n"
                         f"Biz sizdi ko`rgenimizden quwanishlimiz!. Hazirshe  {count} kisi ko`rip otir.")

@router.message(Command("stats"))
async def stats_handler(message: types.Message):
    user = db.get_user(message.from_user.id)
    if user:
        name, w, l, d = user
        await message.answer(f"Ati: {name}\nJeńisler sani: {w}\nJeńilisler sani: {l}\nTen`likler: {d}")

@router.message(Command("profile"))
async def profile_handler(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.button(text="Update", callback_data="update_profile")
    await message.answer("Frofilinizdi jan`alaw ushin tomendegi knopkani basin'!:", reply_markup=builder.as_markup())

@router.callback_query(F.data == "update_profile")
async def update_name_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer("Atin`izdi kiritin`:")
    await state.set_state(ProfileUpdate.waiting_for_name)
    await callback.answer()

@router.message(ProfileUpdate.waiting_for_name)
async def process_new_name(message: types.Message, state: FSMContext):
    db.update_name(message.from_user.id, message.text)
    await message.answer(f"Atiniz ozgertildi: {message.text}")
    await state.clear()

@router.message(Command("game"))
async def game_start(message: types.Message):
    kb = ReplyKeyboardBuilder()
    for item in ["Tas ✊", "Qagaz ✋", "Qayshi ✌️", "💾 Saqlaw"]:
        kb.button(text=item)
    await message.answer("Tan`lan`:", reply_markup=kb.as_markup(resize_keyboard=True))

@router.message(F.text.in_(["Tas ✊", "Qagaz ✋", "Qayshi ✌️"]))
async def play_logic(message: types.Message):
    user_id = message.from_user.id
    user_choice = message.text.split()[0]
    bot_choice = random.choice(["Tas", "Qagaz", "Qayshi"])
    
    if user_id not in game_buffer:
        game_buffer[user_id] = [0, 0, 0]

    if user_choice == bot_choice:
        res = "Ten`!"
        game_buffer[user_id][2] += 1
    elif (user_choice == "Tas" and bot_choice == "Qayshi") or \
         (user_choice == "Qagaz" and bot_choice == "Tas") or \
         (user_choice == "Qayshi" and bot_choice == "Qagaz"):
        res = "Uttin`iz!"
        game_buffer[user_id][0] += 1
    else:
        res = "Utildin`iz!"
        game_buffer[user_id][1] += 1
    
    await message.answer(f"Bot: {bot_choice}\nNatiyje: {res}\n(Saqlaw ushin knopkani basin')")

@router.message(F.text == "💾 Saqlaw")
async def save_to_db(message: types.Message):
    user_id = message.from_user.id
    if user_id in game_buffer:
        d = game_buffer[user_id]
        db.save_batch_results([(d[0], d[1], d[2], user_id)])
        del game_buffer[user_id]
        await message.answer("Natiyjeler bazaga jiberildi!")
    else:
        await message.answer("Jan`a maglumat joq!")