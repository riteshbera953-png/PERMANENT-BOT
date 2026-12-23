import time
from io import BytesIO
import requests

BOT_TOKEN = "9122987405:AAG--x4LDXyC97t7-RmkR6IbuxEOR9BhpEc"
API_URL   = "https://vaultxpanel.tech/aadhaar"
API_KEY   = "ak_9779b1c243c8cd97eed1fc651b0fca2a"

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}"
user_sessions = {}

# Force join channels
FORCE_CHANNELS = [
    {"chat_id": "@PANELEMPIRE2", "name": "PANELEMPIRE2", "url": "https://t.me/PANELEMPIRE2"},
    {"chat_id": "@panelempire1", "name": "panelempire1", "url": "https://t.me/panelempire1"},
]


def tg_post(method: str, payload: dict = None, files: dict = None):
    try:
        if files:
            return requests.post(f"{TG_API}/{method}", data=payload, files=files, timeout=35).json()
        return requests.post(f"{TG_API}/{method}", json=payload, timeout=35).json()
    except Exception:
        return {}


def api_post(endpoint: str, payload: dict):
    return requests.post(
        f"{API_URL}{endpoint}",
        json=payload,
        headers={"Content-Type": "application/json", "X-API-Key": API_KEY},
        timeout=35,
    )


def is_user_joined(user_id: int) -> bool:
    """Check if user has joined all force channels."""
    for ch in FORCE_CHANNELS:
        try:
            r = requests.get(
                f"{TG_API}/getChatMember",
                params={"chat_id": ch["chat_id"], "user_id": user_id},
                timeout=15,
            ).json()
            status = r.get("result", {}).get("status", "")
            if status not in ("member", "administrator", "creator"):
                return False
        except Exception:
            return False
    return True


def force_join_kb():
    rows = []
    for ch in FORCE_CHANNELS:
        rows.append([{"text": f"📢 Join {ch['name']}", "url": ch["url"]}])
    rows.append([{"text": "✅ Joined — Verify", "callback_data": "verify_join"}])
    return {"inline_keyboard": rows}


def force_join_text():
    return (
        "🔒 *Force Join Required*\n\n"
        "Bot use karne ke liye pehle neeche diye gaye channels join karein:\n\n"
        "1️⃣ PANELEMPIRE2\n"
        "2️⃣ jalimjoker420\n\n"
        "Join karne ke baad *✅ Joined — Verify* par click karein."
    )


def send_force_join(chat_id: int):
    tg_post("sendMessage", {
        "chat_id": chat_id,
        "text": force_join_text(),
        "parse_mode": "Markdown",
        "reply_markup": force_join_kb(),
    })


def main_menu():
    return {
        "inline_keyboard": [
            [{"text": "📥 Download Aadhaar PDF", "callback_data": "start_dl"}],
            [
                {"text": "❓ Help", "callback_data": "help"},
                {"text": "ℹ️ About", "callback_data": "about"},
            ],
        ]
    }


def cancel_kb():
    return {"inline_keyboard": [[{"text": "❌ Cancel", "callback_data": "cancel"}]]}


