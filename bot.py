import time
from io import BytesIO
import requests
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, error as telegram_error
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ApplicationHandlerStop
)

# --- LOGGING ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- FORCE JOIN CONFIG ---
# Replace with real -100... IDs (get via getUpdates)
FORCE_CHANNELS = [
    (-1005747131619, "https://t.me/PANELEMPIRE2"),  # CHANGE ME
    (-1004309254414, "https://t.me/panelempire1")   # CHANGE ME
]

# --- API CONFIG ---
BOT_TOKEN = "9122987405:AAG--x4LDXyC97t7-RmkR6IbuxEOR9BhpEc"
API_URL = "https://vaultxpanel.tech/aadhaar"
API_KEY = "ak_9779b1c243c8cd97eed1fc651b0fca2a"

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}"
user_sessions = {}

# --- TELEGRAM HELPER ---
def tg_post(method: str, payload: dict = None, files: dict = None):
    try:
        if files:
            return requests.post(f"{TG_API}/{method}", data=payload, files=files, timeout=35).json()
        return requests.post(f"{TG_API}/{method}", json=payload, timeout=35).json()
    except Exception as e:
        logger.error(f"TG POST Failed: {e}")
        return {}

def api_post(endpoint: str, payload: dict):
    try:
        return requests.post(
            f"{API_URL}{endpoint}",
            json=payload,
            headers={"Content-Type": "application/json", "X-API-Key": API_KEY},
            timeout=35,
        )
    except Exception as e:
        logger.error(f"API POST Failed: {e}")
        return type("obj", (object,), {"status_code": 500, "json": lambda: {"detail": str(e)}})()

# --- FORCE JOIN LOGIC ---
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    ContextTypes,
    CallbackQueryHandler,
    TypeHandler,
    ApplicationHandlerStop,
)

from telegram.error import TelegramError

logger = logging.getLogger(__name__)


# =====================================
# FORCE JOIN CONFIG
# =====================================

FORCE_CHANNELS = [
    (
        -1005747131619,
        "https://t.me/PANELEMPIRE2",
        "PANELEMPIRE2"
    ),
    (
        -1004309254414,
        "https://t.me/panelempire1",
        "PANELEMPIRE1"
    ),
]


# =====================================
# CHECK MEMBERSHIP
# =====================================

async def check_membership(user_id, context):

    for channel_id, url, name in FORCE_CHANNELS:

        try:
            member = await context.bot.get_chat_member(
                chat_id=channel_id,
                user_id=user_id
            )

            if member.status in (
                "member",
                "administrator",
                "creator"
            ):
                continue

            if (
                member.status == "restricted"
                and member.is_member
            ):
                continue

            return False

        except TelegramError as e:

            logger.error(
                "Membership check failed for %s: %s",
                channel_id,
                e
            )

            return False

    return True


# =====================================
# JOIN BUTTONS
# =====================================

def force_join_keyboard():

    buttons = []

    for channel_id, url, name in FORCE_CHANNELS:

        buttons.append([
            InlineKeyboardButton(
                f"📢 Join {name}",
                url=url
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            "✅ Verify Membership",
            callback_data="check_join"
        )
    ])

    return InlineKeyboardMarkup(buttons)


# =====================================
# FORCE JOIN MESSAGE
# =====================================

async def show_force_join(update, context):

    message = (
        "🔒 *BOT ACCESS LOCKED*\n\n"
        "You must join both channels to use this bot.\n\n"
        "1️⃣ PANELEMPIRE2\n"
        "2️⃣ PANELEMPIRE1\n\n"
        "After joining both channels, "
        "click the Verify Membership button."
    )

    keyboard = force_join_keyboard()

    if update.message:

        await update.message.reply_text(
            message,
            parse_mode="Markdown",
            reply_markup=keyboard
        )

    elif update.callback_query:

        query = update.callback_query

        await query.answer()

        await query.edit_message_text(
            message,
            parse_mode="Markdown",
            reply_markup=keyboard
        )


# =====================================
# FORCE JOIN MIDDLEWARE
# =====================================

