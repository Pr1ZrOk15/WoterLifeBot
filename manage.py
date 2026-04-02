import telebot
from telebot import types
import sqlite3
from datetime import datetime

TOKEN = "8729367954:AAFq1Q-kzH0lC6rs61DcTp9hsk4qWlvi7fE"
ADMIN_ID = 8337576092

bot = telebot.TeleBot(TOKEN)

# ================= DATABASE =================
def init_db():
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS survey (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        region TEXT,
        district TEXT,
        address TEXT,
        phone TEXT,
        water TEXT,
        pressure TEXT,
        quality TEXT,
        comment TEXT,
        created TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ================= STATE =================
user_state = {}
user_data = {}

class Step:
    REGION="region"
    DISTRICT="district"
    ADDRESS="address"
    CONTACT="contact"
    WATER="water"
    PRESSURE="pressure"
    QUALITY="quality"
    COMMENT="comment"

    # COMPLAINT
    C_REGION="c_region"
    C_DISTRICT="c_district"
    C_ADDRESS="c_address"
    C_CONTACT="c_contact"
    C_TEXT="c_text"

# ================= DATA =================
regions = {

"Samarqand": [
"Samarqand sh.", "Kattaqo‘rg‘on sh.", "Urgut", "Toyloq", "Pastdarg‘om",
"Jomboy", "Ishtixon", "Narpay", "Payariq", "Oqdaryo",
"Qo‘shrabot", "Bulung‘ur", "Kattaqo‘rg‘on tum.", "Nurabod"
],

"Toshkent shahri": [
"Yunusobod", "Chilonzor", "Olmazor", "Mirzo Ulug‘bek",
"Yakkasaroy", "Shayxontohur", "Uchtepa", "Sergeli",
"Bektemir", "Yashnobod", "Mirobod", "Yangihayot"
],

"Toshkent viloyati": [
"Nurafshon sh.", "Chirchiq sh.", "Angren sh.", "Olmaliq sh.",
"Bekobod sh.", "Yangiyo‘l sh.", "Ohangaron sh.",
"Bekobod", "Bo‘ka", "Bo‘stonliq", "Zangiota", "Qibray",
"Quyichirchiq", "Parkent", "Piskent", "O‘rtachirchiq",
"Chinoz", "Yuqorichirchiq", "Yangiyo‘l", "Toshkent tum."
],

"Farg‘ona": [
"Farg‘ona sh.", "Qo‘qon sh.", "Marg‘ilon sh.", "Quvasoy sh.",
"Oltiariq", "Bog‘dod", "Beshariq", "Buvayda", "Dang‘ara",
"Yozyovon", "Quva", "Qo‘shtepa", "Rishton", "Toshloq",
"O‘zbekiston", "Furqat", "So‘x"
],

"Andijon": [
"Andijon sh.", "Xonobod sh.", "Asaka", "Baliqchi",
"Bo‘ston", "Buloqboshi", "Izboskan", "Jalaquduq",
"Marhamat", "Oltinko‘l", "Paxtaobod", "Ulug‘nor",
"Xo‘jaobod", "Shahrixon", "Qo‘rg‘ontepa"
],

"Namangan": [
"Namangan sh.", "Kosonsoy", "Mingbuloq", "Namangan tum.",
"Norin", "Pop", "To‘raqo‘rg‘on", "Uychi",
"Uchqo‘rg‘on", "Chortoq", "Chust", "Yangiqo‘rg‘on",
"Davlatobod"
],

"Buxoro": [
"Buxoro sh.", "Kogon sh.", "Olot", "Buxoro tum.",
"Vobkent", "G‘ijduvon", "Jondor", "Kogon tum.",
"Qorako‘l", "Qorovulbozor", "Peshku", "Romitan",
"Shofirkon"
],

"Qashqadaryo": [
"Qarshi sh.", "Shahrisabz sh.", "G‘uzor", "Dehqonobod",
"Qamashi", "Qarshi tum.", "Koson", "Kasbi",
"Kitob", "Muborak", "Nishon", "Mirishkor",
"Chiroqchi", "Yakkabog‘"
],

"Surxondaryo": [
"Termiz sh.", "Angor", "Boysun", "Denov",
"Jarqo‘rg‘on", "Qiziriq", "Qumqo‘rg‘on", "Muzrabot",
"Oltinsoy", "Sariosiyo", "Sherobod", "Sho‘rchi",
"Termiz tum.", "Uzun", "Bandixon"
],

"Navoiy": [
"Navoiy sh.", "Zarafshon sh.", "Konimex",
"Karmana", "Qiziltepa", "Navbahor",
"Nurota", "Tomdi", "Uchquduq", "Xatirchi"
],

"Jizzax": [
"Jizzax sh.", "Arnasoy", "Baxmal", "Do‘stlik",
"G‘allaorol", "Sharof Rashidov", "Zomin",
"Zarbdor", "Zafarobod", "Mirzacho‘l",
"Paxtakor", "Forish", "Yangiobod"
],

"Sirdaryo": [
"Guliston sh.", "Shirin sh.", "Yangiyer sh.",
"Oqoltin", "Boyovut", "Guliston tum.",
"Mirzaobod", "Sirdaryo tum.", "Sayxunobod",
"Sardoba", "Xovos"
],

"Xorazm": [
"Urganch sh.", "Xiva sh.", "Bog‘ot",
"Gurlan", "Qo‘shko‘pir", "Shovot",
"Urganch tum.", "Xonqa", "Hazorasp",
"Yangiariq", "Yangibozor", "Tuproqqal‘a"
],

"Qoraqalpog‘iston": [
"Nukus sh.", "Amudaryo", "Beruniy", "Bo‘zatov",
"Qanliko‘l", "Qorao‘zak", "Kegeyli",
"Qo‘ng‘irot", "Mo‘ynoq", "Nukus tum.",
"Taxiatosh", "Taxtako‘pir", "To‘rtko‘l",
"Xo‘jayli", "Chimboy", "Shumanay", "Ellikqal‘a"
]

}

# ================= START =================
@bot.message_handler(commands=['start'])
def start(msg):
    text = """
💧 *Suv Monitoring Botiga xush kelibsiz!*

📊 Suv holatini baholaysiz  
🚱 Muammo yuborasiz  
📩 Shikoyat qilasiz  

👇 Davom etish uchun:
"""

    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("📄 So`rovnoma", callback_data="start_survey"),
        types.InlineKeyboardButton("📩 Shikoyat", callback_data="complaint_menu")
    )

    bot.send_message(msg.chat.id, text, parse_mode="Markdown", reply_markup=kb)

