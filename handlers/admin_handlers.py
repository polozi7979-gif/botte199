import datetime
from aiogram import Router, F, types, Bot
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database
from config import ADMIN_IDS
from keyboards.admin_kb import get_admin_kb, get_cancel_kb
from keyboards.main_kb import get_main_kb

router = Router()

class BroadcastState(StatesGroup):
    waiting_for_content = State()

class GivePeachesState(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_amount = State()

# Middleware to check admin rights for this router could be added, 
# but for simplicity we check in handlers or use a filter.
# Let's use a filter for the router.

@router.message(Command("admin"))
async def cmd_admin(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    await message.answer("Админ-панель, для выхода пропишите /start", reply_markup=get_admin_kb())

@router.message(F.text == "📊 Статистика")
async def admin_stats(message: types.Message, db: Database):
    if message.from_user.id not in ADMIN_IDS: return
    
    total_users = await db.count_users()
    new_users = await db.count_new_users_since(datetime.datetime.now() - datetime.timedelta(days=1))
    
    await message.answer(
        f"📊 <b>Статистика</b>\n\n"
        f"Всего пользователей: {total_users}\n"
        f"Новых за 24ч: {new_users}",
        parse_mode="HTML"
    )

# Broadcast
@router.message(F.text == "📢 Рассылка")
async def start_broadcast(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS: return
    await state.set_state(BroadcastState.waiting_for_content)
    await message.answer("Отправьте сообщение для рассылки (текст или фото+текст).", reply_markup=get_cancel_kb())

@router.message(StateFilter(BroadcastState.waiting_for_content), F.text == "Отмена")
async def cancel_broadcast(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Рассылка отменена.", reply_markup=get_admin_kb())

@router.message(StateFilter(BroadcastState.waiting_for_content))
async def process_broadcast(message: types.Message, state: FSMContext, db: Database, bot: Bot):
    users = await db.get_all_users()
    count = 0
    
    for user_id in users:
        try:
            await message.copy_to(user_id)
            count += 1
        except Exception:
            pass # Ignore errors
            
    await state.clear()
    await message.answer(f"Рассылка завершена. Отправлено: {count}", reply_markup=get_admin_kb())

# Give Peaches
@router.message(F.text == "➕ Выдать персики")
async def start_give_peaches(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS: return
    await state.set_state(GivePeachesState.waiting_for_user_id)
    await message.answer("Введите ID пользователя:", reply_markup=get_cancel_kb())

@router.message(StateFilter(GivePeachesState.waiting_for_user_id), F.text == "Отмена")
async def cancel_give(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Отменено.", reply_markup=get_admin_kb())

@router.message(StateFilter(GivePeachesState.waiting_for_user_id))
async def process_user_id(message: types.Message, state: FSMContext):
    try:
        user_id = int(message.text)
        await state.update_data(user_id=user_id)
        await state.set_state(GivePeachesState.waiting_for_amount)
        await message.answer("Введите количество персиков:")
    except ValueError:
        await message.answer("Некорректный ID. Попробуйте снова.")

@router.message(StateFilter(GivePeachesState.waiting_for_amount))
async def process_amount(message: types.Message, state: FSMContext, db: Database, bot: Bot):
    try:
        amount = int(message.text)
        data = await state.get_data()
        user_id = data['user_id']
        
        await db.change_balance(user_id, amount)
        await db.add_payment(user_id, amount, 0) # Log as payment with 0 fiat
        
        try:
            await bot.send_message(user_id, f"Администратор начислил вам {amount} 🍑")
        except:
            pass
            
        await state.clear()
        await message.answer(f"Начислено {amount} персиков пользователю {user_id}.", reply_markup=get_admin_kb())
    except ValueError:
        await message.answer("Некорректное число.")