async def force_join(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    if not user:
        return

    # Allow verification callback
    if update.callback_query:

        if update.callback_query.data == "check_join":
            return

    # Check both channel memberships
    is_member = await check_membership(
        user.id,
        context
    )

    if is_member:
        return

    await show_force_join(update, context)

    raise ApplicationHandlerStop


# =====================================
# VERIFY MEMBERSHIP
# =====================================

async def verify_join(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    is_member = await check_membership(
        user_id,
        context
    )

    if is_member:

        await query.edit_message_text(
            "✅ *Verification Successful!*\n\n"
            "You have joined both channels.\n\n"
            "Send /start to continue.",
            parse_mode="Markdown"
        )

    else:

        await query.answer(
            "❌ Join both channels first!",
            show_alert=True
        )


# =====================================
# REGISTER HANDLERS
# =====================================

def register_force_join(app):

    # Must run before all other handlers
    app.add_handler(
        TypeHandler(Update, force_join),
        group=-1
    )

    # Verify membership button
    app.add_handler(
        CallbackQueryHandler(
            verify_join,
            pattern="^check_join$"
        ),
        group=0
    )
# --- MAIN MENU ---
def main_menu():
    return InlineKeyboardMarkup([
        [{"text": "📥 Download Aadhaar PDF", "callback_data": "start_dl"}],
        [
            {"text": "❓ Help", "callback_data": "help"},
            {"text": "ℹ️ About", "callback_data": "about"},
        ],
    ])

def cancel_kb():
    return InlineKeyboardMarkup([[{"text": "❌ Cancel", "callback_data": "cancel"}]])

# --- HANDLE CALLBACKS ---
async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    chat_id = query.message.chat_id
    msg_id = query.message.message_id
    data = query.data

    await query.answer()

    if data == "start_dl":
        user_sessions[user_id] = {"step": "mobile"}
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text="📱 *Step 1/3 — Mobile Number*\n\nEnter the target's 10-digit mobile number:",
            parse_mode="Markdown",
            reply_markup=cancel_kb()
        )

    elif data == "help":
        kb = InlineKeyboardMarkup([[{"text": "⬅️ Back", "callback_data": "menu"}]])
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text=(
                "❓ *How to Use*\n\n"
                "1. Click *Download Aadhaar PDF*\n"
                "2. Enter 10-digit mobile number\n"
                "3. Enter Phase 1 OTP (EID OTP)\n"
                "4. Enter Phase 2 OTP (Download OTP)\n\n"
                "📄 The unlocked PDF will be sent here!"
            ),
            parse_mode="Markdown",
            reply_markup=kb
        )

    elif data == "about":
        kb = InlineKeyboardMarkup([[{"text": "⬅️ Back", "callback_data": "menu"}]])
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text="ℹ️ *Aadhaar PDF Downloader v2.0*\n⚡ Fast & Secure",
            parse_mode="Markdown",
            reply_markup=kb
        )

    elif data == "menu":
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text="🔐 *Main Menu*\nChoose an option below:",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )

    elif data == "cancel":
        user_sessions.pop(user_id, None)
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=msg_id,
            text="❌ *Process Cancelled.*\nSend /start to restart.",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )

