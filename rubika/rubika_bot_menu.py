import os
import time
import json
import logging
import sqlite3
from contextlib import contextmanager
import requests
from dotenv import load_dotenv
from datetime import datetime

# ROKHPAD Rubika bot — menu/workflow implementation matching Telegram rokbot.py.
load_dotenv()

TOKEN = os.getenv("RUBIKA_BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("RUBIKA_ADMIN_CHAT_ID", "").strip()
BASE_URL = f"https://botapi.rubika.ir/v3/{TOKEN}" if TOKEN else ""
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rokhpad_rubika.db")

POLL_LIMIT = 100
POLL_TIMEOUT = 30
RETRY_DELAY = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("rokhpad-rubika")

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
CANCEL_KEYBOARD = [["❌ لغو"]]

SERVICE_NAMES = [row[0] for row in SERVICE_KEYBOARD[:-1]]
MAIN_BUTTONS = {item for row in MAIN_KEYBOARD for item in row}


def api_call(method, payload):
    response = requests.post(
        f"{BASE_URL}/{method}",
        json=payload,
        timeout=POLL_TIMEOUT,
    )
    response.raise_for_status()
    result = response.json()
    if result.get("status") != "OK":
        detail = result.get("status_det") or result.get("status") or "Unknown API error"
        raise RuntimeError(f"Rubika API {method} failed: {detail}")
    return result.get("data") or {}


def keypad(rows):
    return {
        "rows": [
            {
                "buttons": [
                    {"button_text": text, "id": f"rk_{i}_{j}", "type": "Simple"}
                    for j, text in enumerate(row)
                ]
            }
            for i, row in enumerate(rows)
        ],
        "resize_keyboard": True,
        "on_time_keyboard": False,
    }


def send_text(chat_id, text, rows=None, reply_to_message_id=None):
    payload = {"chat_id": chat_id, "text": text}
    if rows is not None:
        payload["chat_keypad"] = keypad(rows)
        payload["chat_keypad_type"] = "New"
    if reply_to_message_id:
        payload["reply_to_message_id"] = reply_to_message_id
    return api_call("sendMessage", payload)


@contextmanager
def db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                username TEXT,
                service TEXT,
                problem TEXT,
                area TEXT,
                location TEXT,
                phone TEXT,
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bot_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                username TEXT,
                bot_type TEXT,
                purpose TEXT,
                platform TEXT,
                features TEXT,
                phone TEXT,
                created_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS processed_messages (
                message_key TEXT PRIMARY KEY,
                processed_at TEXT NOT NULL
            )
        """)


def load_state(chat_id):
    # Conversation state is persisted in SQLite so a bot restart does not
    # discard an in-progress request.
    with db() as conn:
        row = conn.execute(
            "SELECT state_json FROM user_states WHERE chat_id = ?",
            (str(chat_id),),
        ).fetchone()
    return json.loads(row["state_json"]) if row else {}


def save_state(chat_id, state):
    with db() as conn:
        if state:
            conn.execute("""
                INSERT INTO user_states(chat_id, state_json) VALUES(?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET state_json=excluded.state_json
            """, (str(chat_id), json.dumps(state, ensure_ascii=False)))
        else:
            conn.execute("DELETE FROM user_states WHERE chat_id = ?", (str(chat_id),))


def ensure_state_table():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_states (
                chat_id TEXT PRIMARY KEY,
                state_json TEXT NOT NULL
            )
        """)


def user_details(message):
    sender = message.get("sender") or {}
    sender_id = message.get("sender_id") or sender.get("user_id") or ""
    username = (
        message.get("username")
        or sender.get("username")
        or ""
    )
    return str(sender_id), str(username)


def notify_admin(text):
    if not ADMIN_CHAT_ID:
        log.info("Admin notification skipped: RUBIKA_ADMIN_CHAT_ID is not configured.")
        return
    try:
        send_text(ADMIN_CHAT_ID, text)
    except Exception as exc:
        log.error("Admin notification failed: %s", type(exc).__name__)


def main_menu(chat_id, greeting=False, reply_to=None):
    text = (
        "سلام 👋\n"
        "به رخپاد خوش آمدید.\n"
        "این ربات برای ثبت درخواست تعمیر و سرویس کامپیوتر و لپ‌تاپ، "
        "پرینتر و تجهیزات، خدمات شبکه، بازیابی اطلاعات و سفارش طراحی و ساخت ربات است.\n\n"
        "لطفاً از منوی زیر انتخاب کنید:"
        if greeting else "لطفاً یکی از گزینه‌های منو را انتخاب کنید:"
    )
    send_text(chat_id, text, MAIN_KEYBOARD, reply_to)


def cancel(chat_id, state):
    state.clear()
    save_state(chat_id, state)
    send_text(chat_id, "درخواست لغو شد.", MAIN_KEYBOARD)


def finish_request(chat_id, state, sender_id, username):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        cur = conn.execute("""
            INSERT INTO requests
            (user_id, username, service, problem, area, location, phone, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sender_id, username, state["service"], state["problem"],
            state["area"], state["location"], state["phone"], now,
        ))
        request_id = cur.lastrowid

    admin_text = (
        "🔔 درخواست جدید رخپاد\n\n"
        f"🆔 شماره درخواست: #{request_id}\n"
        f"🔧 خدمت: {state['service']}\n"
        f"📝 مشکل: {state['problem']}\n"
        f"📍 محدوده: {state['area']}\n"
        f"🏠 محل خدمت: {state['location']}\n"
        f"📞 شماره تماس: {state['phone']}\n"
        f"👤 کاربر: @{username if username else 'بدون نام کاربری'}"
    )
    notify_admin(admin_text)
    state.clear()
    save_state(chat_id, state)
    send_text(
        chat_id,
        f"✅ درخواست شما با موفقیت ثبت شد.\n\n"
        f"شماره درخواست: #{request_id}\n\n"
        "رخپاد در اولین فرصت برای هماهنگی با شما تماس خواهد گرفت.",
        MAIN_KEYBOARD,
    )


def finish_bot_order(chat_id, state, sender_id, username):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with db() as conn:
        cur = conn.execute("""
            INSERT INTO bot_orders
            (user_id, username, bot_type, purpose, platform, features, phone, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            sender_id, username, "تعیین در مشاوره با کارشناس",
            state["bot_purpose"], state["bot_platform"],
            "تعیین در مشاوره با کارشناس", state["bot_phone"], now,
        ))
        order_id = cur.lastrowid

    admin_text = (
        "🤖 درخواست جدید مشاوره ساخت ربات رخپاد\n\n"
        f"🆔 شماره درخواست: #{order_id}\n"
        f"🎯 کاربرد موردنظر: {state['bot_purpose']}\n"
        f"📱 پیام‌رسان: {state['bot_platform']}\n"
        f"☎️ شماره تماس برای پیگیری: {state['bot_phone']}\n"
        "⚙️ نوع ربات و امکانات: در تماس مشاوره مشخص شود\n"
        f"👤 کاربر: @{username if username else 'بدون نام کاربری'}"
    )
    notify_admin(admin_text)
    state.clear()
    save_state(chat_id, state)
    send_text(
        chat_id,
        f"✅ درخواست مشاوره شما ثبت شد.\nشماره درخواست: #{order_id}\n\n"
        "کارشناس رخپاد برای گفت‌وگو درباره جزئیات و امکانات موردنیاز با شما تماس خواهد گرفت.",
        MAIN_KEYBOARD,
    )


def process_text(chat_id, message, text):
    sender_id, username = user_details(message)
    state = load_state(chat_id)
    text = (text or "").strip()

    if text in ("/start", "/menu", "منوی اصلی"):
        state.clear()
        save_state(chat_id, state)
        main_menu(chat_id, greeting=(text == "/start"))
        return

    if text in ("/cancel", "❌ لغو"):
        cancel(chat_id, state)
        return

    if text == "ℹ️ خدمات رخپاد":
        send_text(
            chat_id,
            "خدمات رخپاد:\n"
            "🔧 تعمیر و سرویس کامپیوتر و لپ‌تاپ\n"
            "💾 بازیابی اطلاعات\n"
            "🖨️ پرینتر و تجهیزات\n"
            "🌐 شبکه و اینترنت\n"
            "🤖 طراحی و ساخت ربات",
            MAIN_KEYBOARD,
        )
        return

    if text == "🔧 درخواست سرویس":
        state.clear()
        state["step"] = "service"
        save_state(chat_id, state)
        send_text(
            chat_id,
            "حتماً 👍\nبرای ثبت درخواست، نوع خدمت مورد نیازتان را انتخاب کنید:",
            SERVICE_KEYBOARD,
        )
        return

    if text == "🤖 سفارش ساخت ربات":
        state.clear()
        state["step"] = "bot_purpose"
        save_state(chat_id, state)
        send_text(
            chat_id,
            "🤖 سفارش طراحی و ساخت ربات\n\n"
            "ربات را برای چه کاری نیاز دارید؟\n"
            "لطفاً کاربرد یا مسئله‌ای را که می‌خواهید ربات برایتان حل کند، کوتاه توضیح دهید.",
            CANCEL_KEYBOARD,
        )
        return

    if text == "📞 صحبت با کارشناس":
        state.clear()
        state["step"] = "expert_phone"
        save_state(chat_id, state)
        send_text(
            chat_id,
            "📞 درخواست تماس با کارشناس\n\nلطفاً شماره تماس خود را ارسال کنید:",
            CANCEL_KEYBOARD,
        )
        return

    step = state.get("step")

    if step == "service":
        if text not in SERVICE_NAMES:
            send_text(chat_id, "لطفاً نوع خدمت را از گزینه‌های منو انتخاب کنید:", SERVICE_KEYBOARD)
            return
        state["service"] = text
        state["step"] = "problem"
        save_state(chat_id, state)
        send_text(chat_id, "لطفاً مشکل یا درخواست خود را در چند جمله توضیح دهید:", CANCEL_KEYBOARD)
        return

    if step == "problem":
        state["problem"] = text
        state["step"] = "area"
        save_state(chat_id, state)
        send_text(chat_id, "محدوده یا منطقه شما در تهران چیست؟\nمثلاً: صادقیه، تهرانپارس، ونک، مرکز تهران و...", CANCEL_KEYBOARD)
        return

    if step == "area":
        state["area"] = text
        state["step"] = "location"
        save_state(chat_id, state)
        send_text(chat_id, "خدمت در کجا انجام شود؟", LOCATION_KEYBOARD)
        return

    if step == "location":
        if text not in ("🏠 منزل", "🏢 محل کار"):
            send_text(chat_id, "لطفاً محل انجام خدمت را انتخاب کنید:", LOCATION_KEYBOARD)
            return
        state["location"] = text
        state["step"] = "phone"
        save_state(chat_id, state)
        send_text(chat_id, "لطفاً شماره تماس خود را وارد کنید:", CANCEL_KEYBOARD)
        return

    if step == "phone":
        state["phone"] = text
        state["step"] = "confirm"
        save_state(chat_id, state)
        summary = (
            "📋 اطلاعات درخواست\n\n"
            f"🔧 خدمت: {state['service']}\n"
            f"📝 مشکل: {state['problem']}\n"
            f"📍 محدوده: {state['area']}\n"
            f"🏠 محل خدمت: {state['location']}\n"
            f"📞 شماره تماس: {state['phone']}\n\n"
            "آیا اطلاعات بالا صحیح است؟"
        )
        send_text(chat_id, summary, CONFIRM_KEYBOARD)
        return

    if step == "confirm":
        if text == "✅ تأیید و ثبت درخواست":
            finish_request(chat_id, state, sender_id, username)
        else:
            send_text(chat_id, "لطفاً تأیید و ثبت درخواست یا لغو را انتخاب کنید:", CONFIRM_KEYBOARD)
        return

    if step == "expert_phone":
        admin_text = (
            "📞 درخواست تماس با کارشناس\n\n"
            f"📱 شماره تماس: {text}\n"
            f"🆔 شناسه کاربر: {sender_id or 'در دسترس نیست'}\n"
            f"👤 نام کاربری: @{username if username else 'بدون نام کاربری'}"
        )
        notify_admin(admin_text)
        state.clear()
        save_state(chat_id, state)
        send_text(
            chat_id,
            "✅ درخواست تماس شما ثبت شد.\n\nکارشناس رخپاد در اولین فرصت با شما تماس خواهد گرفت.",
            MAIN_KEYBOARD,
        )
        return

    if step == "bot_purpose":
        state["bot_purpose"] = text
        state["step"] = "bot_platform"
        save_state(chat_id, state)
        send_text(chat_id, "ربات را برای کدام پیام‌رسان نیاز دارید؟", BOT_PLATFORM_KEYBOARD)
        return

    if step == "bot_platform":
        allowed = [row[0] for row in BOT_PLATFORM_KEYBOARD[:-1]]
        if text not in allowed:
            send_text(chat_id, "لطفاً پیام‌رسان موردنظر را انتخاب کنید:", BOT_PLATFORM_KEYBOARD)
            return
        state["bot_platform"] = text
        state["step"] = "bot_phone"
        save_state(chat_id, state)
        send_text(
            chat_id,
            "لطفاً شماره تماس خود را وارد کنید تا کارشناس رخپاد برای مشاوره و بررسی جزئیات با شما تماس بگیرد:",
            CANCEL_KEYBOARD,
        )
        return

    if step == "bot_phone":
        state["bot_phone"] = text
        finish_bot_order(chat_id, state, sender_id, username)
        return

    if text.startswith("/"):
        main_menu(chat_id)
        return

    main_menu(chat_id)


def is_processed(message_key):
    with db() as conn:
        row = conn.execute(
            "SELECT 1 FROM processed_messages WHERE message_key = ?",
            (message_key,),
        ).fetchone()
        return row is not None


def mark_processed(message_key):
    with db() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO processed_messages(message_key, processed_at) VALUES(?, ?)",
            (message_key, datetime.now().isoformat(timespec="seconds")),
        )


