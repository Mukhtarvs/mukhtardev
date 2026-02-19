"""
MukhtarDev — Professional Savol-Javob Telegram Bot
====================================================
Bu bot portfolio saytga ulangan:
- Savolarga avtomatik javob beradi
- Buyurtmalar haqida xabar beradi
- Admin paneli bor
- Professional interfeysga ega
"""

import logging
import json
import os
import sqlite3
from datetime import datetime
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)

# === KONFIGURATSIYA ===
BOT_TOKEN = os.getenv("BOT_TOKEN", "7304973961:AAFloJ89O91fzSbkSvLLtNDQhuzir2FBhtY")
ADMIN_ID = int(os.getenv("ADMIN_ID", "5779878238"))

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# === DATABASE ===
DB_PATH = "faq_bot.db"

def init_db():
    """Ma'lumotlar bazasini yaratish"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS faq (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        category TEXT DEFAULT 'Umumiy',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        full_name TEXT,
        first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        messages_count INTEGER DEFAULT 0
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS messages_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        message_text TEXT,
        bot_response TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    # Default FAQ savollar qo'shish
    c.execute("SELECT COUNT(*) FROM faq")
    if c.fetchone()[0] == 0:
        default_faqs = [
            ("Narxlar qanday?", "💰 *Narxlarimiz:*\n\n🌱 *Starter* — 300 ming so'mdan\n• Oddiy bot yoki landing page\n• 3-5 kun muddat\n\n🚀 *Professional* — 700 ming so'mdan\n• Murakkab bot/sayt + admin panel\n• 5-10 kun muddat\n\n💎 *Enterprise* — 1.5 mln+ so'mdan\n• CRM, SaaS, katta loyihalar\n\n📞 Aniq narx uchun: +998 94 330 00 41", "Narxlar"),
            ("Qancha vaqtda tayyor bo'ladi?", "⏱️ *Muddatlar:*\n\n• Oddiy loyiha: *3-5 kun*\n• O'rta daraja: *5-10 kun*\n• Murakkab loyiha: *2-4 hafta*\n\nAniq muddatni suhbatda kelishamiz!", "Muddatlar"),
            ("Qaysi texnologiyalar bilan ishlaysiz?", "🛠️ *Texnologiyalar:*\n\n💻 *Frontend:* HTML, CSS, JavaScript, React\n⚙️ *Backend:* Python, Node.js\n🤖 *Bot:* Telegram API, python-telegram-bot\n🗄️ *Database:* PostgreSQL, MongoDB, SQLite\n🐳 *DevOps:* Docker, Git, Linux", "Texnologiyalar"),
            ("To'lov qanday?", "💳 *To'lov usullari:*\n\n💳 *Karta orqali:*\n`9860 0101 0716 7800`\n👤 Asadbek Mukhtorov\n\n• 50% oldindan, 50% tayyor bo'lganda\n• Uzcard, Humo, Click, Payme\n• Katta loyihalarda bosqichma-bosqich to'lov\n\n💡 Yashirin to'lovlar yo'q!", "To'lov"),
            ("Bot nima qila oladi?", "🤖 *Telegram bot imkoniyatlari:*\n\n✅ Avtomatik sotuvchi bot\n✅ CRM va mijozlar bazasi\n✅ To'lov qabul qilish (Click, Payme)\n✅ Admin panel\n✅ O'yin botlar\n✅ Ta'lim platformasi\n✅ Bildirishnomalar tizimi\n✅ Inline botlar\n\nDeyarli hamma narsa mumkin! 🚀", "Xizmatlar"),
            ("Sayt yaratish xizmatingiz bormi?", "🌐 *Web sayt turlari:*\n\n✅ Landing page\n✅ Internet do'kon\n✅ Portfolio sayt\n✅ Korporativ sayt\n✅ CRM / Dashboard\n✅ Blog platformasi\n\nBarcha saytlar mobil moslashgan va SEO optimizatsiya qilingan! 📱", "Xizmatlar"),
            ("Bepul hosting berasizmi?", "🖥️ *Hosting haqida:*\n\n🤖 Telegram botlar uchun — *Bepul hosting* beriladi!\n🌐 Web saytlar uchun — Hosting va domen kerak (tanlashda yordam beraman)\n\n💡 Hosting va domen sozlash ham xizmatimizga kiradi!", "Hosting"),
            ("Qo'llab quvvatlash bormi?", "🔧 *Texnik yordam:*\n\n🌱 Starter — 1 oy bepul\n🚀 Professional — 3 oy bepul\n💎 Enterprise — 6 oy bepul\n\nMuddatdan keyin ham arzon narxda xizmat davom etadi! ✨", "Qo'llab-quvvatlash"),
            ("Bog'lanish", "📞 *Bog'lanish:*\n\n📱 Telegram: @Mukhtarv\n📞 Telefon: +998 94 330 00 41\n🌐 Sayt: Portfolio\n\n⚡ Bepul konsultatsiya — hoziroq yozing!", "Bog'lanish"),
        ]
        c.executemany("INSERT INTO faq (question, answer, category) VALUES (?, ?, ?)", default_faqs)

    conn.commit()
    conn.close()

def get_db():
    return sqlite3.connect(DB_PATH)

def save_user(user):
    """Foydalanuvchini saqlash"""
    conn = get_db()
    c = conn.cursor()
    c.execute('''INSERT OR REPLACE INTO users (user_id, username, full_name, last_active, messages_count)
                 VALUES (?, ?, ?, ?, COALESCE((SELECT messages_count FROM users WHERE user_id = ?), 0) + 1)''',
              (user.id, user.username, user.full_name, datetime.now(), user.id))
    conn.commit()
    conn.close()

def log_message(user_id, message_text, bot_response):
    """Xabarni loglash"""
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO messages_log (user_id, message_text, bot_response) VALUES (?, ?, ?)",
              (user_id, message_text, bot_response))
    conn.commit()
    conn.close()

def search_faq(query):
    """FAQ dan savol qidirish"""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT question, answer FROM faq")
    faqs = c.fetchall()
    conn.close()

    query_lower = query.lower()
    best_match = None
    best_score = 0

    for question, answer in faqs:
        q_lower = question.lower()
        # Oddiy kalit so'z qidirish
        query_words = query_lower.split()
        match_score = sum(1 for word in query_words if word in q_lower or q_lower in query_lower)

        # Asosiy kalit so'zlar tekshirish
        keywords = {
            'narx': ['narx', 'qancha', 'pul', 'baho', 'summa', 'to\'lov', 'arzon', 'qimmat', 'million', 'ming'],
            'vaqt': ['vaqt', 'qancha', 'muddat', 'tayyor', 'kun', 'hafta', 'oy', 'tez'],
            'texnologiya': ['texnologiya', 'dastur', 'til', 'framework', 'stack', 'python', 'javascript'],
            'bot': ['bot', 'telegram', 'nima qila'],
            'sayt': ['sayt', 'web', 'landing', 'dokon', 'internet'],
            'hosting': ['hosting', 'server', 'domen', 'bepul'],
            'yordam': ['yordam', 'quvvatlash', 'support', 'texnik'],
            'boglanish': ['boglanish', 'aloqa', 'telefon', 'raqam', 'kontakt']
        }

        for category, words in keywords.items():
            if any(w in query_lower for w in words) and any(w in q_lower for w in words):
                match_score += 3

        if match_score > best_score:
            best_score = match_score
            best_match = answer

    return best_match if best_score >= 1 else None


# =================================================================
# BOT HANDLERLARI
# =================================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start buyrug'i"""
    user = update.effective_user
    save_user(user)

    welcome_text = (
        f"👋 *Assalomu alaykum, {user.first_name}!*\n\n"
        "🚀 *MukhtarDev* — Professional web saytlar va Telegram botlar yaratish xizmati.\n\n"
        "📋 *Men sizga yordam bera olaman:*\n"
        "• 💰 Narxlar haqida\n"
        "• ⏱ Muddatlar haqida\n"
        "• 🛠 Texnologiyalar haqida\n"
        "• 🤖 Bot imkoniyatlari\n"
        "• 🌐 Sayt yaratish\n"
        "• 📞 Bog'lanish\n\n"
        "💡 *Istalgan savolingizni yozing yoki quyidagi tugmalardan birini bosing!*"
    )

    keyboard = [
        [
            InlineKeyboardButton("💰 Narxlar", callback_data="faq_narx"),
            InlineKeyboardButton("⏱ Muddatlar", callback_data="faq_muddat"),
        ],
        [
            InlineKeyboardButton("🤖 Bot xizmati", callback_data="faq_bot"),
            InlineKeyboardButton("🌐 Sayt xizmati", callback_data="faq_sayt"),
        ],
        [
            InlineKeyboardButton("🛠 Texnologiyalar", callback_data="faq_tech"),
            InlineKeyboardButton("💳 To'lov usullari", callback_data="faq_tolov"),
        ],
        [
            InlineKeyboardButton("🖥 Hosting", callback_data="faq_hosting"),
            InlineKeyboardButton("🔧 Qo'llab-quvvatlash", callback_data="faq_yordam"),
        ],
        [
            InlineKeyboardButton("📞 Bog'lanish", callback_data="faq_contact"),
            InlineKeyboardButton("📋 Barcha savollar", callback_data="faq_all"),
        ],
        [
            InlineKeyboardButton("🌐 Portfolio saytimiz", url="https://mukhtardev.uz"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

    # Adminga xabar
    if user.id != ADMIN_ID:
        await context.bot.send_message(
            ADMIN_ID,
            f"👤 *Yangi foydalanuvchi!*\n\n"
            f"Ism: {user.full_name}\n"
            f"Username: @{user.username or 'yoq'}\n"
            f"ID: `{user.id}`",
            parse_mode='Markdown'
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yordam buyrug'i"""
    save_user(update.effective_user)

    help_text = (
        "📚 *Yordam*\n\n"
        "*Buyruqlar:*\n"
        "/start — Botni boshlash\n"
        "/services — Xizmatlarimiz\n"
        "/prices — Narxlar\n"
        "/contact — Bog'lanish\n"
        "/help — Yordam\n\n"
        "💡 Istalgan savolingizni yozishingiz mumkin — men javob beraman!\n\n"
        "📞 *Jonli aloqa:*\n"
        "Telegram: @Mukhtarv\n"
        "Tel: +998 94 330 00 41"
    )

    await update.message.reply_text(help_text, parse_mode='Markdown')


async def services_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xizmatlar buyrug'i"""
    save_user(update.effective_user)

    text = (
        "🚀 *MukhtarDev Xizmatlari*\n\n"
        "🤖 *Telegram Bot*\n"
        "Avtomatik sotuvchi, CRM, o'yin, admin panel — har qanday bot.\n"
        "📌 300 ming so'mdan\n\n"
        "🌐 *Web Sayt*\n"
        "Landing page, internet do'kon, portfolio, korporativ sayt.\n"
        "📌 500 ming so'mdan\n\n"
        "📱 *Web Ilova*\n"
        "CRM tizimi, dashboard, boshqaruv paneli, SaaS.\n"
        "📌 800 ming so'mdan\n\n"
        "✨ Barcha loyihalarga bepul konsultatsiya!\n"
    )

    keyboard = [
        [InlineKeyboardButton("📞 Buyurtma berish", url="https://t.me/Mukhtarv")],
        [InlineKeyboardButton("🌐 Saytimizga o'tish", url="https://mukhtardev.uz")],
    ]

    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def prices_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Narxlar buyrug'i"""
    save_user(update.effective_user)

    text = (
        "💰 *Narxlar*\n\n"
        "┌─────────────────────┐\n"
        "│ 🌱 *Starter*             │\n"
        "│ 300 ming so'mdan      │\n"
        "│ • Oddiy bot/landing     │\n"
        "│ • 3-5 kun muddat        │\n"
        "│ • 1 oy texnik yordam  │\n"
        "├─────────────────────┤\n"
        "│ 🚀 *Professional*      │\n"
        "│ 700 ming so'mdan      │\n"
        "│ • Murakkab loyiha       │\n"
        "│ • Admin panel              │\n"
        "│ • 3 oy texnik yordam  │\n"
        "├─────────────────────┤\n"
        "│ 💎 *Enterprise*          │\n"
        "│ 1.5 mln+ so'mdan      │\n"
        "│ • CRM / SaaS / ERP    │\n"
        "│ • To'liq backend          │\n"
        "│ • 6 oy texnik yordam  │\n"
        "└─────────────────────┘\n\n"
        "💡 *50% oldindan, 50% tayyor bo'lganda*\n"
        "💳 *Karta:* `9860 0101 0716 7800` (Asadbek M.)\n"
        "💳 Uzcard, Humo, Click, Payme"
    )

    keyboard = [
        [InlineKeyboardButton("📞 Bepul konsultatsiya", url="https://t.me/Mukhtarv")],
    ]

    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bog'lanish buyrug'i"""
    save_user(update.effective_user)

    text = (
        "📞 *Bog'lanish*\n\n"
        "📱 *Telegram:* @Mukhtarv\n"
        "📞 *Telefon:* +998 94 330 00 41\n"
        "🌐 *Sayt:* mukhtardev.uz\n\n"
        "⚡ Bepul konsultatsiya — hoziroq yozing!\n"
        "🟢 Odatda 30 daqiqa ichida javob beraman."
    )

    keyboard = [
        [InlineKeyboardButton("📱 Telegram'da yozish", url="https://t.me/Mukhtarv")],
        [InlineKeyboardButton("📞 Qo'ng'iroq qilish", url="tel:+998943300041")],
        [InlineKeyboardButton("🌐 Portfolio sayt", url="https://mukhtardev.uz")],
    ]

    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# === ADMIN BUYRUQLARI ===
async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin — statistika"""
    if update.effective_user.id != ADMIN_ID:
        return

    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM messages_log")
    total_messages = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM faq")
    total_faqs = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM users WHERE date(last_active) = date('now')")
    today_users = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM messages_log WHERE date(created_at) = date('now')")
    today_messages = c.fetchone()[0]

    conn.close()

    text = (
        "📊 *Bot Statistikasi*\n\n"
        f"👥 Jami foydalanuvchilar: *{total_users}*\n"
        f"📩 Jami xabarlar: *{total_messages}*\n"
        f"📋 FAQ savollar: *{total_faqs}*\n\n"
        f"📅 *Bugun:*\n"
        f"👤 Faol foydalanuvchilar: *{today_users}*\n"
        f"💬 Xabarlar: *{today_messages}*"
    )

    await update.message.reply_text(text, parse_mode='Markdown')


async def admin_add_faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin — FAQ qo'shish: /addfaq Savol | Javob | Kategoriya"""
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text(
            "📝 *FAQ qo'shish formati:*\n\n"
            "`/addfaq Savol | Javob | Kategoriya`\n\n"
            "Masalan:\n"
            "`/addfaq Hosting bormi? | Ha, bepul hosting beramiz! | Hosting`",
            parse_mode='Markdown'
        )
        return

    text = ' '.join(context.args)
    parts = text.split('|')

    if len(parts) < 2:
        await update.message.reply_text("❌ Noto'g'ri format. `Savol | Javob | Kategoriya` ko'rinishida yozing.", parse_mode='Markdown')
        return

    question = parts[0].strip()
    answer = parts[1].strip()
    category = parts[2].strip() if len(parts) > 2 else "Umumiy"

    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO faq (question, answer, category) VALUES (?, ?, ?)", (question, answer, category))
    conn.commit()
    conn.close()

    await update.message.reply_text(
        f"✅ *FAQ qo'shildi!*\n\n"
        f"❓ Savol: {question}\n"
        f"📂 Kategoriya: {category}",
        parse_mode='Markdown'
    )


async def admin_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin — barcha foydalanuvchilarga xabar yuborish"""
    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text(
            "📢 *Xabar yuborish:*\n`/broadcast Xabar matni`",
            parse_mode='Markdown'
        )
        return

    text = ' '.join(context.args)
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT user_id FROM users")
    users = c.fetchall()
    conn.close()

    sent = 0
    failed = 0
    for (user_id,) in users:
        try:
            await context.bot.send_message(user_id, f"📢 *MukhtarDev xabar:*\n\n{text}", parse_mode='Markdown')
            sent += 1
        except Exception:
            failed += 1

    await update.message.reply_text(
        f"📊 *Natija:*\n✅ Yuborildi: {sent}\n❌ Xato: {failed}",
        parse_mode='Markdown'
    )


# === CALLBACK HANDLER ===
FAQ_CALLBACKS = {
    "faq_narx": "Narxlar qanday?",
    "faq_muddat": "Qancha vaqtda tayyor bo'ladi?",
    "faq_bot": "Bot nima qila oladi?",
    "faq_sayt": "Sayt yaratish xizmatingiz bormi?",
    "faq_tech": "Qaysi texnologiyalar bilan ishlaysiz?",
    "faq_tolov": "To'lov qanday?",
    "faq_hosting": "Bepul hosting berasizmi?",
    "faq_yordam": "Qo'llab quvvatlash bormi?",
    "faq_contact": "Bog'lanish",
}

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inline tugmalar callback"""
    query = update.callback_query
    await query.answer()

    callback_data = query.data

    if callback_data == "faq_all":
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT question, category FROM faq ORDER BY category")
        faqs = c.fetchall()
        conn.close()

        text = "📋 *Barcha savollar:*\n\n"
        current_cat = ""
        for q, cat in faqs:
            if cat != current_cat:
                text += f"\n📂 *{cat}*\n"
                current_cat = cat
            text += f"  • {q}\n"

        text += "\n💡 Istalgan savolni yozing — javob beraman!"

        back_keyboard = [[InlineKeyboardButton("🔙 Bosh menu", callback_data="back_start")]]

        await query.edit_message_text(
            text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(back_keyboard)
        )
        return

    if callback_data == "back_start":
        keyboard = [
            [
                InlineKeyboardButton("💰 Narxlar", callback_data="faq_narx"),
                InlineKeyboardButton("⏱ Muddatlar", callback_data="faq_muddat"),
            ],
            [
                InlineKeyboardButton("🤖 Bot xizmati", callback_data="faq_bot"),
                InlineKeyboardButton("🌐 Sayt xizmati", callback_data="faq_sayt"),
            ],
            [
                InlineKeyboardButton("🛠 Texnologiyalar", callback_data="faq_tech"),
                InlineKeyboardButton("💳 To'lov usullari", callback_data="faq_tolov"),
            ],
            [
                InlineKeyboardButton("🖥 Hosting", callback_data="faq_hosting"),
                InlineKeyboardButton("🔧 Qo'llab-quvvatlash", callback_data="faq_yordam"),
            ],
            [
                InlineKeyboardButton("📞 Bog'lanish", callback_data="faq_contact"),
                InlineKeyboardButton("📋 Barcha savollar", callback_data="faq_all"),
            ],
        ]

        await query.edit_message_text(
            "📋 *Qaysi mavzu bo'yicha savol bor?*\n\nTugmalarni bosing yoki savolingizni yozing:",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    if callback_data in FAQ_CALLBACKS:
        question = FAQ_CALLBACKS[callback_data]
        answer = search_faq(question)

        if answer:
            back_keyboard = [
                [InlineKeyboardButton("🔙 Bosh menu", callback_data="back_start")],
                [InlineKeyboardButton("📞 Bog'lanish", url="https://t.me/Mukhtarv")],
            ]


            await query.edit_message_text(
                answer,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(back_keyboard)
            )


# === XABAR HANDLER ===
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Oddiy xabarlarga javob berish"""
    user = update.effective_user
    save_user(user)

    user_message = update.message.text

    # FAQ dan qidirish
    answer = search_faq(user_message)

    if answer:
        keyboard = [
            [InlineKeyboardButton("📋 Boshqa savollar", callback_data="faq_all")],
            [InlineKeyboardButton("📞 Jonli aloqa", url="https://t.me/Mukhtarv")],
        ]

        await update.message.reply_text(
            answer,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        log_message(user.id, user_message, "FAQ javob berildi")
    else:
        # Javob topilmasa
        not_found_text = (
            "🤔 Kechirasiz, bu savolga avtomatik javob topa olmadim.\n\n"
            "📞 *Quyidagi usullar bilan bog'laning:*\n"
            "• Telegram: @Mukhtarv\n"
            "• Tel: +998 94 330 00 41\n\n"
            "⚡ Tez orada javob beriladi!"
        )

        keyboard = [
            [InlineKeyboardButton("📱 Telegram'da yozish", url="https://t.me/Mukhtarv")],
            [InlineKeyboardButton("📋 FAQ savollar", callback_data="faq_all")],
        ]

        await update.message.reply_text(
            not_found_text,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        log_message(user.id, user_message, "Javob topilmadi")

        # Adminga xabar
        if user.id != ADMIN_ID:
            await context.bot.send_message(
                ADMIN_ID,
                f"❓ *Javobsiz savol:*\n\n"
                f"👤 {user.full_name} (@{user.username or 'nomalum'})\n"
                f"💬 {user_message}\n\n"
                f"📌 Javob berish uchun foydalanuvchiga yozing yoki /addfaq bilan FAQ ga qo'shing.",
                parse_mode='Markdown'
            )


# === BOT ISHGA TUSHIRISH ===
def main():
    """Botni ishga tushirish"""
    # Database yaratish
    init_db()

    # Bot yaratish
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlerlar
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("services", services_command))
    app.add_handler(CommandHandler("prices", prices_command))
    app.add_handler(CommandHandler("contact", contact_command))

    # Admin buyruqlari
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CommandHandler("addfaq", admin_add_faq))
    app.add_handler(CommandHandler("broadcast", admin_broadcast))

    # Callback handler
    app.add_handler(CallbackQueryHandler(button_callback))

    # Xabar handler
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Botni ishga tushirish
    logger.info("🚀 MukhtarDev FAQ Bot ishga tushdi!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
