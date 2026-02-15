import logging
from aiogram import Bot, Dispatcher, executor, types

API_TOKEN = "8557169063:AAEHQn78CkDiJ1t72pPntUTZcfhG_gdfLwA"
ADMIN_CHAT_ID = -1003402073112

PHONE = "+998 88 303 11 00"
DOCTOR_USERNAME = "verdental"

LAT = 40.374495
LON = 71.784739
YANDEX_LINK = f"https://3.redirect.appmetrica.yandex.com/route?end-lat={LAT}&end-lon={LON}"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

user_data = {}
user_lang = {}

# ---------- START ----------

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("🇷🇺 Русский", "🇺🇿 O'zbekcha")
    await message.answer("Выберите язык / Tilni tanlang", reply_markup=kb)

# ---------- МЕНЮ ----------

def main_menu_ru():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📍 Адрес")
    kb.add("📞 Позвонить", "💬 Написать врачу")
    kb.add("🏆 Наши преимущества")
    kb.add("💰 Рассчитать")
    return kb

def main_menu_uz():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📍 Manzil")
    kb.add("📞 Qo'ng'iroq qilish", "💬 Shifokorga yozish")
    kb.add("🏆 Afzalliklarimiz")
    kb.add("💰 Narxni hisoblash")
    return kb

# ---------- ВЫБОР ЯЗЫКА ----------

@dp.message_handler(lambda m: m.text == "🇷🇺 Русский")
async def set_ru(message: types.Message):
    user_lang[message.from_user.id] = "ru"
    await message.answer("Добро пожаловать 🦷", reply_markup=main_menu_ru())

@dp.message_handler(lambda m: m.text == "🇺🇿 O'zbekcha")
async def set_uz(message: types.Message):
    user_lang[message.from_user.id] = "uz"
    await message.answer("Xush kelibsiz 🦷", reply_markup=main_menu_uz())

# ---------- АДРЕС ----------

@dp.message_handler(lambda m: m.text in ["📍 Адрес", "📍 Manzil"])
async def address(message: types.Message):
    await bot.send_location(message.chat.id, LAT, LON)
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🚕 Yandex Taxi", url=YANDEX_LINK))
    await message.answer("Маршрут:", reply_markup=kb)

# ---------- ПОЗВОНИТЬ ----------

@dp.message_handler(lambda m: m.text in ["📞 Позвонить", "📞 Qo'ng'iroq qilish"])
async def call(message: types.Message):
    await message.answer(f"{PHONE}")

# ---------- НАПИСАТЬ ----------

@dp.message_handler(lambda m: m.text in ["💬 Написать врачу", "💬 Shifokorga yozish"])
async def write(message: types.Message):
    await message.answer(f"https://t.me/{DOCTOR_USERNAME}")

# ---------- ПРЕИМУЩЕСТВА ----------

@dp.message_handler(lambda m: m.text in ["🏆 Наши преимущества", "🏆 Afzalliklarimiz"])
async def advantages(message: types.Message):
    if user_lang.get(message.from_user.id) == "uz":
        text = """
🏆 Afzalliklarimiz:

✔ Zamonaviy uskunalar  
✔ Raqamli rejalashtirish  
✔ 100% steril sharoit  
✔ Implant kafolati  
✔ Tajribali shifokor
"""
    else:
        text = """
🏆 Наши преимущества:

✔ Современное оборудование  
✔ Цифровое планирование  
✔ 100% стерильность  
✔ Гарантия на имплантацию  
✔ Опыт в имплантологии
"""
    await message.answer(text)

# ---------- РАСЧЕТ ----------

@dp.message_handler(lambda m: m.text in ["💰 Рассчитать", "💰 Narxni hisoblash"])
async def calculate(message: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("1-2", "3-5", "6+")
    if user_lang.get(message.from_user.id) == "uz":
        await message.answer("Nechta tish yo‘q?", reply_markup=kb)
    else:
        await message.answer("Сколько зубов отсутствует?", reply_markup=kb)

@dp.message_handler(lambda m: m.text in ["1-2", "3-5", "6+"])
async def ask_ct(message: types.Message):
    user_data[message.from_user.id] = {"teeth": message.text}
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("Да", "Нет")
    await message.answer("Есть ли у вас КТ?", reply_markup=kb)

@dp.message_handler(lambda m: m.text in ["Да", "Нет"])
async def after_ct(message: types.Message):
    user_data[message.from_user.id]["kt"] = message.text

    await bot.send_message(
        ADMIN_CHAT_ID,
        f"🦷 Новый расчет\nЗубы: {user_data[message.from_user.id]['teeth']}\nКТ: {message.text}"
    )

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(types.KeyboardButton("📱 Оставить номер", request_contact=True))
    kb.add("📞 Позвонить")

    await message.answer("Оставьте номер или позвоните:", reply_markup=kb)

# ---------- НОМЕР ----------

@dp.message_handler(content_types=types.ContentType.CONTACT)
async def get_contact(message: types.Message):
    await bot.send_message(
        ADMIN_CHAT_ID,
        f"📞 Новый номер:\n{message.contact.phone_number}"
    )
    await message.answer("Спасибо! Мы свяжемся с вами.")

# ---------- RUN ----------

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
