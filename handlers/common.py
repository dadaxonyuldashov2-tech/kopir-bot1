from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

import database as db
from keyboards import lang_keyboard, main_menu_keyboard
from texts import t

router = Router()

@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    user = await db.get_user(message.from_user.id)
    if user:
        lang = user['language']
        await message.answer(t(lang, 'welcome'), reply_markup=main_menu_keyboard(lang))
    else:
        await message.answer(t('uz', 'choose_lang'), reply_markup=lang_keyboard())

@router.callback_query(F.data.startswith("lang_"))
async def choose_language(callback: CallbackQuery):
    lang = callback.data.split("_")[1]
    await db.add_user(
        callback.from_user.id,
        callback.from_user.username,
        callback.from_user.full_name,
        lang
    )
    await db.update_user_language(callback.from_user.id, lang)
    await callback.message.delete()
    await callback.message.answer(t(lang, 'welcome'), reply_markup=main_menu_keyboard(lang))

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    lang = await db.get_user_language(callback.from_user.id)
    await callback.message.delete()
    await callback.message.answer(t(lang, 'main_menu'), reply_markup=main_menu_keyboard(lang))

@router.callback_query(F.data == "noop")
async def noop(callback: CallbackQuery):
    await callback.answer()