# ================= START SURVEY =================
@bot.callback_query_handler(func=lambda call: call.data == "start_survey")
def start_survey(call):
    uid = call.from_user.id
    user_data[uid] = {"user_id": uid}
    user_state[uid] = Step.REGION

    kb = types.InlineKeyboardMarkup()
    for r in regions:
        kb.add(types.InlineKeyboardButton(r, callback_data=f"region_{r}"))

    bot.edit_message_text("📍 Viloyatni tanlang:", call.message.chat.id, call.message.message_id, reply_markup=kb)

# ================= CALLBACK =================
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    uid = call.from_user.id

    if uid not in user_data:
        user_data[uid] = {"user_id": uid}

    # ===== REGION =====
    if call.data.startswith("region_"):
        region = call.data.split("_")[1]
        user_data[uid]["region"] = region
        user_state[uid] = Step.DISTRICT

        kb = types.InlineKeyboardMarkup()
        for d in regions[region]:
            kb.add(types.InlineKeyboardButton(d, callback_data=f"district_{d}"))

        bot.edit_message_text("🏙 Tumanni tanlang:", call.message.chat.id, call.message.message_id, reply_markup=kb)

    # ===== DISTRICT =====
    elif call.data.startswith("district_"):
        user_data[uid]["district"] = call.data.split("_")[1]
        user_state[uid] = Step.ADDRESS
        bot.send_message(call.message.chat.id, "🏠 Manzil kiriting:")

    # ===== WATER =====
    elif call.data.startswith("water_"):
        user_data[uid]["water"] = call.data.split("_")[1]
        user_state[uid] = Step.PRESSURE

        kb = types.InlineKeyboardMarkup()
        kb.add(
            types.InlineKeyboardButton("Kuchli", callback_data="pressure_good"),
            types.InlineKeyboardButton("Past", callback_data="pressure_low")
        )

        bot.send_message(call.message.chat.id, "🚿 Suvning bosim qanday?", reply_markup=kb)

    # ===== PRESSURE =====
    elif call.data.startswith("pressure_"):
        user_data[uid]["pressure"] = call.data.split("_")[1]
        user_state[uid] = Step.QUALITY

        kb = types.InlineKeyboardMarkup()
        kb.add(
            types.InlineKeyboardButton("Toza", callback_data="quality_good"),
            types.InlineKeyboardButton("Loyqa", callback_data="quality_bad")
        )

        bot.send_message(call.message.chat.id, "🧪 Suv sifati qanday?", reply_markup=kb)

    # ===== QUALITY =====
    elif call.data.startswith("quality_"):
        user_data[uid]["quality"] = call.data.split("_")[1]
        user_state[uid] = Step.COMMENT
        bot.send_message(call.message.chat.id, "💬 Izoh yozing:")

    # ===== COMPLAINT START =====
    elif call.data == "complaint_menu":
        user_data[uid] = {}
        user_state[uid] = Step.C_REGION

        kb = types.InlineKeyboardMarkup()
        for r in regions:
            kb.add(types.InlineKeyboardButton(r, callback_data=f"c_region_{r}"))

        bot.send_message(call.message.chat.id, "📍 Viloyatni tanlang:", reply_markup=kb)

    # ===== C_REGION =====
    elif call.data.startswith("c_region_"):
        region = call.data.split("_")[2]
        user_data[uid]["region"] = region
        user_state[uid] = Step.C_DISTRICT

        kb = types.InlineKeyboardMarkup()
        for d in regions[region]:
            kb.add(types.InlineKeyboardButton(d, callback_data=f"c_district_{d}"))

        bot.send_message(call.message.chat.id, "🏙 Tumanni tanlang:", reply_markup=kb)

    # ===== C_DISTRICT =====
    elif call.data.startswith("c_district_"):
        district = call.data.split("_")[2]
        user_data[uid]["district"] = district
        user_state[uid] = Step.C_ADDRESS

        bot.send_message(call.message.chat.id, "🏠 To‘liq manzil kiriting:")

