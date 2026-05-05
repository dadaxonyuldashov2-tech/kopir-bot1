from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from config import ADMIN_ID
from keyboards import *
from texts import t
from states import DeliveryStates

router = Router()

# Savat xotirasida saqlanadi (oddiy dict)
carts = {}

def get_cart(user_id):
    return carts.get(user_id, {})

def set_cart(user_id, cart):
    carts[user_id] = cart

def format_cart(cart, lang):
    items_text = ""
    total = 0
    for prod_id, item in cart.items():
        name = item['name_uz'] if lang == 'uz' else item['name_ru']
        subtotal = item['qty'] * item['price']
        total += subtotal
        items_text += f"• {name} x{item['qty']} = {subtotal:,} so'm\n"
    return items_text, total

# ===== MENYU KO'RISH =====
@router.message(F.text.in_(["🍽️ Menyu", "🍽️ Меню"]))
async def show_menu(message: Message, state: FSMContext):
    await state.clear()
    lang = await db.get_user_language(message.from_user.id)
    categories = await db.get_categories()
    if not categories:
        await message.answer(t(lang, 'no_categories'))
        return
    await message.answer(t(lang, 'menu'), reply_markup=categories_keyboard(categories, lang))

# ===== YETKAZIB BERISH =====
@router.message(F.text.in_(["🛵 Yetkazib berish", "🛵 Доставка"]))
async def delivery(message: Message, state: FSMContext):
    await state.clear()
    lang = await db.get_user_language(message.from_user.id)
    set_cart(message.from_user.id, {})
    categories = await db.get_categories()
    if not categories:
        await message.answer(t(lang, 'no_categories'))
        return
    await state.update_data(mode='delivery')
    await message.answer(t(lang, 'menu'), reply_markup=categories_keyboard(categories, lang))

@router.callback_query(F.data == "back_categories")
async def back_to_categories(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    categories = await db.get_categories()
    if not categories:
        await callback.answer(t(lang, 'no_categories'))
        return
    await callback.message.edit_text(t(lang, 'menu'), reply_markup=categories_keyboard(categories, lang))

@router.callback_query(F.data.startswith("cat_"))
async def show_category(callback: CallbackQuery, state: FSMContext):
    cat_id = int(callback.data.split("_")[1])
    lang = await db.get_user_language(callback.from_user.id)
    await state.update_data(current_cat=cat_id)
    products = await db.get_products(cat_id)
    if not products:
        await callback.answer(t(lang, 'no_products'))
        return
    cart = get_cart(callback.from_user.id)
    # Birinchi taomni ko'rsat
    await show_product(callback, products[0], lang, cart, state)

async def show_product(callback, product, lang, cart, state):
    qty = cart.get(str(product['id']), {}).get('qty', 0)
    name = product['name_uz'] if lang == 'uz' else product['name_ru']
    desc = product['description_uz'] if lang == 'uz' else product['description_ru']
    text = f"<b>{name}</b>\n💰 {product['price']:,} so'm"
    if desc:
        text += f"\n\n{desc}"
    kb = product_keyboard(product, lang, qty)
    if product['photo_id']:
        try:
            await callback.message.delete()
            await callback.message.answer_photo(product['photo_id'], caption=text, parse_mode="HTML", reply_markup=kb)
        except:
            await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
    else:
        try:
            await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb)
        except:
            await callback.message.answer(text, parse_mode="HTML", reply_markup=kb)

@router.callback_query(F.data.startswith("prod_plus_"))
async def add_to_cart(callback: CallbackQuery, state: FSMContext):
    prod_id = int(callback.data.split("_")[-1])
    lang = await db.get_user_language(callback.from_user.id)
    product = await db.get_product(prod_id)
    cart = get_cart(callback.from_user.id)
    key = str(prod_id)
    if key in cart:
        cart[key]['qty'] += 1
    else:
        cart[key] = {
            'id': prod_id,
            'name_uz': product['name_uz'],
            'name_ru': product['name_ru'],
            'price': product['price'],
            'qty': 1
        }
    set_cart(callback.from_user.id, cart)
    qty = cart[key]['qty']
    await callback.answer(f"✅ Savatga qo'shildi! ({qty} ta)")
    await callback.message.edit_reply_markup(reply_markup=product_keyboard(product, lang, qty))

@router.callback_query(F.data.startswith("prod_minus_"))
async def remove_from_cart(callback: CallbackQuery, state: FSMContext):
    prod_id = int(callback.data.split("_")[-1])
    lang = await db.get_user_language(callback.from_user.id)
    product = await db.get_product(prod_id)
    cart = get_cart(callback.from_user.id)
    key = str(prod_id)
    if key in cart:
        cart[key]['qty'] -= 1
        if cart[key]['qty'] <= 0:
            del cart[key]
    set_cart(callback.from_user.id, cart)
    qty = cart.get(key, {}).get('qty', 0)
    await callback.answer("➖ Kamaytrildi")
    await callback.message.edit_reply_markup(reply_markup=product_keyboard(product, lang, qty))

