from aiogram.fsm.state import State, StatesGroup

class DeliveryStates(StatesGroup):
    phone = State()
    location = State()
    receipt = State()

class ReservationStates(StatesGroup):
    select_table = State()
    guests = State()
    date = State()
    time = State()
    food = State()
    phone = State()
    payment = State()
    receipt = State()

class AdminStates(StatesGroup):
    # Kategoriya
    add_category_uz = State()
    add_category_ru = State()
    # Taom
    select_category = State()
    add_product_name_uz = State()
    add_product_name_ru = State()
    add_product_desc_uz = State()
    add_product_desc_ru = State()
    add_product_price = State()
    add_product_photo = State()
    # Stol
    add_table_number = State()
    add_table_capacity = State()
    # Sozlamalar
    set_card = State()
    set_owner = State()
