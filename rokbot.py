import asyncio
import logging
import os
import sqlite3
from datetime import datetime

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

DB_FILE = "rokhpadbot.db"

SERVICE, PROBLEM, AREA, LOCATION, PHONE, CONFIRM, EXPERT_PHONE, BOT_TYPE, BOT_PURPOSE, BOT_PLATFORM, BOT_FEATURES, BOT_PHONE, BOT_CONFIRM = range(13)


MAIN_KEYBOARD = [
    ["🔧 درخواست سرویس"],
    ["🤖 سفارش ساخت ربات"],
    ["📞 صحبت با کارشناس"],
    ["ℹ️ خدمات رخپاد"],
]

SERVICE_KEYBOARD = [
    ["🔧 مشکل کامپیوتر / لپ‌تاپ"],
    ["💾 بازیابی اطلاعات"],
    ["🖨️ پرینتر و تجهیزات"],
    ["🌐 شبکه و اینترنت"],
    ["❌ لغو"],
]

LOCATION_KEYBOARD = [
    ["🏠 منزل"],
    ["🏢 محل کار"],
    ["❌ لغو"],
]

CONFIRM_KEYBOARD = [
    ["✅ تأیید و ثبت درخواست"],
    ["❌ لغو"],
]

BOT_PLATFORM_KEYBOARD = [
    ["تلگرام"],
    ["روبیکا"],
    ["بله"],
    ["چند پیام‌رسان / سایر"],
    ["❌ لغو"],
]

BOT_CONFIRM_KEYBOARD = [
    ["✅ تأیید و ارسال سفارش"],
    ["❌ لغو"],
]


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            service TEXT,
            problem TEXT,
            area TEXT,
            location TEXT,
            phone TEXT,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bot_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            bot_type TEXT,
            purpose TEXT,
            platform TEXT,
            features TEXT,
            phone TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام 👋\n"
        "به رخپاد خوش آمدید.\n"
        "این ربات برای ثبت درخواست تعمیر و سرویس کامپیوتر و لپ‌تاپ، "
        "پرینتر و تجهیزات، خدمات شبکه، بازیابی اطلاعات و سفارش طراحی و ساخت ربات است.\n\n"
        "لطفاً از منوی زیر انتخاب کنید:",
        reply_markup=ReplyKeyboardMarkup(
            MAIN_KEYBOARD,
            resize_keyboard=True
        ),
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "لطفاً یکی از گزینه‌های منو را انتخاب کنید.",
        reply_markup=ReplyKeyboardMarkup(
            MAIN_KEYBOARD,
            resize_keyboard=True
        ),
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Chat ID شما:\n{update.effective_chat.id}"
    )


async def start_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    await update.message.reply_text(
        "حتماً 👍\n"
        "برای ثبت درخواست، نوع خدمت مورد نیازتان را انتخاب کنید:",
        reply_markup=ReplyKeyboardMarkup(
            SERVICE_KEYBOARD,
            resize_keyboard=True
        ),
    )

    return SERVICE


async def start_expert_call(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    await update.message.reply_text(
        "📞 درخواست تماس با کارشناس\n\n"
        "لطفاً شماره تماس خود را ارسال کنید:",
        reply_markup=ReplyKeyboardMarkup(
            [["❌ لغو"]],
            resize_keyboard=True
        ),
    )

    return EXPERT_PHONE



async def start_bot_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "🤖 سفارش طراحی و ساخت ربات\n\n"
        "چه نوع رباتی مدنظرتان است؟\n"
        "مثلاً: ربات پاسخ‌گو، فروشگاهی، ثبت سفارش، پشتیبانی یا ربات اختصاصی.",
        reply_markup=ReplyKeyboardMarkup([["❌ لغو"]], resize_keyboard=True),
    )
    return BOT_TYPE


async def get_bot_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)
    context.user_data["bot_type"] = update.message.text.strip()
    await update.message.reply_text("این ربات قرار است چه کاری انجام دهد؟ هدف یا مسئله‌ای را که باید حل کند توضیح دهید:")
    return BOT_PURPOSE