# ================= MESSAGE =================
@bot.message_handler(content_types=['text','contact'])
def handler(msg):
    uid = msg.from_user.id
    if uid not in user_state:
        return

    step = user_state[uid]

    if step == Step.ADDRESS:
        user_data[uid]["address"] = msg.text
        user_state[uid] = Step.CONTACT

        kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        kb.add(types.KeyboardButton("📞 Raqam yuborish", request_contact=True))

        bot.send_message(msg.chat.id, "📞 Raqam yuboring:", reply_markup=kb)

    elif step == Step.CONTACT:
        if msg.contact:
            user_data[uid]["phone"] = msg.contact.phone_number
            user_state[uid] = Step.WATER

            kb = types.InlineKeyboardMarkup()
            kb.add(
                types.InlineKeyboardButton("✅ HA mavjud", callback_data="water_yes"),
                types.InlineKeyboardButton("⚠️ Ba’zida keladi", callback_data="water_sometimes"),
                types.InlineKeyboardButton("❌ Yo‘q", callback_data="water_no")
            )

            bot.send_message(msg.chat.id, "💧 Suv bormi?", reply_markup=kb)

    elif step == Step.COMMENT:
        user_data[uid]["comment"] = msg.text

        save(user_data[uid])
        notify(user_data[uid])

        bot.send_message(msg.chat.id, "✅ Saqlandi! Ba`tafsil ma`lumot uchun ⬇️")

        user_state.pop(uid)
        user_data.pop(uid)

    # ===== COMPLAINT ADDRESS =====
    elif step == Step.C_ADDRESS:
        user_data[uid]["address"] = msg.text
        user_state[uid] = Step.C_CONTACT

        kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        kb.add(types.KeyboardButton("📞 Raqam yuborish", request_contact=True))

        bot.send_message(msg.chat.id, "📞 Telefon yuboring:", reply_markup=kb)

    # ===== COMPLAINT CONTACT =====
    elif step == Step.C_CONTACT:
        if msg.contact:
            user_data[uid]["phone"] = msg.contact.phone_number
            user_state[uid] = Step.C_TEXT

            bot.send_message(msg.chat.id, "💬 Shikoyatingizni yozing:")

    # ===== COMPLAINT TEXT =====
    elif step == Step.C_TEXT:
        user_data[uid]["text"] = msg.text

        text = f"""
📩 YANGI SHIKOYAT

📍 {user_data[uid]['region']} / {user_data[uid]['district']}
🏠 {user_data[uid]['address']}
📞 {user_data[uid]['phone']}

💬 {user_data[uid]['text']}
"""

        bot.send_message(ADMIN_ID, text)
        bot.send_message(msg.chat.id, "✅ Yuborildi! batafsil ma`lumot uchun ⬇️  ")

        user_state.pop(uid)
        user_data.pop(uid)

# ================= SAVE =================
def save(d):
    conn = sqlite3.connect("bot.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO survey VALUES(NULL,?,?,?,?,?,?,?,?,?,?)
    """, (
        d["user_id"], d["region"], d["district"],
        d["address"], d["phone"], d["water"],
        d["pressure"], d["quality"], d["comment"],
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))

    conn.commit()
    conn.close()

# ================= ADMIN =================
def notify(d):
    text = f"""
📥 Yangi ma'lumot

📍 {d['region']} / {d['district']}
🏠 {d['address']}
📞 {d['phone']}

💧 {d['water']}
🚿 {d['pressure']}
🧪 {d['quality']}

💬 {d['comment']}
"""
    bot.send_message(ADMIN_ID, text)

# ================= RUN =================
print("BOT ISHLADI 🚀")
bot.polling(none_stop=True)