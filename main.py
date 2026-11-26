import os
import re
import time
import smtplib
from datetime import datetime, timezone
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import httpx
from fastapi import FastAPI, Request, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

try:
    import anthropic
except Exception:
    anthropic = None

try:
    from google import genai
except Exception:
    genai = None


APP_VERSION = "v7.3-n8n-webhook"
STARTED_AT = datetime.now(timezone.utc)

# ================= متغيرات البيئة =================
MY_PHONE = re.sub(r"\D+", "", os.getenv("MY_PHONE", ""))
GREEN_ID = os.getenv("GREEN_ID", "").strip()
GREEN_TOKEN = os.getenv("GREEN_TOKEN", "").strip()
GREEN_API_URL = os.getenv("GREEN_API_URL", "https://api.green-api.com").rstrip("/")

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "").strip()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5").strip()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GITHUB_REPO = os.getenv("GITHUB_REPO", "alialhmeed1234-sudo/skills").strip()

BREVO_API_KEY = os.getenv("BREVO_API_KEY", "").strip()
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL", "").strip()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "").strip()
SMTP_PASS = os.getenv("SMTP_PASS", "").strip()
SENDER_NAME = os.getenv("SENDER_NAME", "المكتب التنفيذي").strip()
OWNER_EMAIL = os.getenv("OWNER_EMAIL", "").strip()

DASHBOARD_KEY = os.getenv("DASHBOARD_KEY", "").strip()

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


# ================= العملاء =================
claude_client = None
if anthropic and ANTHROPIC_API_KEY:
    try:
        claude_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    except Exception:
        claude_client = None

gemini_client = None
if genai and GEMINI_API_KEY:
    try:
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception:
        gemini_client = None


# ================= الحالة والذاكرة =================
STATE = {
    "messages_processed": 0,
    "emails_sent": 0,
    "github_issues": 0,
    "client_replies": 0,
    "n8n_forwarded": 0,
    "last_engine": "none",
    "activity": [],  # آخر 50 عملية
}

PENDING_CONFIRMATIONS = {}  # key -> {"expires": float, "action": dict}
SEEN_WEBHOOK_IDS = {}       # id -> timestamp


def log_activity(persona: str, source: str, summary: str, status: str = "تم"):
    STATE["activity"].insert(0, {
        "time": datetime.now(timezone.utc).strftime("UTC %H:%M %Y-%m-%d"),
        "persona": persona,
        "source": source,
        "summary": (summary or "")[:140],
        "status": status,
    })
    STATE["activity"] = STATE["activity"][:50]


def cleanup_temp_state():
    now = time.time()
    expired_keys = [k for k, v in PENDING_CONFIRMATIONS.items() if v.get("expires", 0) < now]
    for k in expired_keys:
        PENDING_CONFIRMATIONS.pop(k, None)

    old_ids = [k for k, ts in SEEN_WEBHOOK_IDS.items() if now - ts > 600]
    for k in old_ids:
        SEEN_WEBHOOK_IDS.pop(k, None)


def normalize_phone(raw: str) -> str:
    if not raw:
        return ""
    base = raw.split("@")[0]
    return re.sub(r"\D+", "", base)


def is_owner_chat(sender_phone: str, chat_id: str) -> bool:
    if not MY_PHONE:
        return True
    s_norm = normalize_phone(sender_phone)
    c_norm = normalize_phone(chat_id)
    return MY_PHONE in (s_norm, c_norm)


# ================= الذكاء الاصطناعي =================
PERSONAS = {
    "نوفا": (
        "أنتِ (نوفا)، مديرة الأعمال والتواصل والبريد الإلكتروني في مكتب تنفيذي احترافي. "
        "تتحدثين بالعربية بوضوح وإيجاز وعمليّة، وتساعدين في الصياغة، الخطط، الحملات، وإدارة البريد الإلكتروني."
    ),
    "عبدالعزيز": (
        "أنت (عبدالعزيز)، مطوّر برمجيات ومهندس أتمتة ومهام GitHub في مكتب تنفيذي احترافي. "
        "تتحدث بالعربية بوضوح ودقة تقنية، وتساعد في المهام البرمجية، التنظيم التقني، وفتح مهام GitHub."
    ),
}


def extract_claude_text(resp) -> str:
    if resp is None:
        return ""
    content = getattr(resp, "content", None)
    if not content:
        return ""
    parts = []
    for block in content:
        text = getattr(block, "text", None)
        if isinstance(text, str) and text.strip():
            parts.append(text.strip())
        elif isinstance(block, dict) and isinstance(block.get("text"), str) and block["text"].strip():
            parts.append(block["text"].strip())
    return "\n".join(parts).strip()


