# 🍽️ Ko'pir Restoran Bot

Telegram bot for Ko'pir Restaurant with delivery and table reservation.

## O'rnatish (Installation)

### 1. Talablarni o'rnatish
```bash
pip install -r requirements.txt
```

### 2. .env faylini sozlash
`.env` faylida token va admin ID allaqachon sozlangan.

### 3. Botni ishga tushirish
```bash
python bot.py
```

## Railway ga deploy qilish

1. GitHub ga yuklang
2. Railway.app ga kiring
3. "New Project" → "Deploy from GitHub"
4. Repository tanlang
5. Environment Variables qo'shing:
   - `BOT_TOKEN` = sizning token
   - `ADMIN_ID` = sizning ID

## Bot imkoniyatlari

### Foydalanuvchi uchun:
- 🌐 O'zbek / Rus tili
- 🍽️ Menyu ko'rish
- 🛵 Yetkazib berish buyurtmasi
- 🪑 Stol bron qilish
- 💳 Karta orqali to'lov

### Admin uchun (/admin):
- 📂 Kategoriya qo'shish/o'chirish
- 🍽️ Taom qo'shish/o'chirish/holat
- 🪑 Stol qo'shish/o'chirish
- ✅ Buyurtma tasdiqlash/bekor qilish
- 💳 Karta raqam va egasini o'zgartirish