async def get_bot_purpose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)
    context.user_data["bot_purpose"] = update.message.text.strip()
    await update.message.reply_text(
        "ربات برای کدام پیام‌رسان یا بستر ساخته شود؟",
        reply_markup=ReplyKeyboardMarkup(BOT_PLATFORM_KEYBOARD, resize_keyboard=True),
    )
    return BOT_PLATFORM


async def get_bot_platform(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)
    context.user_data["bot_platform"] = update.message.text.strip()
    await update.message.reply_text(
        "چه امکاناتی لازم دارید؟ موارد دلخواه را بنویسید؛ اگر هنوز مطمئن نیستید، بنویسید «نیاز به مشاوره دارم».",
        reply_markup=ReplyKeyboardMarkup([["❌ لغو"]], resize_keyboard=True),
    )
    return BOT_FEATURES


async def get_bot_features(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)
    context.user_data["bot_features"] = update.message.text.strip()
    await update.message.reply_text("لطفاً شماره تماس برای هماهنگی را وارد کنید:")
    return BOT_PHONE


async def get_bot_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)
    context.user_data["bot_phone"] = update.message.text.strip()
    data = context.user_data
    summary = (
        "📋 خلاصه سفارش ساخت ربات\n\n"
        f"🤖 نوع ربات: {data['bot_type']}\n"
        f"🎯 کاربرد: {data['bot_purpose']}\n"
        f"📱 بستر: {data['bot_platform']}\n"
        f"⚙️ امکانات: {data['bot_features']}\n"
        f"☎️ شماره تماس: {data['bot_phone']}\n\n"
        "آیا اطلاعات صحیح است و سفارش برای بررسی به رخپاد ارسال شود؟"
    )
    await update.message.reply_text(
        summary,
        reply_markup=ReplyKeyboardMarkup(BOT_CONFIRM_KEYBOARD, resize_keyboard=True),
    )
    return BOT_CONFIRM


