from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from utils.db import add_user

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username
    await add_user(user_id, username)

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🖥️ Подобрать сборку", callback_data="build")],
        [InlineKeyboardButton(text="📊 Сравнить сборки", callback_data="compare")],
        [InlineKeyboardButton(text="💎 Премиум", callback_data="premium")]
    ])

    await message.answer(
        "🎮 Привет! Я помогу подобрать оптимальную сборку ПК под твой бюджет и игры.\n\n"
        "Выбери действие:",
        reply_markup=keyboard
    )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "📖 Как пользоваться:\n"
        "1. Нажми «Подобрать сборку»\n"
        "2. Введи бюджет (например: 70000)\n"
        "3. Укажи игры, в которые хочешь играть\n\n"
        "Бесплатно: 1 сборка\n"
        "Премиум: сравнение 3-х вариантов, сохранение в профиль"
    )

@router.callback_query(lambda c: c.data == "build")
async def callback_build(callback: types.CallbackQuery):
    await callback.message.delete()
    msg = await callback.message.answer(
        "💰 Введи свой бюджет в рублях (целое число):\n\n"
        "Пример: 80000"
    )
    # Сохраняем состояние — пользователь ожидает ввода бюджета
    # Для простоты используем временное хранилище в памяти
    # В реальном проекте лучше использовать FSM (aiogram.fsm)
    callback.bot.data = getattr(callback.bot, "data", {})
    callback.bot.data[callback.from_user.id] = {"state": "waiting_budget"}
    await msg

@router.callback_query(lambda c: c.data == "premium")
async def callback_premium(callback: types.CallbackQuery):
    await callback.message.answer(
        "💎 Премиум-доступ:\n"
        "✅ Сравнение 3-х вариантов сборок\n"
        "✅ Сохранение сборок в профиль\n"
        "✅ Учёт совместимости корпуса и БП\n"
        "✅ Доступ к закрытому каналу\n\n"
        "💰 250₽ / месяц\n"
        "Оплата через Telegram Stars — скоро!"
    )