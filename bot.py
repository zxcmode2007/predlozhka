import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton
)
import os
BOT_TOKEN = os.getenv('9006204771:AAEhA_9ztB4KmS1Ujilmwc4LVXfnJhHgiwA')
CHANNEL_ID = os.getenv('@dj16092027')  # или -100xxxxxxxxxx

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


class Form(StatesGroup):
    waiting_title = State()
    waiting_audio = State()


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Предложить по названию", callback_data="by_title")],
        [InlineKeyboardButton(text="🎵 Предложить аудиофайл", callback_data="by_audio")],
    ])


@dp.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Добро пожаловать в предложку проекта «16.01.????»!\n\n"
        "Выберите вариант предложения:",
        reply_markup=main_menu_kb()
    )


@dp.callback_query(F.data == "by_title")
async def choose_title(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Form.waiting_title)
    await callback.message.edit_text(
        "📝 Напишите название трека (можно с исполнителем).\n\n"
        "Например: «Исполнитель — Название»"
    )
    await callback.answer()


@dp.callback_query(F.data == "by_audio")
async def choose_audio(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Form.waiting_audio)
    await callback.message.edit_text(
        "🎵 Пришлите аудиофайл (или документ с аудио)."
    )
    await callback.answer()


# --- Обработка названия ---
@dp.message(Form.waiting_title, F.text)
async def handle_title(message: Message, state: FSMContext):
    user = message.from_user
    text = (
        f"📝 <b>Предложение по названию</b>\n\n"
        f"<b>Трек:</b> {message.text}\n"
        f"<b>От:</b> {user.full_name}"
        + (f" (@{user.username})" if user.username else "")
    )
    try:
        await bot.send_message(CHANNEL_ID, text, parse_mode="HTML")
        await message.answer("✅ Ваше предложение отправлено в канал! Спасибо.")
    except Exception as e:
        await message.answer(f"❌ Не удалось отправить: {e}")

    await state.clear()
    await message.answer("Хотите предложить ещё?", reply_markup=main_menu_kb())


# --- Обработка аудио ---
@dp.message(Form.waiting_audio, F.audio | F.document)
async def handle_audio(message: Message, state: FSMContext):
    user = message.from_user
    audio = message.audio or message.document

    # проверка, что документ — аудио
    if message.document and not (message.document.mime_type or "").startswith("audio"):
        await message.answer("⚠️ Это не аудиофайл. Пришлите именно аудио.")
        return

    caption = (
        f"🎵 <b>Предложение (аудиофайл)</b>\n"
        f"<b>От:</b> {user.full_name}"
        + (f" (@{user.username})" if user.username else "")
    )
    if message.caption:
        caption += f"\n<b>Комментарий:</b> {message.caption}"

    try:
        await bot.send_audio(
            chat_id=CHANNEL_ID,
            audio=audio.file_id,
            caption=caption,
            parse_mode="HTML",
        )
        await message.answer("✅ Аудио отправлено в канал! Спасибо.")
    except Exception as e:
        await message.answer(f"❌ Не удалось отправить: {e}")

    await state.clear()
    await message.answer("Хотите предложить ещё?", reply_markup=main_menu_kb())


# --- Если в состоянии ожидания прислали что-то не то ---
@dp.message(Form.waiting_title)
async def wrong_title(message: Message):
    await message.answer("⚠️ Пришлите название текстом.")


@dp.message(Form.waiting_audio)
async def wrong_audio(message: Message):
    await message.answer("⚠️ Пришлите именно аудиофайл.")


# --- Команда /cancel ---
@dp.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Отменено.", reply_markup=main_menu_kb())


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
