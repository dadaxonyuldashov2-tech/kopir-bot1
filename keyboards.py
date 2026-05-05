from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from texts import t

def lang_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
        ]
    ])

def main_menu_keyboard(lang):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, 'menu')), KeyboardButton(text=t(lang, 'delivery'))],
            [KeyboardButton(text=t(lang, 'reservation')), KeyboardButton(text=t(lang, 'my_orders'))],
        ],
        resize_keyboard=True
    )

def back_keyboard(lang):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, 'back'))]],
        resize_keyboard=True
    )

def categories_keyboard(categories, lang):
    buttons = []
    for cat in categories:
        name = cat['name_uz'] if lang == 'uz' else cat['name_ru']
        buttons.append([InlineKeyboardButton(text=name, callback_data=f"cat_{cat['id']}")])
    buttons.append([InlineKeyboardButton(text=t(lang, 'back'), callback_data="back_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def product_keyboard(product, lang, qty=0):
    name = product['name_uz'] if lang == 'uz' else product['name_ru']
    buttons = []
    if qty > 0:
        buttons.append([
            InlineKeyboardButton(text="➖", callback_data=f"prod_minus_{product['id']}"),
            InlineKeyboardButton(text=f"{qty} ta", callback_data="noop"),
            InlineKeyboardButton(text="➕", callback_data=f"prod_plus_{product['id']}"),
        ])
    else:
        buttons.append([InlineKeyboardButton(text=t(lang, 'add_to_cart'), callback_data=f"prod_plus_{product['id']}")])
    buttons.append([InlineKeyboardButton(text=t(lang, 'cart'), callback_data="view_cart")])
    buttons.append([InlineKeyboardButton(text=t(lang, 'back'), callback_data="back_categories")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def cart_keyboard(lang):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, 'order_now'), callback_data="checkout")],
        [InlineKeyboardButton(text=t(lang, 'clear_cart'), callback_data="clear_cart")],
        [InlineKeyboardButton(text=t(lang, 'back'), callback_data="back_categories")],
    ])

def location_keyboard(lang):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, 'send_location_btn'), request_location=True)],
            [KeyboardButton(text=t(lang, 'cancel'))],
        ],
        resize_keyboard=True
    )

def confirm_order_keyboard(lang, order_id, order_type='order'):
    prefix = 'res' if order_type == 'reservation' else 'ord'
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"confirm_{prefix}_{order_id}"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_{prefix}_{order_id}"),
        ]
    ])

def tables_keyboard(tables, lang):
    buttons = []
    for table in tables:
        buttons.append([InlineKeyboardButton(
            text=t(lang, 'table_info', num=table['table_number'], cap=table['capacity']),
            callback_data=f"table_{table['id']}"
        )])
    buttons.append([InlineKeyboardButton(text=t(lang, 'back'), callback_data="back_main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def yes_no_keyboard(lang):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=t(lang, 'yes'), callback_data="res_food_yes"),
            InlineKeyboardButton(text=t(lang, 'no'), callback_data="res_food_no"),
        ]
    ])

def payment_keyboard(lang, total):
    half = total // 2
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, 'pay_50', amount=f"{half:,}"), callback_data="pay_50")],
        [InlineKeyboardButton(text=t(lang, 'pay_100', amount=f"{total:,}"), callback_data="pay_100")],
    ])

def dates_keyboard(lang):
    from datetime import datetime, timedelta
    buttons = []
    today = datetime.now()
    row = []
    for i in range(14):
        date = today + timedelta(days=i)
        label = date.strftime("%d.%m")
        if i == 0:
            label = "Bugun " + label if lang == 'uz' else "Сегодня " + label
        row.append(InlineKeyboardButton(text=label, callback_data=f"date_{date.strftime('%Y-%m-%d')}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text=t(lang, 'back'), callback_data="back_res_table")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def times_keyboard(lang):
    buttons = []
    row = []
    times = ["10:00","10:30","11:00","11:30","12:00","12:30","13:00","13:30",
             "14:00","14:30","15:00","15:30","16:00","16:30","17:00","17:30",
             "18:00","18:30","19:00","19:30","20:00","20:30","21:00","21:30","22:00"]
    for time in times:
        row.append(InlineKeyboardButton(text=time, callback_data=f"time_{time}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text=t(lang, 'back'), callback_data="back_res_date")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ===== ADMIN KLAVIATURALARI =====
def admin_main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🍽️ Menyu boshqaruv", callback_data="admin_menu")],
        [InlineKeyboardButton(text="🪑 Stollar boshqaruv", callback_data="admin_tables")],
        [InlineKeyboardButton(text="📦 Buyurtmalar", callback_data="admin_orders")],
        [InlineKeyboardButton(text="🪑 Bronlar", callback_data="admin_reservations")],
        [InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="admin_settings")],
    ])

def admin_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Kategoriya qo'shish", callback_data="admin_add_category")],
        [InlineKeyboardButton(text="🗑️ Kategoriya o'chirish", callback_data="admin_del_category")],
        [InlineKeyboardButton(text="➕ Taom qo'shish", callback_data="admin_add_product")],
        [InlineKeyboardButton(text="🗑️ Taom o'chirish", callback_data="admin_del_product")],
        [InlineKeyboardButton(text="🔄 Mavjud/Mavjud emas", callback_data="admin_toggle_product")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_back")],
    ])

def admin_tables_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Stol qo'shish", callback_data="admin_add_table")],
        [InlineKeyboardButton(text="🗑️ Stol o'chirish", callback_data="admin_del_table")],
        [InlineKeyboardButton(text="📋 Stollar ro'yxati", callback_data="admin_list_tables")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_back")],
    ])

def admin_settings_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Karta raqamini o'zgartirish", callback_data="admin_set_card")],
        [InlineKeyboardButton(text="👤 Karta egasini o'zgartirish", callback_data="admin_set_owner")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_back")],
    ])

def admin_categories_list_keyboard(categories):
    buttons = []
    for cat in categories:
        buttons.append([InlineKeyboardButton(
            text=f"🗑️ {cat['name_uz']} / {cat['name_ru']}",
            callback_data=f"admin_delcat_{cat['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_products_list_keyboard(products, action="del"):
    buttons = []
    for p in products:
        status = "✅" if p['is_available'] else "❌"
        buttons.append([InlineKeyboardButton(
            text=f"{status} {p['name_uz']} - {p['price']:,} so'm",
            callback_data=f"admin_{action}prod_{p['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_tables_list_keyboard(tables):
    buttons = []
    for table in tables:
        buttons.append([InlineKeyboardButton(
            text=f"🗑️ Stol #{table['table_number']} ({table['capacity']} kishi)",
            callback_data=f"admin_deltable_{table['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_tables")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_select_category_keyboard(categories):
    buttons = []
    for cat in categories:
        buttons.append([InlineKeyboardButton(
            text=f"{cat['name_uz']} / {cat['name_ru']}",
            callback_data=f"admin_selcat_{cat['id']}"
        )])
    buttons.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="admin_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