def extract_gemini_text(resp) -> str:
    if resp is None:
        return ""
    text = getattr(resp, "text", None)
    if isinstance(text, str) and text.strip():
        return text.strip()
    return ""


def ask_ai(persona: str, user_prompt: str) -> str:
    system_msg = PERSONAS.get(persona, PERSONAS["نوفا"])

    if claude_client:
        try:
            resp = claude_client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=700,
                system=system_msg,
                messages=[{"role": "user", "content": user_prompt}],
            )
            txt = extract_claude_text(resp)
            if txt:
                STATE["last_engine"] = "anthropic"
                return txt
        except Exception as e:
            print(f"claude failed: {type(e).__name__}: {e}")

    if gemini_client:
        try:
            resp = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=f"{system_msg}\n\nالمطلوب:\n{user_prompt}",
            )
            txt = extract_gemini_text(resp)
            if txt:
                STATE["last_engine"] = "gemini"
                return txt
        except Exception as e:
            print(f"gemini failed: {type(e).__name__}: {e}")

    return "عذراً، واجهت ضغطاً تقنياً مؤقتاً. جرّب بعد قليل."


# ================= الإجراءات الفعلية =================
def execute_send_email(to_addr: str, subject: str, body: str):
    to_addr = (to_addr or "").strip()
    if not EMAIL_RE.match(to_addr):
        return False, "عنوان المستلم غير صالح."

    clean_subject = re.sub(r"[\r\n]+", " ", subject or "")[:200] or "رسالة من المكتب التنفيذي"
    clean_body = (body or "")[:8000]
    from_email = (BREVO_SENDER_EMAIL or SMTP_USER or OWNER_EMAIL or "").strip()

    if BREVO_API_KEY:
        if not from_email or not EMAIL_RE.match(from_email):
            return False, "أضف BREVO_SENDER_EMAIL أو SMTP_USER ببريد مرسل صالح."
        try:
            r = httpx.post(
                "https://api.brevo.com/v3/smtp/email",
                headers={
                    "api-key": BREVO_API_KEY,
                    "accept": "application/json",
                    "content-type": "application/json",
                },
                json={
                    "sender": {"name": SENDER_NAME, "email": from_email},
                    "to": [{"email": to_addr}],
                    "subject": clean_subject,
                    "textContent": clean_body,
                },
                timeout=20,
            )
            if r.status_code in (200, 201, 202):
                STATE["emails_sent"] += 1
                return True, f"تم إرسال الإيميل إلى {to_addr}"
            return False, f"خطأ Brevo API ({r.status_code}): {r.text[:180]}"
        except Exception as e:
            return False, f"تعذر الاتصال بـ Brevo API ({type(e).__name__}: {e})"

    if not (SMTP_USER and SMTP_PASS):
        return False, "بيانات BREVO_API_KEY أو SMTP_USER و SMTP_PASS غير مضافة."
    try:
        msg = MIMEMultipart()
        msg["From"] = f"{SENDER_NAME} <{SMTP_USER}>"
        msg["To"] = to_addr
        msg["Subject"] = clean_subject
        msg.attach(MIMEText(clean_body, "plain", "utf-8"))
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
        STATE["emails_sent"] += 1
        return True, f"تم إرسال الإيميل إلى {to_addr}"
    except Exception as e:
        return False, f"تعذر إرسال الإيميل ({type(e).__name__}: {e})"