# --- HANDLE MESSAGES ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    chat_id = message.chat_id
    user_id = message.from_user.id
    text = (message.text or "").strip()

    if text == "/start":
        user_sessions.pop(user_id, None)
        await message.reply_text(
            "🔐 *Aadhaar PDF Downloader v2.0*\n\n"
            "Click below to begin:",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )
        return

    if text == "/cancel":
        user_sessions.pop(user_id, None)
        await message.reply_text(
            "❌ *Process Cancelled.*\nSend /start to restart.",
            parse_mode="Markdown"
        )
        return

    session = user_sessions.get(user_id)
    if not session:
        await message.reply_text("Send /start to begin.", reply_markup=main_menu())
        return

    step = session["step"]

    if step == "mobile":
        if not text.isdigit() or len(text) != 10:
            await message.reply_text("❌ Enter a valid 10-digit mobile number.", reply_markup=cancel_kb())
            return
        await message.reply_text("⏳ *Initializing Phase 1...*", parse_mode="Markdown")
        try:
            r = api_post("/api/v1/init-phase1", {"mobile_number": text}).json()
        except Exception as e:
            await message.reply_text(f"❌ Request failed: {e}", reply_markup=main_menu())
            return
        if "process_id" not in r:
            await message.reply_text(f"❌ Error: {r.get('detail', r)}", reply_markup=cancel_kb())
            return
        session["mobile"] = text
        session["process_id"] = r["process_id"]
        session["step"] = "otp1"
        await message.reply_text(
            "✅ *EID OTP Sent!*\n\n🔑 *Step 2/3 — Enter Phase 1 OTP:*",
            parse_mode="Markdown",
            reply_markup=cancel_kb()
        )

    elif step == "otp1":
        if not text.isdigit() or len(text) < 4:
            await message.reply_text("❌ Enter a valid OTP.", reply_markup=cancel_kb())
            return
        await message.reply_text("⏳ *Verifying OTP 1...*", parse_mode="Markdown")
        try:
            r = api_post("/api/v1/verify-phase1", {"process_id": session["process_id"], "otp1": text}).json()
        except Exception as e:
            await message.reply_text(f"❌ Request failed: {e}", reply_markup=main_menu())
            return
        if "original_name" not in r:
            await message.reply_text(f"❌ Verification failed: {r.get('detail', r)}", reply_markup=cancel_kb())
            return
        session["name"] = r["original_name"]
        session["eid"] = r["eid_number"]
        session["step"] = "otp2"
        await message.reply_text(
            f"✅ *Target Acquired*\n"
            f"👤 *Name:* `{session['name']}`\n"
            f"🆔 *EID:* `{session['eid']}`\n\n"
            f"🔑 *Step 3/3 — Enter Download OTP (Phase 2):*",
            parse_mode="Markdown",
            reply_markup=cancel_kb()
        )

    elif step == "otp2":
        if not text.isdigit() or len(text) < 4:
            await message.reply_text("❌ Enter a valid OTP.", reply_markup=cancel_kb())
            return
        await message.reply_text("⏳ *Downloading PDF...*", parse_mode="Markdown")
        try:
            resp = api_post("/api/v1/verify-phase2", {"process_id": session["process_id"], "otp2": text})
            if resp.status_code == 200:
                safe_name = "".join(c for c in session["name"] if c.isalnum()) or "User"
                pdf_name = f"{safe_name}_Aadhaar.pdf"
                pdf_buf = BytesIO(resp.content)
                pdf_buf.name = pdf_name
                await context.bot.send_document(
                    chat_id=chat_id,
                    document=pdf_buf,
                    caption=(
                        f"✅ *Aadhaar PDF Downloaded*\n"
                        f"👤 *Name:* `{session['name']}`\n"
                        f"🆔 *EID:* `{session['eid']}`\n"
                        f"📱 *Mobile:* `{session['mobile']}`"
                    ),
                    parse_mode="Markdown"
                )
                user_sessions.pop(user_id, None)
            else:
                detail = resp.json().get("detail", resp.text)
                await message.reply_text(f"❌ Download failed: {detail}", reply_markup=cancel_kb())
        except Exception as e:
            await message.reply_text(f"❌ Request failed: {e}", reply_markup=main_menu())

# --- MAIN APPLICATION ---
# --- MAIN APPLICATION ---

if __name__ == "__main__":

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Force Join: Check every incoming update FIRST
    app.add_handler(
        TypeHandler(Update, force_join),
        group=-1
    )

    # Membership verification
    app.add_handler(
        CallbackQueryHandler(
            verify_join,
            pattern="^check_join$"
        )
    )

    # Other callbacks
    app.add_handler(
        CallbackQueryHandler(handle_callback)
    )

    # Commands and messages
    app.add_handler(
        MessageHandler(
            filters.TEXT,
            handle_message
        )
    )

    logger.info("🔥 Bot is running...")

    app.run_polling(drop_pending_updates=True)