async def confirm_bot_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    if choice == "❌ لغو":
        return await cancel(update, context)
    if choice != "✅ تأیید و ارسال سفارش":
        await update.message.reply_text("لطفاً یکی از گزینه‌های نمایش‌داده‌شده را انتخاب کنید.")
        return BOT_CONFIRM
    data = context.user_data
    user = update.effective_user
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO bot_orders
        (user_id, username, bot_type, purpose, platform, features, phone, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            user.id, user.username or "", data["bot_type"], data["bot_purpose"],
            data["bot_platform"], data["bot_features"], data["bot_phone"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    order_id = cur.lastrowid
    conn.commit()
    conn.close()
    admin_chat_id = os.getenv("ADMIN_CHAT_ID")
    if admin_chat_id:
        notification = (
            "🤖 سفارش جدید ساخت ربات رخپاد\n\n"
            f"🆔 شماره سفارش: #{order_id}\n"
            f"🤖 نوع ربات: {data['bot_type']}\n"
            f"🎯 کاربرد: {data['bot_purpose']}\n"
            f"📱 بستر: {data['bot_platform']}\n"
            f"⚙️ امکانات: {data['bot_features']}\n"
            f"☎️ شماره تماس: {data['bot_phone']}\n"
            f"👤 کاربر: @{user.username if user.username else 'بدون نام کاربری'}\n"
            f"🆔 شناسه کاربر: {user.id}"
        )
        try:
            await context.bot.send_message(chat_id=int(admin_chat_id), text=notification)
        except Exception as e:
            print(f"Bot order notification error: {e}")
    await update.message.reply_text(
        f"✅ سفارش شما برای بررسی ثبت شد.\nشماره سفارش: #{order_id}\n"
        "کارشناس رخپاد برای بررسی جزئیات و هماهنگی با شما تماس خواهد گرفت.",
        reply_markup=ReplyKeyboardMarkup(MAIN_KEYBOARD, resize_keyboard=True),
    )
    context.user_data.clear()
    return ConversationHandler.END


async def save_expert_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()

    if phone == "❌ لغو":
        return await cancel(update, context)

    user = update.effective_user

    admin_chat_id = os.getenv("ADMIN_CHAT_ID")

    if admin_chat_id:
        notification = (
            "📞 درخواست تماس با کارشناس\n\n"
            f"📱 شماره تماس: {phone}\n"
            f"🆔 شناسه کاربر: {user.id}\n"
            f"👤 نام کاربری: @{user.username if user.username else 'بدون نام کاربری'}"
        )

        try:
            await context.bot.send_message(
                chat_id=int(admin_chat_id),
                text=notification
            )
        except Exception as e:
            print(f"Expert call notification error: {e}")

    await update.message.reply_text(
        "✅ درخواست تماس شما ثبت شد.\n\n"
        "کارشناس رخپاد در اولین فرصت با شما تماس خواهد گرفت.",
        reply_markup=ReplyKeyboardMarkup(
            MAIN_KEYBOARD,
            resize_keyboard=True
        ),
    )

    context.user_data.clear()

    return ConversationHandler.END


async def get_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    service = update.message.text

    if service == "❌ لغو":
        return await cancel(update, context)

    context.user_data["service"] = service

    await update.message.reply_text(
        "لطفاً مشکل یا درخواست خود را در چند جمله توضیح دهید:",
        reply_markup=ReplyKeyboardMarkup(
            [["❌ لغو"]],
            resize_keyboard=True
        ),
    )

    return PROBLEM


async def get_problem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)

    context.user_data["problem"] = update.message.text

    await update.message.reply_text(
        "محدوده یا منطقه شما در تهران چیست؟\n"
        "مثلاً: صادقیه، تهرانپارس، ونک، مرکز تهران و..."
    )

    return AREA


async def get_area(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["area"] = update.message.text

    await update.message.reply_text(
        "خدمت در کجا انجام شود؟",
        reply_markup=ReplyKeyboardMarkup(
            LOCATION_KEYBOARD,
            resize_keyboard=True
        ),
    )

    return LOCATION


async def get_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    location = update.message.text

    if location == "❌ لغو":
        return await cancel(update, context)

    context.user_data["location"] = location

    await update.message.reply_text(
        "لطفاً شماره تماس خود را وارد کنید:"
    )

    return PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text.strip()

    if phone == "❌ لغو":
        return await cancel(update, context)

    context.user_data["phone"] = phone

    data = context.user_data

    summary = (
        "📋 اطلاعات درخواست\n\n"
        f"🔧 خدمت: {data['service']}\n"
        f"📝 مشکل: {data['problem']}\n"
        f"📍 محدوده: {data['area']}\n"
        f"🏠 محل خدمت: {data['location']}\n"
        f"📞 شماره تماس: {data['phone']}\n\n"
        "آیا اطلاعات بالا صحیح است؟"
    )

    await update.message.reply_text(
        summary,
        reply_markup=ReplyKeyboardMarkup(
            CONFIRM_KEYBOARD,
            resize_keyboard=True
        ),
    )

    return CONFIRM


async def confirm_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "❌ لغو":
        return await cancel(update, context)

    if update.message.text != "✅ تأیید و ثبت درخواست":
        await update.message.reply_text(
            "لطفاً یکی از گزینه‌های نمایش‌داده‌شده را انتخاب کنید."
        )
        return CONFIRM

    data = context.user_data
    user = update.effective_user

    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO requests
        (user_id, username, service, problem, area, location, phone, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user.id,
        user.username or "",
        data["service"],
        data["problem"],
        data["area"],
        data["location"],
        data["phone"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    ))

    request_id = cur.lastrowid

    conn.commit()
    conn.close()

    # اعلان مدیر
    admin_chat_id = os.getenv("ADMIN_CHAT_ID")

    if admin_chat_id:
        notification = (
            "🔔 درخواست جدید رخپاد\n\n"
            f"🆔 شماره درخواست: #{request_id}\n"
            f"🔧 خدمت: {data['service']}\n"
            f"📝 مشکل: {data['problem']}\n"
            f"📍 محدوده: {data['area']}\n"
            f"🏠 محل خدمت: {data['location']}\n"
            f"📞 شماره تماس: {data['phone']}\n"
            f"👤 کاربر: @{user.username if user.username else 'بدون نام کاربری'}"
        )

        try:
            await context.bot.send_message(
                chat_id=int(admin_chat_id),
                text=notification
            )
        except Exception as e:
            print(f"Admin notification error: {e}")

    await update.message.reply_text(
        f"✅ درخواست شما با موفقیت ثبت شد.\n\n"
        f"شماره درخواست: #{request_id}\n\n"
        "رخپاد در اولین فرصت برای هماهنگی با شما تماس خواهد گرفت.",
        reply_markup=ReplyKeyboardMarkup(
            MAIN_KEYBOARD,
            resize_keyboard=True
        ),
    )

    context.user_data.clear()

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    await update.message.reply_text(
        "درخواست لغو شد.",
        reply_markup=ReplyKeyboardMarkup(
            MAIN_KEYBOARD,
            resize_keyboard=True
        ),
    )

    return ConversationHandler.END


async def button_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "ℹ️ خدمات رخپاد":
        await update.message.reply_text(
            "خدمات رخپاد:\n"
            "🔧 تعمیر و سرویس کامپیوتر و لپ‌تاپ\n"
            "💾 بازیابی اطلاعات\n"
            "🖨️ پرینتر و تجهیزات\n"
            "🌐 شبکه و اینترنت\n"
            "🤖 طراحی و ساخت ربات",
        )
        return

    await update.message.reply_text(
        "لطفاً از گزینه‌های منو استفاده کنید.",
        reply_markup=ReplyKeyboardMarkup(
            MAIN_KEYBOARD,
            resize_keyboard=True
        ),
    )

init_db()

app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("menu", menu))
app.add_handler(CommandHandler("myid", myid))

conversation_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Regex("^🔧 درخواست سرویس$"),
            start_request
        ),
        MessageHandler(
            filters.Regex("^📞 صحبت با کارشناس$"),
            start_expert_call
        ),
        MessageHandler(
            filters.Regex("^🤖 سفارش ساخت ربات$"),
            start_bot_order
        ),
    ],
    states={
        SERVICE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_service)
        ],
        PROBLEM: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_problem)
        ],
        AREA: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_area)
        ],
        LOCATION: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_location)
        ],
        PHONE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)
        ],
        CONFIRM: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_request)
        ],
        EXPERT_PHONE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, save_expert_phone)
        ],
        BOT_TYPE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_bot_type)
        ],
        BOT_PURPOSE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_bot_purpose)
        ],
        BOT_PLATFORM: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_bot_platform)
        ],
        BOT_FEATURES: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_bot_features)
        ],
        BOT_PHONE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, get_bot_phone)
        ],
        BOT_CONFIRM: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_bot_order)
        ],
    },
    allow_reentry=True,
    fallbacks=[
        CommandHandler("cancel", cancel),
        MessageHandler(filters.Regex("^❌ لغو$"), cancel),
    ],
)