def process_update(update):
    if update.get("type") != "NewMessage":
        return

    message = update.get("new_message") or {}
    chat_id = message.get("chat_id") or update.get("chat_id")
    if not chat_id:
        log.warning("Incoming message without chat_id; ignored.")
        return

    message_id = message.get("message_id") or ""
    message_key = f"{chat_id}:{message_id}" if message_id else ""
    if message_key and is_processed(message_key):
        return

    text = message.get("text") or ""
    process_text(str(chat_id), message, text)
    if message_key:
        mark_processed(message_key)
    log.info("Processed an incoming message.")


def run():
    if not TOKEN:
        raise SystemExit("ERROR: RUBIKA_BOT_TOKEN not found in .env")

    init_db()
    ensure_state_table()
    offset_id = None
    log.info("ROKHPAD Rubika menu bot is running. Stop with Ctrl+C.")

    while True:
        try:
            payload = {"limit": POLL_LIMIT}
            if offset_id:
                payload["offset_id"] = offset_id
            data = api_call("getUpdates", payload)

            for update in data.get("updates") or []:
                process_update(update)

            next_offset_id = data.get("next_offset_id")
            if next_offset_id:
                offset_id = next_offset_id

            if not data.get("updates"):
                time.sleep(1)

        except KeyboardInterrupt:
            log.info("Bot stopped by user.")
            break
        except requests.exceptions.RequestException as exc:
            log.error("Network error (%s). Retrying in %s seconds.", type(exc).__name__, RETRY_DELAY)
            time.sleep(RETRY_DELAY)
        except (ValueError, RuntimeError, TypeError, AttributeError, sqlite3.Error) as exc:
            log.error("%s. Retrying in %s seconds.", str(exc), RETRY_DELAY)
            time.sleep(RETRY_DELAY)


if __name__ == "__main__":
    run()
