from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove

import database as db
from config import ADMIN_ID
from keyboards import *
from texts import t
from states import ReservationStates

router = Router()

@router.message(F.text.in_(["🪑 Stol bron qilish", "🪑 Бронирование стола"]))
async def start_reservation(message: Message, state: FSMContext):
    await state.clear()
    lang = await db.get_user_language(message.from_user.id)
    tables = await db.get_tables()
    if not tables:
        await message.answer(t(lang, 'no_tables'))
        return
    await state.set_state(ReservationStates.select_table)
    await message.answer(t(lang, 'select_table'), reply_markup=tables_keyboard(tables, lang))

@router.callback_query(ReservationStates.select_table, F.data.startswith("table_"))
async def select_table(callback: CallbackQuery, state: FSMContext):
    table_id = int(callback.data.split("_")[1])
    lang = await db.get_user_language(callback.from_user.id)
    await state.update_data(table_id=table_id)
    await state.set_state(ReservationStates.guests)
    await callback.message.edit_text(t(lang, 'enter_guests'))

@router.message(ReservationStates.guests)
async def enter_guests(message: Message, state: FSMContext):
    lang = await db.get_user_language(message.from_user.id)
    if not message.text.isdigit():
        await message.answer(t(lang, 'invalid_input'))
        return
    await state.update_data(guests=int(message.text))
    await state.set_state(ReservationStates.date)
    await message.answer(t(lang, 'select_date'), reply_markup=dates_keyboard(lang))

@router.callback_query(ReservationStates.date, F.data.startswith("date_"))
async def select_date(callback: CallbackQuery, state: FSMContext):
    date = callback.data.split("_")[1]
    lang = await db.get_user_language(callback.from_user.id)
    await state.update_data(date=date)
    await state.set_state(ReservationStates.time)
    await callback.message.edit_text(t(lang, 'select_time'), reply_markup=times_keyboard(lang))

@router.callback_query(ReservationStates.time, F.data.startswith("time_"))
async def select_time(callback: CallbackQuery, state: FSMContext):
    time = callback.data.split("_")[1]
    lang = await db.get_user_language(callback.from_user.id)
    await state.update_data(time=time)
    await state.set_state(ReservationStates.food)
    await callback.message.edit_text(t(lang, 'want_food'), reply_markup=yes_no_keyboard(lang))

@router.callback_query(ReservationStates.food, F.data == "res_food_yes")
async def res_food_yes(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    await state.update_data(mode='reservation', food_cart={})
    categories = await db.get_categories()
    if not categories:
        await callback.answer(t(lang, 'no_categories'))
        return
    # Delivery handler savatni ishlatadi, shu yerda ham shu yo'l
    from handlers.delivery import set_cart
    set_cart(callback.from_user.id, {})
    await callback.message.edit_text(t(lang, 'menu'), reply_markup=categories_keyboard(categories, lang))

@router.callback_query(ReservationStates.food, F.data == "res_food_no")
async def res_food_no(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    await state.update_data(food_total=0, food_cart={})
    await state.set_state(ReservationStates.phone)
    await callback.message.edit_text(t(lang, 'enter_phone'))

@router.callback_query(F.data.in_(["pay_50", "pay_100"]))
async def select_payment(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    data = await state.get_data()
    total = data.get('food_total', 0)
    percent = 50 if callback.data == "pay_50" else 100
    payment_amount = total * percent // 100
    await state.update_data(payment_percent=percent, payment_amount=payment_amount)
    await state.set_state(ReservationStates.phone)
    await callback.message.edit_text(t(lang, 'enter_phone'))

@router.message(ReservationStates.phone)
async def res_phone(message: Message, state: FSMContext):
    lang = await db.get_user_language(message.from_user.id)
    await state.update_data(phone=message.text)
    data = await state.get_data()
    payment_amount = data.get('payment_amount', 0)

    card = await db.get_setting('card_number')
    owner = await db.get_setting('card_owner')

    from handlers.delivery import get_cart, format_cart
    cart = get_cart(message.from_user.id)
    if cart:
        items_text, total = format_cart(cart, lang)
        await state.update_data(food_total=total, food_cart=dict(cart))
        payment_amount = total * data.get('payment_percent', 100) // 100
        await state.update_data(payment_amount=payment_amount)
        await message.answer(t(lang, 'order_summary', items=items_text, total=f"{total:,}"))

    text = f"💳 To'lov miqdori: {payment_amount:,} so'm\n\n" if lang == 'uz' else f"💳 Сумма оплаты: {payment_amount:,} сум\n\n"
    await message.answer(
        text + t(lang, 'payment_info', card=card, owner=owner),
        parse_mode="HTML"
    )
    await state.set_state(ReservationStates.receipt)
    await message.answer(t(lang, 'send_receipt'))

@router.message(ReservationStates.receipt, F.photo)
async def res_receipt(message: Message, state: FSMContext):
    lang = await db.get_user_language(message.from_user.id)
    data = await state.get_data()

    from handlers.delivery import get_cart, format_cart, set_cart
    cart = get_cart(message.from_user.id)
    total = data.get('food_total', 0)

    res_id = await db.create_reservation(
        message.from_user.id,
        data.get('table_id'),
        data.get('phone'),
        data.get('guests'),
        data.get('date'),
        data.get('time'),
        total,
        data.get('payment_percent', 100),
        data.get('payment_amount', 0)
    )

    if cart:
        items = [{'id': v['id'], 'name': v['name_uz'], 'qty': v['qty'], 'price': v['price']} for v in cart.values()]
        await db.add_reservation_items(res_id, items)

    photo_id = message.photo[-1].file_id
    await db.update_reservation_receipt(res_id, photo_id)

    # Stol ma'lumoti
    table = await db.get_table(data.get('table_id'))
    items_text, _ = format_cart(cart, 'uz') if cart else ("Taom buyurtma yo'q", 0)

    admin_text = (
        f"🆕 Yangi bron #{res_id}\n"
        f"👤 Mijoz: @{message.from_user.username or 'Noma\'lum'}\n"
        f"📞 Tel: {data.get('phone')}\n"
        f"🪑 Stol: #{table['table_number']} ({table['capacity']} kishilik)\n"
        f"👥 Odam soni: {data.get('guests')}\n"
        f"📅 Sana: {data.get('date')}\n"
        f"🕐 Vaqt: {data.get('time')}\n"
        f"🍽️ Buyurtma:\n{items_text}\n"
        f"💰 Jami: {total:,} so'm\n"
        f"💳 To'lov: {data.get('payment_percent')}% = {data.get('payment_amount', 0):,} so'm"
    )
    await message.bot.send_message(ADMIN_ID, admin_text)
    await message.bot.send_photo(
        ADMIN_ID, photo_id,
        caption=f"🧾 Bron #{res_id} cheki",
        reply_markup=confirm_order_keyboard(lang, res_id, 'reservation')
    )

    set_cart(message.from_user.id, {})
    await state.clear()
    await message.answer(
        t(lang, 'reservation_sent').format(res_id),
        reply_markup=main_menu_keyboard(lang)
    )