def handle_callback(cb: dict):
    cb_id = cb.get("id")
    user_id = cb.get("from", {}).get("id")
    msg = cb.get("message", {})
    chat_id = msg.get("chat", {}).get("id")
    msg_id = msg.get("message_id")
    data = cb.get("data", "")

    tg_post("answerCallbackQuery", {"callback_query_id": cb_id})

    # Force join verify
    if data == "verify_join":
        if is_user_joined(user_id):
            tg_post("editMessageText", {
                "chat_id": chat_id,
                "message_id": msg_id,
                "text": (
                    "✅ *Verification Successful!*\n\n"
                    "🔐 *Aadhaar PDF Downloader v2.0*\n\n"
                    "Neeche diye gaye button se shuru karein:"
                ),
                "parse_mode": "Markdown",
                "reply_markup": main_menu(),
            })
        else:
            tg_post("editMessageText", {
                "chat_id": chat_id,
                "message_id": msg_id,
                "text": (
                    "❌ *Aapne abhi tak dono channels join nahi kiya!*\n\n"
                    "Pehle neeche diye gaye channels join karein, phir verify karein."
                ),
                "parse_mode": "Markdown",
                "reply_markup": force_join_kb(),
            })
        return

    # Block other actions if not joined
    if not is_user_joined(user_id):
        tg_post("editMessageText", {
            "chat_id": chat_id,
            "message_id": msg_id,
            "text": force_join_text(),
            "parse_mode": "Markdown",
            "reply_markup": force_join_kb(),
        })
        return

    if data == "start_dl":
        user_sessions[user_id] = {"step": "mobile"}
        tg_post("editMessageText", {
            "chat_id": chat_id,
            "message_id": msg_id,
            "text": (
                "📱 *Step 1/3 — Mobile Number*\n\n"
                "Target ka *10-digit Mobile Number* bhejein:"
            ),
            "parse_mode": "Markdown",
            "reply_markup": cancel_kb(),
        })
    elif data == "help":
        tg_post("editMessageText", {
            "chat_id": chat_id,
            "message_id": msg_id,
            "text": (
                "❓ *How to Use*\n\n"
                "1️⃣ *Download Aadhaar PDF* par click karein\n"
                "2️⃣ *10-digit Mobile Number* bhejein\n"
                "3️⃣ *Phase 1 OTP* (EID OTP) enter karein\n"
                "4️⃣ *Phase 2 OTP* (Download OTP) enter karein\n\n"
                "📄 Unlocked Aadhaar PDF aapko yahin mil jayegi!"
            ),
            "parse_mode": "Markdown",
            "reply_markup": {"inline_keyboard": [[{"text": "⬅️ Back", "callback_data": "menu"}]]},
        })
    elif data == "about":
        tg_post("editMessageText", {
            "chat_id": chat_id,
            "message_id": msg_id,
            "text": (
                "ℹ️ *About Bot*\n\n"
                "🔐 *Aadhaar PDF Downloader v2.0*\n"
                "⚡ Fast, Secure & Unlocked PDF"
            ),
            "parse_mode": "Markdown",
            "reply_markup": {"inline_keyboard": [[{"text": "⬅️ Back", "callback_data": "menu"}]]},
        })
    elif data == "menu":
        tg_post("editMessageText", {
            "chat_id": chat_id,
            "message_id": msg_id,
            "text": (
                "🔐 *Aadhaar PDF Downloader v2.0*\n\n"
                "Neeche diye gaye button se shuru karein:"
            ),
            "parse_mode": "Markdown",
            "reply_markup": main_menu(),
        })
    elif data == "cancel":
        user_sessions.pop(user_id, None)
        tg_post("editMessageText", {
            "chat_id": chat_id,
            "message_id": msg_id,
            "text": "❌ *Process Cancelled.*\n\nDobara shuru karne ke liye neeche click karein:",
            "parse_mode": "Markdown",
            "reply_markup": main_menu(),
        })


