from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

import database as db
from config import ADMIN_ID
from keyboards import *
from states import AdminStates

router = Router()

def is_admin(user_id):
    return user_id == ADMIN_ID

# ===== ADMIN PANEL =====
@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q!")
        return
    await message.answer("👨‍💼 Admin panel:", reply_markup=admin_main_keyboard())

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("👨‍💼 Admin panel:", reply_markup=admin_main_keyboard())

# ===== MENYU BOSHQARUV =====
@router.callback_query(F.data == "admin_menu")
async def admin_menu(callback: CallbackQuery):
    await callback.message.edit_text("🍽️ Menyu boshqaruv:", reply_markup=admin_menu_keyboard())

# Kategoriya qo'shish
@router.callback_query(F.data == "admin_add_category")
async def admin_add_category(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.add_category_uz)
    await callback.message.edit_text("📝 Kategoriya nomini O'ZBEK tilida kiriting:")

@router.message(AdminStates.add_category_uz)
async def admin_cat_uz(message: Message, state: FSMContext):
    await state.update_data(name_uz=message.text)
    await state.set_state(AdminStates.add_category_ru)
    await message.answer("📝 Kategoriya nomini RUS tilida kiriting:")

@router.message(AdminStates.add_category_ru)
async def admin_cat_ru(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.add_category(data['name_uz'], message.text)
    await state.clear()
    await message.answer(f"✅ Kategoriya qo'shildi:\n🇺🇿 {data['name_uz']}\n🇷🇺 {message.text}", reply_markup=admin_menu_keyboard())

# Kategoriya o'chirish
@router.callback_query(F.data == "admin_del_category")
async def admin_del_category(callback: CallbackQuery):
    categories = await db.get_all_categories()
    if not categories:
        await callback.answer("Kategoriyalar yo'q!")
        return
    await callback.message.edit_text("🗑️ O'chirish uchun kategoriyani tanlang:", reply_markup=admin_categories_list_keyboard(categories))

@router.callback_query(F.data.startswith("admin_delcat_"))
async def admin_delcat_confirm(callback: CallbackQuery):
    cat_id = int(callback.data.split("_")[-1])
    await db.delete_category(cat_id)
    await callback.answer("✅ Kategoriya o'chirildi!")
    categories = await db.get_all_categories()
    if categories:
        await callback.message.edit_text("🗑️ O'chirish uchun kategoriyani tanlang:", reply_markup=admin_categories_list_keyboard(categories))
    else:
        await callback.message.edit_text("🍽️ Menyu boshqaruv:", reply_markup=admin_menu_keyboard())

# Taom qo'shish
@router.callback_query(F.data == "admin_add_product")
async def admin_add_product(callback: CallbackQuery, state: FSMContext):
    categories = await db.get_all_categories()
    if not categories:
        await callback.answer("Avval kategoriya qo'shing!")
        return
    await state.set_state(AdminStates.select_category)
    await callback.message.edit_text("📂 Kategoriya tanlang:", reply_markup=admin_select_category_keyboard(categories))

@router.callback_query(F.data.startswith("admin_selcat_"))
async def admin_selcat(callback: CallbackQuery, state: FSMContext):
    cat_id = int(callback.data.split("_")[-1])
    await state.update_data(category_id=cat_id)
    await state.set_state(AdminStates.add_product_name_uz)
    await callback.message.edit_text("📝 Taom nomini O'ZBEK tilida kiriting:")

@router.message(AdminStates.add_product_name_uz)
async def admin_prod_name_uz(message: Message, state: FSMContext):
    await state.update_data(name_uz=message.text)
    await state.set_state(AdminStates.add_product_name_ru)
    await message.answer("📝 Taom nomini RUS tilida kiriting:")

@router.message(AdminStates.add_product_name_ru)
async def admin_prod_name_ru(message: Message, state: FSMContext):
    await state.update_data(name_ru=message.text)
    await state.set_state(AdminStates.add_product_desc_uz)
    await message.answer("📝 Taom tavsifini O'ZBEK tilida kiriting (yoki /skip):")

@router.message(AdminStates.add_product_desc_uz)
async def admin_prod_desc_uz(message: Message, state: FSMContext):
    desc = "" if message.text == "/skip" else message.text
    await state.update_data(desc_uz=desc)
    await state.set_state(AdminStates.add_product_desc_ru)
    await message.answer("📝 Taom tavsifini RUS tilida kiriting (yoki /skip):")

@router.message(AdminStates.add_product_desc_ru)
async def admin_prod_desc_ru(message: Message, state: FSMContext):
    desc = "" if message.text == "/skip" else message.text
    await state.update_data(desc_ru=desc)
    await state.set_state(AdminStates.add_product_price)
    await message.answer("💰 Narxni so'mda kiriting (faqat raqam):")

@router.message(AdminStates.add_product_price)
async def admin_prod_price(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam kiriting!")
        return
    await state.update_data(price=int(message.text))
    await state.set_state(AdminStates.add_product_photo)
    await message.answer("📸 Taom rasmini yuboring (yoki /skip):")

@router.message(AdminStates.add_product_photo)
async def admin_prod_photo(message: Message, state: FSMContext):
    photo_id = None
    if message.photo:
        photo_id = message.photo[-1].file_id
    data = await state.get_data()
    await db.add_product(
        data['category_id'], data['name_uz'], data['name_ru'],
        data['desc_uz'], data['desc_ru'], data['price'], photo_id
    )
    await state.clear()
    await message.answer(f"✅ Taom qo'shildi:\n🇺🇿 {data['name_uz']}\n💰 {data['price']:,} so'm", reply_markup=admin_menu_keyboard())

# Taom o'chirish
@router.callback_query(F.data == "admin_del_product")
async def admin_del_product(callback: CallbackQuery):
    products = await db.get_all_products()
    if not products:
        await callback.answer("Taomlar yo'q!")
        return
    await callback.message.edit_text("🗑️ O'chirish uchun taomni tanlang:", reply_markup=admin_products_list_keyboard(products, "del"))

@router.callback_query(F.data.startswith("admin_delprod_"))
async def admin_delprod(callback: CallbackQuery):
    prod_id = int(callback.data.split("_")[-1])
    await db.delete_product(prod_id)
    await callback.answer("✅ Taom o'chirildi!")
    products = await db.get_all_products()
    if products:
        await callback.message.edit_text("🗑️ O'chirish uchun taomni tanlang:", reply_markup=admin_products_list_keyboard(products, "del"))
    else:
        await callback.message.edit_text("🍽️ Menyu boshqaruv:", reply_markup=admin_menu_keyboard())

# Mavjud/Mavjud emas
@router.callback_query(F.data == "admin_toggle_product")
async def admin_toggle_product(callback: CallbackQuery):
    products = await db.get_all_products()
    if not products:
        await callback.answer("Taomlar yo'q!")
        return
    await callback.message.edit_text("🔄 Holat o'zgartirish:", reply_markup=admin_products_list_keyboard(products, "toggle"))

@router.callback_query(F.data.startswith("admin_toggleprod_"))
async def admin_toggleprod(callback: CallbackQuery):
    prod_id = int(callback.data.split("_")[-1])
    await db.toggle_product(prod_id)
    await callback.answer("✅ Holat o'zgartirildi!")
    products = await db.get_all_products()
    await callback.message.edit_text("🔄 Holat o'zgartirish:", reply_markup=admin_products_list_keyboard(products, "toggle"))

# ===== STOLLAR BOSHQARUV =====
@router.callback_query(F.data == "admin_tables")
async def admin_tables(callback: CallbackQuery):
    await callback.message.edit_text("🪑 Stollar boshqaruv:", reply_markup=admin_tables_keyboard())

@router.callback_query(F.data == "admin_list_tables")
async def admin_list_tables(callback: CallbackQuery):
    tables = await db.get_tables()
    if not tables:
        await callback.answer("Stollar yo'q!")
        return
    text = "📋 Stollar ro'yxati:\n\n"
    for t in tables:
        text += f"🪑 Stol #{t['table_number']} — {t['capacity']} kishilik\n"
    await callback.message.edit_text(text, reply_markup=admin_tables_keyboard())

@router.callback_query(F.data == "admin_add_table")
async def admin_add_table(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.add_table_number)
    await callback.message.edit_text("📝 Stol raqamini kiriting:")

@router.message(AdminStates.add_table_number)
async def admin_table_number(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam kiriting!")
        return
    await state.update_data(table_number=int(message.text))
    await state.set_state(AdminStates.add_table_capacity)
    await message.answer("👥 Necha kishilik ekanini kiriting:")

@router.message(AdminStates.add_table_capacity)
async def admin_table_capacity(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Faqat raqam kiriting!")
        return
    data = await state.get_data()
    await db.add_table(data['table_number'], int(message.text))
    await state.clear()
    await message.answer(f"✅ Stol #{data['table_number']} ({message.text} kishilik) qo'shildi!", reply_markup=admin_tables_keyboard())

@router.callback_query(F.data == "admin_del_table")
async def admin_del_table(callback: CallbackQuery):
    tables = await db.get_tables()
    if not tables:
        await callback.answer("Stollar yo'q!")
        return
    await callback.message.edit_text("🗑️ O'chirish uchun stolni tanlang:", reply_markup=admin_tables_list_keyboard(tables))

@router.callback_query(F.data.startswith("admin_deltable_"))
async def admin_deltable(callback: CallbackQuery):
    table_id = int(callback.data.split("_")[-1])
    await db.delete_table(table_id)
    await callback.answer("✅ Stol o'chirildi!")
    tables = await db.get_tables()
    if tables:
        await callback.message.edit_text("🗑️ O'chirish uchun stolni tanlang:", reply_markup=admin_tables_list_keyboard(tables))
    else:
        await callback.message.edit_text("🪑 Stollar boshqaruv:", reply_markup=admin_tables_keyboard())

# ===== BUYURTMALAR =====
@router.callback_query(F.data == "admin_orders")
async def admin_orders(callback: CallbackQuery):
    await callback.answer("📦 Yangi buyurtmalar yuqorida ko'rinadi!")

@router.callback_query(F.data == "admin_reservations")
async def admin_reservations(callback: CallbackQuery):
    await callback.answer("🪑 Yangi bronlar yuqorida ko'rinadi!")

# Buyurtma tasdiqlash/bekor qilish
@router.callback_query(F.data.startswith("confirm_ord_"))
async def confirm_order(callback: CallbackQuery):
    from aiogram import Bot
    order_id = int(callback.data.split("_")[-1])
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi!")
        return
    await db.update_order_status(order_id, 'confirmed')
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"✅ Buyurtma #{order_id} tasdiqlandi!")
    try:
        bot = callback.bot
        lang = await db.get_user_language(order['user_id'])
        from texts import t
        await bot.send_message(order['user_id'], t(lang, 'order_confirmed').format(order_id))
    except:
        pass

@router.callback_query(F.data.startswith("cancel_ord_"))
async def cancel_order(callback: CallbackQuery):
    order_id = int(callback.data.split("_")[-1])
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Buyurtma topilmadi!")
        return
    await db.update_order_status(order_id, 'cancelled')
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"❌ Buyurtma #{order_id} bekor qilindi!")
    try:
        bot = callback.bot
        lang = await db.get_user_language(order['user_id'])
        from texts import t
        await bot.send_message(order['user_id'], t(lang, 'order_cancelled').format(order_id))
    except:
        pass

# Bron tasdiqlash/bekor qilish
@router.callback_query(F.data.startswith("confirm_res_"))
async def confirm_reservation(callback: CallbackQuery):
    res_id = int(callback.data.split("_")[-1])
    res = await db.get_reservation(res_id)
    if not res:
        await callback.answer("Bron topilmadi!")
        return
    await db.update_reservation_status(res_id, 'confirmed')
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"✅ Bron #{res_id} tasdiqlandi!")
    try:
        bot = callback.bot
        lang = await db.get_user_language(res['user_id'])
        from texts import t
        await bot.send_message(res['user_id'], t(lang, 'reservation_confirmed').format(res_id))
    except:
        pass

@router.callback_query(F.data.startswith("cancel_res_"))
async def cancel_reservation(callback: CallbackQuery):
    res_id = int(callback.data.split("_")[-1])
    res = await db.get_reservation(res_id)
    if not res:
        await callback.answer("Bron topilmadi!")
        return
    await db.update_reservation_status(res_id, 'cancelled')
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"❌ Bron #{res_id} bekor qilindi!")
    try:
        bot = callback.bot
        lang = await db.get_user_language(res['user_id'])
        from texts import t
        await bot.send_message(res['user_id'], t(lang, 'reservation_cancelled').format(res_id))
    except:
        pass