app.add_handler(conversation_handler)
app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, button_router)
)

def polling_error(error):
    # PTB retries transient polling NetworkError exceptions automatically.
    logging.warning("Telegram polling network error; retrying: %s", error)


async def application_error(update, context):
    logging.error(
        "Unhandled update error",
        exc_info=(type(context.error), context.error, context.error.__traceback__),
    )


app.add_error_handler(application_error)


async def run_bot():
    """Run one polling session and shut down the PTB application cleanly."""
    await app.initialize()
    try:
        await app.start()
        await app.updater.start_polling(
            poll_interval=1.0,
            timeout=30,
            bootstrap_retries=-1,
            drop_pending_updates=False,
            read_timeout=30,
            write_timeout=30,
            connect_timeout=30,
            pool_timeout=30,
            error_callback=polling_error,
        )
        session_seconds = int(os.getenv("BOT_SESSION_SECONDS", "19800"))
        logging.info(
            "ROKHPADbot is running; planned session length: %s seconds.",
            session_seconds,
        )
        await asyncio.sleep(session_seconds)
    finally:
        # Stop in dependency order; nested finally blocks ensure shutdown is attempted.
        try:
            if app.updater.running:
                await app.updater.stop()
        finally:
            try:
                if app.running:
                    await app.stop()
            finally:
                await app.shutdown()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        asyncio.run(run_bot())
    except KeyboardInterrupt:
        logging.info("ROKHPADbot stopped by keyboard interrupt.")