def execute_create_github_issue(title: str, body: str = ""):
    if not (GITHUB_TOKEN and GITHUB_REPO):
        return False, "بيانات GITHUB_TOKEN أو GITHUB_REPO غير مكتملة."
    clean_title = (title or "مهمة جديدة من بوت واتساب").strip()[:160]
    clean_body = (body or "تم إنشاء المهمة تلقائياً عبر عبدالعزيز في بوت واتساب.").strip()[:4000]
    url = f"https://api.github.com/repos/{GITHUB_REPO}/issues"
    try:
        r = httpx.post(
            url,
            headers={
                "Authorization": f"Bearer {GITHUB_TOKEN}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            json={"title": clean_title, "body": clean_body},
            timeout=20,
        )
        if r.status_code in (200, 201):
            issue_url = r.json().get("html_url", "")
            STATE["github_issues"] += 1
            return True, f"تم فتح المهمة: {issue_url}"
        return False, f"تعذر فتح المهمة في GitHub ({r.status_code})."
    except Exception as e:
        return False, f"خطأ أثناء الاتصال بـ GitHub ({type(e).__name__})."


def parse_email_command(text: str):
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    if not email_match:
        return None
    to_addr = email_match.group(0).strip()

    subj_match = re.search(r'(?:بعنوان|موضوع(?:ه|ها)?)\s*[:："]?\s*([^"\n]+)', text)
    subject = subj_match.group(1).strip() if subj_match else "رسالة من نوفا"
    subject = re.split(r"\s+(?:ونص(?:ه|ها)?|المحتوى|الرسالة)\s*[:：\"]?", subject)[0].strip(' "\'')

    body_match = re.search(r'(?:ونص(?:ه|ها)?|المحتوى|الرسالة)\s*[:："]?\s*(.+)$', text, re.DOTALL)
    body = body_match.group(1).strip(' "\'') if body_match else f"رسالة مرسلة عبر نوفا إلى {to_addr}."

    return {"to": to_addr, "subject": subject or "رسالة من نوفا", "body": body or "رسالة من نوفا."}


def parse_github_issue_command(text: str):
    triggers = ("مهمة", "issue", "إشيو", "تاسك", "task", "تذكرة")
    if not any(t in text.lower() for t in triggers):
        return None

    title = text
    title = re.sub(r"^(?:عبدالعزيز|عزيز)\s*[:：\-،]?\s*", "", title).strip()
    title = re.sub(r"^(?:افتح|أنشئ|انشئ|سجل|أضف|اضف)\s+(?:لي\s+)?(?:مهمة|تاسك|تذكرة|issue)\s*(?:في\s*github\s*)?(?:بعنوان|عن|لـ|لتطوير|بخصوص)?\s*[:：\-]?\s*", "", title, flags=re.IGNORECASE).strip()
    return {"title": title or text.strip(), "body": f"الأمر الأصلي عبر واتساب:\n{text.strip()}"}


# ================= إرسال واتساب عبر Green-API =================
def send_whatsapp_message(chat_id: str, message: str):
    if not (GREEN_ID and GREEN_TOKEN and chat_id):
        return False
    url = f"{GREEN_API_URL}/waInstance{GREEN_ID}/sendMessage/{GREEN_TOKEN}"
    try:
        r = httpx.post(url, json={"chatId": chat_id, "message": message}, timeout=20)
        return r.status_code in (200, 201)
    except Exception:
        return False


# ================= تمرير الرسائل إلى n8n Webhook =================
def forward_to_n8n_webhook(chat_id: str, sender_phone: str, text: str, role: str, message_id: str = ""):
    if not N8N_WEBHOOK_URL:
        return False
    payload = {
        "channel": "whatsapp",
        "role": role,
        "chat_id": chat_id,
        "sender_phone": normalize_phone(sender_phone or chat_id),
        "message": text,
        "message_id": message_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    try:
        r = httpx.post(N8N_WEBHOOK_URL, json=payload, timeout=15)
        if r.status_code in (200, 201, 202):
            STATE["n8n_forwarded"] += 1
            return True
        print(f"n8n webhook status {r.status_code}: {r.text[:180]}")
        return False
    except Exception as e:
        print(f"n8n webhook error ({type(e).__name__}): {e}")
        return False


# ================= معالجة الرسائل =================
def handle_owner_message(chat_id: str, text: str) -> str:
    clean = (text or "").strip()
    pending_key = f"owner:{chat_id}"

    if pending_key in PENDING_CONFIRMATIONS:
        item = PENDING_CONFIRMATIONS[pending_key]
        if time.time() > item["expires"]:
            PENDING_CONFIRMATIONS.pop(pending_key, None)
        else:
            lowered = clean.lower()
            if lowered in ("نعم", "اي", "ايه", "أكيد", "اكيد", "تم", "yes", "y", "ok", "موافق"):
                PENDING_CONFIRMATIONS.pop(pending_key, None)
                act = item["action"]
                if act.get("type") == "send_email":
                    ok, msg = execute_send_email(act["to"], act["subject"], act["body"])
                    log_activity("نوفا", "owner", f"إرسال إيميل إلى {act['to']}", "تم" if ok else "فشل")
                    return f"نوفا:\n{'✅' if ok else '⚠️'} {msg}"
            elif lowered in ("لا", "الغ", "إلغاء", "الغاء", "no", "n", "cancel"):
                PENDING_CONFIRMATIONS.pop(pending_key, None)
                log_activity("نوفا", "owner", "إلغاء إرسال الإيميل", "ملغي")
                return "نوفا:\nتم إلغاء إرسال الإيميل."

    lower_clean = clean.lower()
    is_abdulaziz = (
        clean.startswith(("عبدالعزيز", "عزيز"))
        or any(k in lower_clean for k in ("github", "مهمة", "issue", "كود", "برمجة", "repo", "تاسك"))
    )

    if is_abdulaziz:
        issue_cmd = parse_github_issue_command(clean)
        if issue_cmd and any(v in lower_clean for v in ("افتح", "أنشئ", "انشئ", "سجل", "أضف", "اضف", "create", "open")):
            ok, msg = execute_create_github_issue(issue_cmd["title"], issue_cmd["body"])
            log_activity("عبدالعزيز", "owner", issue_cmd["title"], "تم" if ok else "فشل")
            return f"عبدالعزيز:\n{'✅' if ok else '⚠️'} {msg}"

        reply = ask_ai("عبدالعزيز", clean)
        log_activity("عبدالعزيز", "owner", clean, "تم")
        return f"عبدالعزيز:\n{reply}"

    email_cmd = parse_email_command(clean)
    if email_cmd and any(k in clean for k in ("إيميل", "ايميل", "بريد", "أرسل", "ارسل", "راسل")):
        if OWNER_EMAIL and email_cmd["to"].lower() == OWNER_EMAIL.lower():
            ok, msg = execute_send_email(email_cmd["to"], email_cmd["subject"], email_cmd["body"])
            log_activity("نوفا", "owner", f"إيميل إلى {email_cmd['to']}", "تم" if ok else "فشل")
            return f"نوفا:\n{'✅' if ok else '⚠️'} {msg}"

        PENDING_CONFIRMATIONS[pending_key] = {
            "expires": time.time() + 600,
            "action": {"type": "send_email", **email_cmd},
        }
        log_activity("نوفا", "owner", f"طلب تأكيد إيميل إلى {email_cmd['to']}", "بانتظار التأكيد")
        return (
            "نوفا:\n"
            "تمام أستاذ علي، جهزت الإيميل:\n\n"
            f"✉️ جاهز للإرسال إلى {email_cmd['to']}\n"
            f"العنوان: {email_cmd['subject']}\n"
            "اكتب «نعم» للإرسال أو «لا» للإلغاء (صالح 10 دقائق)."
        )

    reply = ask_ai("نوفا", clean)
    log_activity("نوفا", "owner", clean, "تم")
    return f"نوفا:\n{reply}"


def handle_client_message(chat_id: str, text: str) -> str:
    clean = (text or "").strip()
    reply = ask_ai(
        "نوفا",
        f"ردّ باحترافية ولطف على رسالة عميل عبر واتساب باللغة المناسبة لرسالته:\n{clean}",
    )
    STATE["client_replies"] += 1
    log_activity("نوفا", "client", clean, "تم")
    return reply


# ================= تطبيق FastAPI =================
app = FastAPI(title="Executive WhatsApp Bot", version=APP_VERSION)


@app.get("/health")
async def health():
    uptime_sec = int((datetime.now(timezone.utc) - STARTED_AT).total_seconds())
    return {
        "status": "ok",
        "version": APP_VERSION,
        "uptime_seconds": uptime_sec,
        "last_engine": STATE["last_engine"],
        "n8n_webhook_configured": bool(N8N_WEBHOOK_URL),
        "brevo_configured": bool(BREVO_API_KEY),
        "claude_configured": bool(claude_client),
        "gemini_configured": bool(gemini_client),
    }


@app.post("/webhook")
async def webhook(request: Request):
    cleanup_temp_state()
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse({"status": "ignored", "reason": "invalid_json"}, status_code=200)

    if not isinstance(payload, dict):
        return JSONResponse({"status": "ignored"}, status_code=200)

    webhook_type = payload.get("typeWebhook", "")
    if webhook_type and webhook_type not in ("incomingMessageReceived", "outgoingMessageReceived"):
        return JSONResponse({"status": "ignored", "type": webhook_type}, status_code=200)

    id_msg = str(payload.get("idMessage") or "").strip()
    if id_msg:
        if id_msg in SEEN_WEBHOOK_IDS:
            return JSONResponse({"status": "duplicate"}, status_code=200)
        SEEN_WEBHOOK_IDS[id_msg] = time.time()

    sender_data = payload.get("senderData") or {}
    chat_id = str(sender_data.get("chatId") or "").strip()
    sender_phone = str(sender_data.get("sender") or "").strip()

    if not chat_id or chat_id.endswith("@g.us") or chat_id == "status@broadcast":
        return JSONResponse({"status": "ignored", "reason": "group_or_status"}, status_code=200)

    msg_data = payload.get("messageData") or {}
    msg_type = msg_data.get("typeMessage", "")

    text = ""
    if msg_type == "textMessage":
        text = ((msg_data.get("textMessageData") or {}).get("textMessage") or "").strip()
    elif msg_type == "extendedTextMessage":
        text = ((msg_data.get("extendedTextMessageData") or {}).get("text") or "").strip()

    if not text:
        return JSONResponse({"status": "ignored", "reason": "non_text_or_empty"}, status_code=200)

    if text.startswith(("نوفا:\n", "عبدالعزيز:\n", "✅", "⚠️")):
        return JSONResponse({"status": "ignored", "reason": "bot_echo"}, status_code=200)

    STATE["messages_processed"] += 1

    if is_owner_chat(sender_phone, chat_id):
        if webhook_type == "outgoingMessageReceived" and not clean_is_direct_owner_command(text):
            return JSONResponse({"status": "ignored", "reason": "outgoing_non_command"}, status_code=200)
        forward_to_n8n_webhook(chat_id, sender_phone, text, role="owner", message_id=id_msg)
        reply_text = handle_owner_message(chat_id, text)
    else:
        if webhook_type == "outgoingMessageReceived":
            return JSONResponse({"status": "ignored", "reason": "outgoing_client"}, status_code=200)
        forward_to_n8n_webhook(chat_id, sender_phone, text, role="client", message_id=id_msg)
        reply_text = handle_client_message(chat_id, text)

    if reply_text:
        send_whatsapp_message(chat_id, reply_text)

    return JSONResponse({"status": "ok"}, status_code=200)


def clean_is_direct_owner_command(text: str) -> bool:
    t = (text or "").strip().lower()
    if t in ("نعم", "اي", "ايه", "أكيد", "اكيد", "تم", "yes", "y", "ok", "موافق", "لا", "الغ", "إلغاء", "الغاء", "no", "n", "cancel"):
        return True
    return t.startswith(("نوفا", "عبدالعزيز", "عزيز"))


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(key: str = Query(default="")):
    if not DASHBOARD_KEY or key != DASHBOARD_KEY:
        raise HTTPException(status_code=404, detail="Not Found")

    rows_html = ""
    for item in STATE["activity"]:
        rows_html += (
            "<tr>"
            f"<td>{item['time']}</td>"
            f"<td>{item['persona']}</td>"
            f"<td>{item['source']}</td>"
            f"<td>{item['summary']}</td>"
            f"<td>{item['status']}</td>"
            "</tr>"
        )

    if not rows_html:
        rows_html = "<tr><td colspan='5'>لا توجد عمليات مسجلة بعد.</td></tr>"

    html = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>لوحة المتابعة - {APP_VERSION}</title>
  <style>
    body {{ font-family: Tahoma, Arial, sans-serif; background: #1e2229; color: #f1f5f9; margin: 0; padding: 24px; }}
    .top {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 20px; }}
    .stats {{ display: flex; flex-wrap: wrap; gap: 16px; font-size: 14px; color: #cbd5e1; }}
    .stats span {{ background: #2b303a; padding: 6px 12px; border-radius: 6px; }}
    table {{ width: 100%; border-collapse: collapse; background: #262b34; border-radius: 8px; overflow: hidden; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid #363d4a; text-align: right; font-size: 13px; }}
    th {{ background: #2f3542; color: #e2e8f0; }}
  </style>
</head>
<body>
  <div class="top">
    <h2>لوحة المتابعة ({APP_VERSION})</h2>
    <div class="stats">
      <span>الرسائل: {STATE['messages_processed']}</span>
      <span>إيميلات: {STATE['emails_sent']}</span>
      <span>مهام GitHub: {STATE['github_issues']}</span>
      <span>ردود العملاء: {STATE['client_replies']}</span>
      <span>مرسل لـ n8n: {STATE['n8n_forwarded']}</span>
      <span>المحرك: {STATE['last_engine']}</span>
    </div>
  </div>
  <table>
    <thead>
      <tr>
        <th>الوقت</th>
        <th>المسؤول</th>
        <th>الجهة</th>
        <th>الملخص</th>
        <th>الحالة</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>
</body>
</html>"""
    return HTMLResponse(content=html)