@router.callback_query(F.data == "view_cart")
async def view_cart(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    cart = get_cart(callback.from_user.id)
    if not cart:
        await callback.answer(t(lang, 'cart_empty'))
        return
    items_text, total = format_cart(cart, lang)
    text = t(lang, 'order_summary', items=items_text, total=f"{total:,}")
    try:
        await callback.message.edit_text(text, reply_markup=cart_keyboard(lang))
    except:
        await callback.message.answer(text, reply_markup=cart_keyboard(lang))

@router.callback_query(F.data == "clear_cart")
async def clear_cart_cb(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    set_cart(callback.from_user.id, {})
    categories = await db.get_categories()
    await callback.message.edit_text(t(lang, 'menu'), reply_markup=categories_keyboard(categories, lang))

# ===== BUYURTMA BERISH =====
@router.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery, state: FSMContext):
    lang = await db.get_user_language(callback.from_user.id)
    cart = get_cart(callback.from_user.id)
    if not cart:
        await callback.answer(t(lang, 'cart_empty'))
        return
    data = await state.get_data()
    mode = data.get('mode', 'delivery')
    if mode == 'reservation':
        # Bron uchun savat tasdiqlash
        await state.update_data(food_cart=dict(cart))
        items_text, total = format_cart(cart, lang)
        await state.update_data(food_total=total)
        await callback.message.answer(
            t(lang, 'order_summary', items=items_text, total=f"{total:,}"),
            reply_markup=None
        )
        await show_payment_options(callback.message, state, lang)
        return
    await state.set_state(DeliveryStates.phone)
    await callback.message.answer(t(lang, 'enter_phone'))

@router.message(DeliveryStates.phone)
async def get_phone(message: Message, state: FSMContext):
    lang = await db.get_user_language(message.from_user.id)
    await state.update_data(phone=message.text)
    await state.set_state(DeliveryStates.location)
    await message.answer(t(lang, 'send_location'), reply_markup=location_keyboard(lang))

@router.message(DeliveryStates.location, F.location)
async def get_location(message: Message, state: FSMContext):
    lang = await db.get_user_language(message.from_user.id)
    await state.update_data(lat=message.location.latitude, lon=message.location.longitude)
    cart = get_cart(message.from_user.id)
    items_text, total = format_cart(cart, lang)
    card = await db.get_setting('card_number')
    owner = await db.get_setting('card_owner')
    await message.answer(
        t(lang, 'order_summary', items=items_text, total=f"{total:,}"),
        reply_markup=ReplyKeyboardRemove()
    )
    await message.answer(
        t(lang, 'payment_info', card=card, owner=owner),
        parse_mode="HTML"
    )
    await state.set_state(DeliveryStates.receipt)
    await message.answer(t(lang, 'send_receipt'))

@router.message(DeliveryStates.receipt, F.photo)
async def get_receipt(message: Message, state: FSMContext):
    lang = await db.get_user_language(message.from_user.id)
    data = await state.get_data()
    cart = get_cart(message.from_user.id)
    items_text, total = format_cart(cart, lang)

    # Buyurtma yaratish
    order_id = await db.create_order(
        message.from_user.id, 'delivery',
        data.get('phone'), data.get('lat'), data.get('lon'), total
    )
    items = [{'id': v['id'], 'name': v['name_uz'], 'qty': v['qty'], 'price': v['price']} for v in cart.values()]
    await db.add_order_items(order_id, items)
    photo_id = message.photo[-1].file_id
    await db.update_order_receipt(order_id, photo_id)

    # Adminga xabar
    admin_text = (
        f"🆕 Yangi buyurtma #{order_id}\n"
        f"👤 Mijoz: @{message.from_user.username or 'Noma\'lum'}\n"
        f"📞 Tel: {data.get('phone')}\n"
        f"🛒 Buyurtma:\n{items_text}\n"
        f"💰 Jami: {total:,} so'm"
    )
    await message.bot.send_message(ADMIN_ID, admin_text)
    await message.bot.send_photo(
        ADMIN_ID, photo_id,
        caption=f"🧾 Buyurtma #{order_id} cheki",
        reply_markup=confirm_order_keyboard(lang, order_id, 'order')
    )
    await message.bot.send_location(ADMIN_ID, data.get('lat'), data.get('lon'))

    set_cart(message.from_user.id, {})
    await state.clear()
    await message.answer(
        t(lang, 'order_sent').format(order_id),
        reply_markup=main_menu_keyboard(lang)
    )

# ===== MENING BUYURTMALARIM =====
@router.message(F.text.in_(["📦 Mening buyurtmalarim", "📦 Мои заказы"]))
async def my_orders(message: Message):
    lang = await db.get_user_language(message.from_user.id)
    orders = await db.get_user_orders(message.from_user.id)
    reservations = await db.get_user_reservations(message.from_user.id)

    if not orders and not reservations:
        await message.answer(t(lang, 'no_orders'))
        return

    text = "📦 Buyurtmalar:\n\n" if lang == 'uz' else "📦 Заказы:\n\n"

    for order in orders:
        status_key = f"order_status_{order['status']}"
        status = t(lang, status_key)
        text += f"#{order['id']} — {order['total_price']:,} so'm — {status}\n"

    if reservations:
        text += "\n🪑 Bronlar:\n\n" if lang == 'uz' else "\n🪑 Бронирования:\n\n"
        for res in reservations:
            status_key = f"order_status_{res['status']}"
            status = t(lang, status_key)
            text += f"#{res['id']} — {res['date']} {res['time']} — {status}\n"

    await message.answer(text)


async def show_payment_options(message, state, lang):
    """Bron uchun to'lov variantlarini ko'rsatish"""
    data = await state.get_data()
    total = data.get('food_total', 0)
    from keyboards import payment_keyboard
    await message.answer(t(lang, 'select_payment'), reply_markup=payment_keyboard(lang, total))