# ===== SOZLAMALAR =====
@router.callback_query(F.data == "admin_settings")
async def admin_settings(callback: CallbackQuery):
    card = await db.get_setting('card_number')
    owner = await db.get_setting('card_owner')
    await callback.message.edit_text(
        f"⚙️ Sozlamalar:\n\n💳 Karta: {card}\n👤 Egasi: {owner}",
        reply_markup=admin_settings_keyboard()
    )

@router.callback_query(F.data == "admin_set_card")
async def admin_set_card(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.set_card)
    await callback.message.edit_text("💳 Yangi karta raqamini kiriting:")

@router.message(AdminStates.set_card)
async def admin_save_card(message: Message, state: FSMContext):
    await db.set_setting('card_number', message.text)
    await state.clear()
    await message.answer(f"✅ Karta raqami yangilandi: {message.text}", reply_markup=admin_settings_keyboard())

@router.callback_query(F.data == "admin_set_owner")
async def admin_set_owner(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.set_owner)
    await callback.message.edit_text("👤 Karta egasining ismini kiriting:")

@router.message(AdminStates.set_owner)
async def admin_save_owner(message: Message, state: FSMContext):
    await db.set_setting('card_owner', message.text)
    await state.clear()
    await message.answer(f"✅ Karta egasi yangilandi: {message.text}", reply_markup=admin_settings_keyboard())