def handle_message(msg: dict):
    chat_id = msg.get("chat", {}).get("id")
    user_id = msg.get("from", {}).get("id")
    text = (msg.get("text") or "").strip()

    if not text:
        return

    if text.startswith("/start"):
        user_sessions.pop(user_id, None)
        if not is_user_joined(user_id):
            send_force_join(chat_id)
            return
        tg_post("sendMessage", {
            "chat_id": chat_id,
            "text": (
                "🔐 *Aadhaar PDF Downloader v2.0*\n\n"
                "Neeche diye gaye button se shuru karein:"
            ),
            "parse_mode": "Markdown",
            "reply_markup": main_menu(),
        })
        return

    if text.startswith("/cancel"):
        user_sessions.pop(user_id, None)
        tg_post("sendMessage", {
            "chat_id": chat_id,
            "text": "❌ *Process Cancelled.*\nDobara shuru karne ke liye /start bhejein.",
            "parse_mode": "Markdown",
        })
        return

    sess = user_sessions.get(user_id)
    if not sess:
        if not is_user_joined(user_id):
            send_force_join(chat_id)
            return
        tg_post("sendMessage", {
            "chat_id": chat_id,
            "text": "Shuru karne ke liye /start bhejein.",
            "reply_markup": main_menu(),
        })
        return

    # Block session steps if user left channels
    if not is_user_joined(user_id):
        send_force_join(chat_id)
        return

    step = sess.get("step")

    if step == "mobile":
        if not text.isdigit() or len(text) < 10:
            tg_post("sendMessage", {"chat_id": chat_id, "text": "❌ Valid 10-digit mobile number bhejein.", "reply_markup": cancel_kb()})
            return
        tg_post("sendMessage", {"chat_id": chat_id, "text": "⏳ *Phase 1 initialize ho raha hai...*", "parse_mode": "Markdown"})
        try:
            r = api_post("/api/v1/init-phase1", {"mobile_number": text}).json()
        except Exception as e:
            tg_post("sendMessage", {"chat_id": chat_id, "text": f"❌ Request failed: {e}", "reply_markup": main_menu()})
            return
        if "process_id" not in r:
            tg_post("sendMessage", {"chat_id": chat_id, "text": f"❌ Error: {r.get('detail', r)}", "reply_markup": cancel_kb()})
            return
        sess["mobile"] = text
        sess["process_id"] = r["process_id"]
        sess["step"] = "otp1"
        tg_post("sendMessage", {
            "chat_id": chat_id,
            "text": "✅ *EID OTP Sent!*\n\n🔑 *Step 2/3 — Phase 1 OTP* bhejein:",
            "parse_mode": "Markdown",
            "reply_markup": cancel_kb(),
        })

    elif step == "otp1":
        if not text.isdigit() or len(text) < 4:
            tg_post("sendMessage", {"chat_id": chat_id, "text": "❌ Valid OTP bhejein.", "reply_markup": cancel_kb()})
            return
        tg_post("sendMessage", {"chat_id": chat_id, "text": "⏳ *OTP 1 verify ho raha hai...*", "parse_mode": "Markdown"})
        try:
            r = api_post("/api/v1/verify-phase1", {"process_id": sess["process_id"], "otp1": text}).json()
        except Exception as e:
            tg_post("sendMessage", {"chat_id": chat_id, "text": f"❌ Request failed: {e}", "reply_markup": main_menu()})
            return
        if "original_name" not in r:
            tg_post("sendMessage", {"chat_id": chat_id, "text": f"❌ Verification failed: {r.get('detail', r)}", "reply_markup": cancel_kb()})
            return
        sess["name"] = r["original_name"]
        sess["eid"] = r["eid_number"]
        sess["step"] = "otp2"
        tg_post("sendMessage", {
            "chat_id": chat_id,
            "text": (
                f"✅ *Target Acquired*\n"
                f"👤 *Name:* `{sess['name']}`\n"
                f"🆔 *EID:* `{sess['eid']}`\n\n"
                f"🔑 *Step 3/3 — Download OTP (Phase 2)* bhejein:"
            ),
            "parse_mode": "Markdown",
            "reply_markup": cancel_kb(),
        })

    elif step == "otp2":
        if not text.isdigit() or len(text) < 4:
            tg_post("sendMessage", {"chat_id": chat_id, "text": "❌ Valid OTP bhejein.", "reply_markup": cancel_kb()})
            return
        tg_post("sendMessage", {"chat_id": chat_id, "text": "⏳ *PDF download ho rahi hai...*", "parse_mode": "Markdown"})
        try:
            resp = api_post("/api/v1/verify-phase2", {"process_id": sess["process_id"], "otp2": text})
            if resp.status_code == 200:
                safe_name = "".join(c for c in sess["name"] if c.isalnum())
                pdf_name = f"{safe_name}_Aadhaar.pdf"
                pdf_buf = BytesIO(resp.content)
                pdf_buf.name = pdf_name
                tg_post(
                    "sendDocument",
                    payload={
                        "chat_id": chat_id,
                        "caption": (
                            f"✅ *Aadhaar PDF Downloaded*\n"
                            f"👤 *Name:* `{sess['name']}`\n"
                            f"🆔 *EID:* `{sess['eid']}`\n"
                            f"📱 *Mobile:* `{sess['mobile']}`"
                        ),
                        "parse_mode": "Markdown",
                    },
                    files={"document": (pdf_name, pdf_buf, "application/pdf")},
                )
                user_sessions.pop(user_id, None)
            else:
                detail = resp.json().get("detail", resp.text)
                tg_post("sendMessage", {"chat_id": chat_id, "text": f"❌ Download failed: {detail}", "reply_markup": cancel_kb()})
        except Exception as e:
            tg_post("sendMessage", {"chat_id": chat_id, "text": f"❌ Request failed: {e}", "reply_markup": main_menu()})


def main():
    offset = 0
    while True:
        try:
            res = requests.get(f"{TG_API}/getUpdates", params={"offset": offset, "timeout": 30}, timeout=35).json()
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                if "message" in upd:
                    handle_message(upd["message"])
                elif "callback_query" in upd:
                    handle_callback(upd["callback_query"])
        except Exception:
            time.sleep(3)


if __name__ == "__main__":
    main()
