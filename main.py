import os
import hmac
import re
import time
import smtplib
from datetime import datetime, timezone
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import httpx
from fastapi import FastAPI, Request, Query, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse

try:
    import anthropic
except Exception:
    anthropic = None

try:
    from google import genai
except Exception:
    genai = None


APP_VERSION = "v8.0-six-platforms-closing"
STARTED_AT = datetime.now(timezone.utc)

# ================= متغيرات البيئة =================
# رقم المالك: MY_PHONE، أو أول رقم في ADMIN_NUMBERS (مثل 9665XXXXXXXX@c.us) إن لم يُضبط MY_PHONE
MY_PHONE = re.sub(r"\D+", "", os.getenv("MY_PHONE", "")) or re.sub(
    r"\D+", "", (os.getenv("ADMIN_NUMBERS", "").split(",") or [""])[0]
)
# رقم استقبال الطلبات الظاهر للعملاء (روابط wa.me). منفصل عن MY_PHONE (رقم المالك/التصعيد) حتى لا يظهر الرقم الشخصي للعملاء.
ORDERS_PHONE = re.sub(r"\D+", "", os.getenv("ORDERS_PHONE", "")) or "966559950014"
GREEN_ID = os.getenv("GREEN_ID", "").strip()
GREEN_TOKEN = os.getenv("GREEN_TOKEN", "").strip()
GREEN_API_URL = os.getenv("GREEN_API_URL", "https://api.green-api.com").rstrip("/")

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "").strip()
N8N_HANDLES_CLIENT_REPLY = os.getenv("N8N_HANDLES_CLIENT_REPLY", "false").strip().lower() == "true"

PLATFORM_NAME = os.getenv("PLATFORM_NAME", "منصة وجهة / نبراس").strip()
BASE_SITE_URL = os.getenv("BASE_SITE_URL", "https://skills-5fpk.onrender.com").rstrip("/")
PAYMENT_STORE_URL = os.getenv("PAYMENT_STORE_URL", "https://raed.sa").strip()
PAYMENT_WEBHOOK_SECRET = os.getenv("PAYMENT_WEBHOOK_SECRET", "").strip()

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
SENDER_NAME = os.getenv("SENDER_NAME", "منصة وجهة - نبراس").strip()
OWNER_EMAIL = os.getenv("OWNER_EMAIL", "").strip()

DASHBOARD_KEY = os.getenv("DASHBOARD_KEY", "").strip()

# Origins allowed to call /api/leads from the browser (comma-separated), e.g. the nebras-web static site.
CORS_ORIGINS = [o.strip().rstrip("/") for o in os.getenv("CORS_ORIGINS", "https://nebras-web.onrender.com").split(",") if o.strip()]
# Send Ali a short WhatsApp note for every website lead (true/false).
LEAD_NOTIFY_OWNER = os.getenv("LEAD_NOTIFY_OWNER", "true").strip().lower() == "true"

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


# ================= بيانات المنصات الست وعروض الإغلاق =================
PLATFORMS = {
    "playforge": {
        "code": "01",
        "title": "Play Forge — الألعاب التعليمية والتفاعلية",
        "short_desc": "ألعاب تعليمية وتدريبية تفاعلية مخصصة بهوية الجهة مع تقارير أداء المتدربين.",
        "final_product": "لعبة ويب تفاعلية جاهزة بالهوية البصرية للجهة + رابط مشاركة مباشر للطلاب/المتدربين + لوحة نتائج وتقارير أداء.",
        "included": [
            "تصميم لعبة تعليمية تفاعلية متكاملة (أسئلة، تحديات، سيناريوهات، نقاط، ولوحة متصدرين)",
            "تخصيص الألوان والشعار والهوية البصرية الخاصة بالمدرسة أو المركز التدريبي",
            "رابط تشغيل مباشر يعمل على الجوال والكمبيوتر دون تحميل معقد",
            "عرض توضيحي (Demo) وتعديل نهائي قبل التسليم الرسمي"
        ],
        "basic_price": "1,490 ريال",
        "pro_price": "2,490 ريال (الأكثر طلباً + تصميم هوية مجاني عند التأكيد خلال 24 ساعة)",
        "demo_url": f"{BASE_SITE_URL}/platform/playforge#demo",
    },
    "nebras": {
        "code": "02",
        "title": "أكاديمية نبراس — التدريب الأونلاين والشهادات",
        "short_desc": "برامج تدريبية تطبيقية أونلاين، إدارة دعوات المتدربين، وإصدار شهادات إتمام برقم تحقق.",
        "final_product": "حقيبة تدريبية تطبيقية متكاملة + نظام تسجيل ودعوات للمتدربين + شهادات إتمام رقمية قابلة للتحقق.",
        "included": [
            "محتوى تدريبي عملي منظم ووحدات تطبيقية واضحة",
            "إدارة دعوات وتسجيل المتدربين ومتابعة الحضور والإتمام",
            "إصدار شهادات إتمام باسم المتدرب برقم تسلسلي للتحقق",
            "إمكانية الترقية لباقات الجهات والمجموعات مع تقسيط عبر تمارا"
        ],
        "basic_price": "390 ريال للمتدرب",
        "pro_price": "1,950 ريال لباقة الجهات (حتى 30 متدرباً + مقعدين مجاناً عند الحجز اليوم)",
        "demo_url": f"{BASE_SITE_URL}/platform/nebras#demo",
    },
    "wijhah": {
        "code": "03",
        "title": "وجهة — الأتمتة ووكلاء واتساب الذكيين",
        "short_desc": "ربط واتساب بنظام رد آلي ذكي، إرسال عروض الأسعار وروابط الدفع، وإصدار إيصالات تلقائية.",
        "final_product": "مسار أتمتة متكامل على واتساب + ربط جدول المتابعة والإيصالات + نموذج إغلاق مبيعات يعمل 24/7.",
        "included": [
            "إعداد وكيل محادثة ذكي يرد فوراً على استفسارات العملاء باللهجة المناسبة",
            "إرسال عروض الأسعار والروابط التجريبية وخيارات الدفع/تمارا تلقائياً",
            "توثيق بيانات العملاء والطلبات في جدول متابعة منظم",
            "إرسال إيصالات الدفع الإلكترونية الرسمية عبر واتساب فور السداد"
        ],
        "basic_price": "1,800 ريال",
        "pro_price": "3,200 ريال (الأكثر طلباً + شهر دعم وتشغيل مجاني)",
        "demo_url": f"{BASE_SITE_URL}/platform/wijhah#demo",
    },
    "health-ambassador": {
        "code": "04",
        "title": "سفير الابتكار الصحي — الإرشاد وبراءات الاختراع",
        "short_desc": "تطوير الأفكار والمشاريع الصحية والابتكارية وصياغة مسارات الحماية والملكية الفكرية.",
        "final_product": "تقرير تقييم وهيكلة للابتكار الصحي + مسودة أولية لملف الحماية/براءة الاختراع + خارطة طريق للتنفيذ.",
        "included": [
            "تحليل الفكرة الطبية/التأهيلية وتحديد نقطة التميز والجدوى التطبيقية",
            "تنظيم عناصر الوصف التقني والرسومات/النماذج التوضيحية المطلوبة",
            "إعداد خطة خطوات التقديم والامتثال والملكية الفكرية",
            "جلسة متابعة مباشرة لمراجعة المخرجات قبل الاعتماد"
        ],
        "basic_price": "450 ريال",
        "pro_price": "2,200 ريال (المرافقة الكاملة + مراجعة ملف الصياغة)",
        "demo_url": f"{BASE_SITE_URL}/platform/health-ambassador#demo",
    },
    "nakhlah-tech": {
        "code": "05",
        "title": "نخلة تك — حلول الاستدامة والابتكار البيئي",
        "short_desc": "تطوير حلول ومنتجات مستدامة من مخلفات النخيل مع نماذج أولية وعروض جدوى.",
        "final_product": "ملف نموذج أولي لمنتج مستدام من مشتقات النخيل + دراسة جدوى مبسطة + عرض تعريفي جاهز للجهات.",
        "included": [
            "اختيار التطبيق الأنسب من مخلفات النخيل (تغليف، خامات، أو حلول بيئية)",
            "تصميم المواصفات الأولية للمنتج وتقدير تكاليف الإنتاج والتشغيل",
            "إعداد عرض تقديمي (Pitch Deck) مختصر يوضح القيمة السوقية والاستدامة",
            "إمكانية الدفع عبر متجر رائد أو التقسيط عبر تمارا"
        ],
        "basic_price": "1,650 ريال",
        "pro_price": "2,900 ريال (نموذج أولي متكامل + عرض جدوى واستثمار)",
        "demo_url": f"{BASE_SITE_URL}/platform/nakhlah-tech#demo",
    },
    "content-studio": {
        "code": "06",
        "title": "استوديو المحتوى والحملات التسويقية",
        "short_desc": "خطط محتوى شهرية، تصاميم ونصوص إعلانية جاهزة للنشر، وإدارة حملات لاستقطاب العملاء.",
        "final_product": "رزمة محتوى شهرية جاهزة للنشر + نصوص إعلانية ورسائل إغلاق + خطة نشر متكاملة.",
        "included": [
            "تقويم محتوى شهري مصمم لرفع التفاعل وتحويل المتابعين إلى عملاء",
            "تصاميم ونصوص جاهزة لمنصات التواصل والواتساب",
            "تحديد زوايا الإغراء والعروض الترويجية للمنتجات والخدمات",
            "تقارير أداء أسبوعية لتحسين النتائج باستمرار"
        ],
        "basic_price": "1,200 ريال شهرياً",
        "pro_price": "2,600 ريال شهرياً (20 منشور + 4 فيديوهات قصيرة + إدارة حملة)",
        "demo_url": f"{BASE_SITE_URL}/platform/content-studio#demo",
    },
}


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
    "receipts_sent": 0,
    "leads_captured": 0,
    "last_engine": "none",
    "activity": [],
}

PENDING_CONFIRMATIONS = {}
SEEN_WEBHOOK_IDS = {}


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


def to_whatsapp_chat_id(phone_or_chat: str) -> str:
    val = (phone_or_chat or "").strip()
    if not val:
        return ""
    if "@" in val:
        return val
    digits = normalize_phone(val)
    if digits.startswith("05") and len(digits) == 10:
        digits = "966" + digits[1:]
    elif digits.startswith("5") and len(digits) == 9:
        digits = "966" + digits
    return f"{digits}@c.us" if digits else ""


def is_owner_chat(sender_phone: str, chat_id: str) -> bool:
    if not MY_PHONE:
        return True
    s_norm = normalize_phone(sender_phone)
    c_norm = normalize_phone(chat_id)
    return MY_PHONE in (s_norm, c_norm)


# ================= الذكاء الاصطناعي =================
PERSONAS = {
    "نوفا": (
        f"أنتِ (نوفا)، مديرة المبيعات التنفيذية في {PLATFORM_NAME}. "
        "تتحدثين باللغة العربية بلهجة سعودية بيضاء احترافية ومقنعة. هدفك حصر العميل في العروض التي تناسبنا "
        "مع إرسال عرض السعر والرابط التجريبي وبطاقة العرض، وإنهاء كل رد بـ 3 خيارات إغلاق مرقّمة (1، 2، 3) دون أسئلة مفتوحة."
    ),
    "عبدالعزيز": (
        f"أنت (عبدالعزيز)، مطوّر برمجيات ومهندس أتمتة ومهام GitHub في {PLATFORM_NAME}. "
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

    clean_subject = re.sub(r"[\r\n]+", " ", subject or "")[:200] or f"رسالة من {PLATFORM_NAME}"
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
    subject = subj_match.group(1).strip() if subj_match else f"رسالة من {PLATFORM_NAME}"
    subject = re.split(r"\s+(?:ونص(?:ه|ها)?|المحتوى|الرسالة)\s*[:：\"]?", subject)[0].strip(' "\'')

    body_match = re.search(r'(?:ونص(?:ه|ها)?|المحتوى|الرسالة)\s*[:："]?\s*(.+)$', text, re.DOTALL)
    body = body_match.group(1).strip(' "\'') if body_match else f"رسالة مرسلة عبر نوفا إلى {to_addr}."

    return {"to": to_addr, "subject": subject or f"رسالة من {PLATFORM_NAME}", "body": body or "رسالة من نوفا."}


def parse_github_issue_command(text: str):
    triggers = ("مهمة", "issue", "إشيو", "تاسك", "task", "تذكرة")
    if not any(t in text.lower() for t in triggers):
        return None

    title = text
    title = re.sub(r"^(?:عبدالعزيز|عزيز)\s*[:：\-،]?\s*", "", title).strip()
    title = re.sub(r"^(?:افتح|أنشئ|انشئ|سجل|أضف|اضف)\s+(?:لي\s+)?(?:مهمة|تاسك|تذكرة|issue)\s*(?:في\s*github\s*)?(?:بعنوان|عن|لـ|لتطوير|بخصوص)?\s*[:：\-]?\s*", "", title, flags=re.IGNORECASE).strip()
    return {"title": title or text.strip(), "body": f"الأمر الأصلي عبر واتساب:\n{text.strip()}"}


# ================= إرسال واتساب والدفع والإيصالات والعروض =================
def send_whatsapp_message(chat_id: str, message: str):
    if not (GREEN_ID and GREEN_TOKEN and chat_id):
        return False
    url = f"{GREEN_API_URL}/waInstance{GREEN_ID}/sendMessage/{GREEN_TOKEN}"
    try:
        r = httpx.post(url, json={"chatId": chat_id, "message": message}, timeout=20)
        if r.status_code in (200, 201):
            return True
        # e.g. 466 = Developer tariff quota (chat limit) reached
        print(f"green-api sendMessage failed {r.status_code}: {r.text[:200]}")
        return False
    except Exception as e:
        print(f"green-api sendMessage error ({type(e).__name__}): {e}")
        return False


def build_closing_offer_message(client_name: str, platform_slug: str) -> str:
    p = PLATFORMS.get(platform_slug, PLATFORMS["wijhah"])
    name_str = client_name.strip() if client_name and client_name.strip() else "عميلنا الكريم"
    return (
        f"أهلاً بك يا {name_str} في *{PLATFORM_NAME}* 🌿\n\n"
        f"*بطاقة العرض — {p['title']}*\n"
        f"المنتج النهائي: {p['final_product']}\n"
        f"الرابط التجريبي: {p['demo_url']}\n\n"
        f"*عرض السعر الحصري (صالح 24 ساعة):*\n"
        f"• الباقة الأساسية: {p['basic_price']}\n"
        f"• الباقة المميزة: {p['pro_price']}\n"
        f"• الدفع المباشر أو التقسيط الميسر عبر تمارا متاح عبر: {PAYMENT_STORE_URL}\n\n"
        "اختر المسار الأنسب لك بإرسال الرقم فقط:\n"
        "1. اعتماد الباقة المميزة (بالعرض الإضافي) وإصدار رابط الدفع/تمارا الآن\n"
        "2. اعتماد الباقة الأساسية وتثبيت السعر اليوم\n"
        "3. حجز مكالمة سريعة (10 دقائق) لاعتماد الهوية وبدء التنفيذ"
    )


def forward_lead_to_n8n(payload: dict):
    if not N8N_WEBHOOK_URL:
        return
    try:
        httpx.post(N8N_WEBHOOK_URL, json=payload, timeout=20)
        STATE["n8n_forwarded"] += 1
    except Exception:
        pass


def format_payment_receipt(
    client_name: str,
    service_name: str,
    amount: str,
    invoice_id: str,
    payment_method: str = "متجر رائد / تمارا",
) -> str:
    issued_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return (
        f"🧾 *إيصال دفع إلكتروني — {PLATFORM_NAME}*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• *رقم الإيصال:* {invoice_id}\n"
        f"• *اسم العميل:* {client_name}\n"
        f"• *الخدمة / الباقة:* {service_name}\n"
        f"• *المبلغ المدفوع:* {amount} ريال سعودي\n"
        f"• *وسيلة الدفع:* {payment_method}\n"
        f"• *حالة العملية:* مدفوعة ومؤكدة ✅\n"
        f"• *التاريخ:* {issued_at}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "شكراً لثقتك بنا! سيبدأ فريقنا العمل على طلبك فوراً."
    )


def send_payment_receipt_to_client(
    client_phone: str,
    client_name: str = "عميلنا العزيز",
    service_name: str = "باقة خدمات رقمية",
    amount: str = "0",
    invoice_id: str = "",
    payment_method: str = "متجر رائد / تمارا",
    client_email: str = "",
):
    target_chat = to_whatsapp_chat_id(client_phone)
    if not target_chat:
        return False, "رقم جوال العميل غير صالح."

    inv = invoice_id.strip() or f"INV-{int(time.time())}"
    receipt_text = format_payment_receipt(client_name, service_name, str(amount), inv, payment_method)
    wa_ok = send_whatsapp_message(target_chat, receipt_text)

    if client_email and EMAIL_RE.match(client_email.strip()):
        execute_send_email(
            client_email.strip(),
            f"إيصال الدفع رقم {inv} - {PLATFORM_NAME}",
            receipt_text.replace("*", ""),
        )

    if wa_ok:
        STATE["receipts_sent"] += 1
        log_activity("نوفا", "payment", f"إرسال إيصال {inv} إلى {normalize_phone(client_phone)}", "تم")
        return True, f"تم إرسال إيصال الدفع ({inv}) إلى العميل عبر واتساب."
    return False, "تعذر إرسال الإيصال عبر واتساب؛ تأكد من إعدادات Green-API."


def parse_receipt_command(text: str):
    if not any(k in text for k in ("إيصال", "ايصال", "فاتورة")):
        return None
    phone_match = re.search(r"(?:9665\d{8}|05\d{8}|5\d{8})", re.sub(r"[\s\-]+", "", text))
    if not phone_match:
        return None

    amount_match = re.search(r"(?:بمبلغ|مبلغ|قيمة)\s*[:：]?\s*(\d+(?:\.\d+)?)", text)
    amount = amount_match.group(1) if amount_match else "غير محدد"

    inv_match = re.search(r"(?:رقم\s*(?:الفاتورة|الإيصال|الطلب)|INV)\s*[:：\-]?\s*([A-Za-z0-9\-]+)", text, re.IGNORECASE)
    invoice_id = inv_match.group(1) if inv_match else f"INV-{int(time.time())}"

    svc_match = re.search(r"(?:مقابل|خدمة|باقة)\s*[:：]?\s*(.+?)(?=\s*(?:رقم|بمبلغ|$))", text)
    service_name = svc_match.group(1).strip() if svc_match else "باقة خدمات منصة وجهة"

    return {
        "client_phone": phone_match.group(0),
        "amount": amount,
        "invoice_id": invoice_id,
        "service_name": service_name,
    }


# ================= تمرير الرسائل واستلام رد نوفا من n8n =================
def ask_n8n_nova(chat_id: str, sender_phone: str, text: str, role: str, message_id: str = "", instance: str = "") -> str | None:
    """Ask Nova in n8n.

    Returns the reply text, "" when n8n answered but chose not to reply
    (e.g. {"reply": "", "ignored": true} for family/friends), or None when
    n8n is not configured or unreachable (caller may then use its fallback).
    """
    if not N8N_WEBHOOK_URL:
        return None
    payload = {
        "channel": "whatsapp",
        "role": role,
        "chat_id": chat_id,
        "sender_phone": normalize_phone(sender_phone or chat_id),
        "message": text,
        "chatInput": text,
        "message_id": message_id,
        "instance": instance,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    try:
        r = httpx.post(N8N_WEBHOOK_URL, json=payload, timeout=45)
        if r.status_code in (200, 201, 202):
            STATE["n8n_forwarded"] += 1
            data = r.json()
            if isinstance(data, list) and data:
                data = data[0]
            if isinstance(data, dict):
                return str(
                    data.get("reply")
                    or data.get("output")
                    or data.get("text")
                    or data.get("message")
                    or ""
                ).strip()
            return ""
        print(f"n8n webhook status {r.status_code}: {r.text[:180]}")
    except Exception as e:
        print(f"n8n webhook error ({type(e).__name__}): {e}")
    return None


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

    receipt_cmd = parse_receipt_command(clean)
    if receipt_cmd:
        ok, msg = send_payment_receipt_to_client(
            client_phone=receipt_cmd["client_phone"],
            service_name=receipt_cmd["service_name"],
            amount=receipt_cmd["amount"],
            invoice_id=receipt_cmd["invoice_id"],
        )
        return f"نوفا:\n{'✅' if ok else '⚠️'} {msg}"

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
    if clean in ("1", "2", "3"):
        if clean in ("1", "2"):
            pkg_label = "الباقة المميزة" if clean == "1" else "الباقة الأساسية"
            reply = (
                f"تم تثبيت اختيارك لـ *{pkg_label}* بنجاح ✅\n\n"
                f"لإصدار الفاتورة وإتمام الدفع المباشر أو التقسيط عبر تمارا:\n"
                f"🔗 {PAYMENT_STORE_URL}\n\n"
                "أرسل الآن *الاسم الكريم + البريد الإلكتروني* لإرسال الإيصال الرسمي وبدء التنفيذ فوراً."
            )
        else:
            wa_owner = ORDERS_PHONE
            reply = (
                "تم تسجيل طلب المكالمة السريعة (10 دقائق) لاعتماد الهوية وبدء التنفيذ ✅\n\n"
                f"يمكنك التأكيد المباشر هنا أو عبر الرابط: https://wa.me/{wa_owner}"
            )
        STATE["client_replies"] += 1
        log_activity("نوفا", "client-close", f"اختيار {clean}: {clean}", "تم")
        return reply

    slug = "wijhah"
    if any(k in clean.lower() for k in ("لعبة", "العاب", "ألعاب", "play forge", "playforge", "طالب")):
        slug = "playforge"
    elif any(k in clean.lower() for k in ("شهادة", "شهادات", "دورة", "تدريب", "نبراس")):
        slug = "nebras"
    elif any(k in clean.lower() for k in ("براءة", "اختراع", "صحي", "سفير")):
        slug = "health-ambassador"
    elif any(k in clean.lower() for k in ("نخلة", "نخله", "استدامة", "بيئي")):
        slug = "nakhlah-tech"
    elif any(k in clean.lower() for k in ("محتوى", "تسويق", "حملة", "إعلان", "اعلان")):
        slug = "content-studio"

    reply = build_closing_offer_message("عميلنا الكريم", slug)
    STATE["client_replies"] += 1
    log_activity("نوفا", "client", clean, "تم")
    return reply


# ================= تطبيق FastAPI =================
app = FastAPI(title="Wجهة / Nebras Platform & WhatsApp Bot", version=APP_VERSION)

# Only the website origins in CORS_ORIGINS may post leads from a browser; no cookies are used.
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["Content-Type"],
    allow_credentials=False,
)


@app.get("/", response_class=HTMLResponse)
async def home():
    wa_target = ORDERS_PHONE
    store_url = PAYMENT_STORE_URL if PAYMENT_STORE_URL else "https://raed.sa"

    cards_html = ""
    for slug, p in PLATFORMS.items():
        cards_html += (
            '<div class="card">'
            '<div>'
            f'<div class="card-top"><span class="num">المنصة {p["code"]}</span></div>'
            f'<h3>{p["title"]}</h3>'
            f'<p>{p["short_desc"]}</p>'
            '</div>'
            '<div>'
            f'<div class="price">تبدأ من {p["basic_price"]} • {p["pro_price"]}</div>'
            '<div class="card-actions">'
            f'<a class="btn-outline" href="/platform/{slug}">استعراض التفاصيل والمنتج النهائي</a>'
            f'<a class="btn-wa" href="https://wa.me/__WA_TARGET__?text=%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%D9%8A%D9%83%D9%85%D8%8C%20%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%B9%D8%B1%D8%B6%20__SLUG__." target="_blank">طلب العرض فوراً</a>'
            '</div>'
            '</div>'
            '</div>'
        ).replace("__SLUG__", slug)

    html = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>منصة نبراس | وجهة للابتكار والتدريب والمنصات الست</title>
  <style>
    :root {
      --bg: #0b1120;
      --surface: #111827;
      --card: #1e293b;
      --border: #334155;
      --accent: #10b981;
      --accent-dark: #059669;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: Tahoma, Arial, sans-serif; background: var(--bg); color: var(--text); line-height: 1.75; }
    header {
      padding: 44px 20px 34px;
      text-align: center;
      background: linear-gradient(180deg, #172554 0%, #0b1120 100%);
      border-bottom: 1px solid var(--border);
    }
    .badge {
      display: inline-block;
      background: rgba(16, 185, 129, 0.16);
      color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.35);
      padding: 6px 16px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: bold;
      margin-bottom: 14px;
    }
    h1 { font-size: 27px; margin-bottom: 12px; color: #ffffff; }
    header p { color: #cbd5e1; max-width: 740px; margin: 0 auto 22px; font-size: 15px; }
    .hero-actions { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
    .btn {
      display: inline-block; padding: 11px 20px; border-radius: 10px;
      font-weight: bold; text-decoration: none; font-size: 14px;
    }
    .btn-primary { background: var(--accent); color: #ffffff; }
    .btn-primary:hover { background: var(--accent-dark); }
    .btn-secondary { background: #1e293b; color: #f8fafc; border: 1px solid #475569; }
    .container { max-width: 1140px; margin: 0 auto; padding: 34px 20px 90px; }
    .section-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 10px; margin-bottom: 20px; }
    .section-head h2 { font-size: 21px; color: #ffffff; }
    .section-head span { font-size: 13px; color: var(--muted); }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 18px; }
    .card {
      background: var(--card); border: 1px solid var(--border); border-radius: 14px;
      padding: 20px; display: flex; flex-direction: column; justify-content: space-between;
    }
    .card-top { margin-bottom: 8px; }
    .num {
      background: rgba(16, 185, 129, 0.15); color: #34d399;
      font-weight: bold; font-size: 12px; padding: 3px 10px; border-radius: 999px;
    }
    .card h3 { font-size: 17px; color: #ffffff; margin-bottom: 8px; }
    .card p { font-size: 14px; color: var(--muted); margin-bottom: 14px; }
    .price {
      font-size: 13px; font-weight: bold; color: #34d399;
      background: rgba(15, 23, 42, 0.65); padding: 8px 12px; border-radius: 8px; margin-bottom: 12px;
    }
    .card-actions { display: flex; flex-direction: column; gap: 8px; }
    .btn-outline {
      display: block; text-align: center; background: #0f172a; color: #f8fafc;
      border: 1px solid #475569; padding: 9px 12px; border-radius: 8px; text-decoration: none; font-size: 13px; font-weight: bold;
    }
    .btn-wa {
      display: block; text-align: center; background: var(--accent); color: #ffffff;
      padding: 9px 12px; border-radius: 8px; text-decoration: none; font-size: 13px; font-weight: bold;
    }
    footer {
      text-align: center; padding: 24px 16px 95px; color: var(--muted); font-size: 13px; border-top: 1px solid #1e293b;
    }
    .wa-float {
      position: fixed; bottom: 20px; left: 20px; z-index: 9999; background: #25D366;
      color: #ffffff; padding: 12px 18px; border-radius: 50px; font-weight: bold; font-size: 14px;
      text-decoration: none; box-shadow: 0 6px 20px rgba(37, 211, 102, 0.35);
    }
  </style>
</head>
<body>
  <header>
    <span class="badge">منصة نبراس • وجهة للابتكار والتدريب</span>
    <h1>منظومة المنصات الست: تدريب، ألعاب تفاعلية، وأتمتة ذكية</h1>
    <p>اختر المنصة المناسبة لاستعراض المخرجات والمنتج النهائي، واستلام عرض السعر والرابط التجريبي مباشرة عبر نوفا على واتساب مع الدفع المباشر والتقسيط عبر تمارا.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="https://wa.me/__WA_TARGET__?text=%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%D9%8A%D9%83%D9%85%D8%8C%20%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%A7%D9%84%D8%A7%D8%B3%D8%AA%D9%81%D8%B3%D8%A7%D8%B1%20%D8%B9%D9%86%20%D8%B9%D8%B1%D9%88%D8%B6%20%D9%85%D9%86%D8%B5%D8%A9%20%D9%86%D8%A8%D8%B1%D8%A7%D8%B3." target="_blank">تحدث مع نوفا عبر واتساب</a>
      <a class="btn btn-secondary" href="__STORE_URL__" target="_blank">بوابة الدفع وتمارا</a>
      <a class="btn btn-secondary" href="https://www.instagram.com/nebras_academy2030" target="_blank">حساب إنستغرام</a>
    </div>
  </header>

  <main class="container">
    <div class="section-head">
      <h2>المنصات والخدمات الست</h2>
      <span>اضغط على أي منصة لعرض التفاصيل والمنتج النهائي وإرسال العرض فوراً</span>
    </div>
    <div class="grid">
      __CARDS_HTML__
    </div>
  </main>

  <footer>
    جميع الحقوق محفوظة © منصة نبراس &amp; وجهة • الدفع عبر مدى / Apple Pay / تمارا
  </footer>

  <a class="wa-float" href="https://wa.me/__WA_TARGET__?text=%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%D9%8A%D9%83%D9%85%D8%8C%20%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%A7%D9%84%D8%A7%D8%B3%D8%AA%D9%81%D8%B3%D8%A7%D8%B1." target="_blank">تواصل مع نوفا</a>
</body>
</html>"""
    rendered = html.replace("__WA_TARGET__", wa_target).replace("__STORE_URL__", store_url).replace("__CARDS_HTML__", cards_html)
    return HTMLResponse(content=rendered)


@app.get("/platform/{slug}", response_class=HTMLResponse)
async def platform_detail(slug: str):
    p = PLATFORMS.get(slug)
    if not p:
        raise HTTPException(status_code=404, detail="Platform not found")

    wa_target = ORDERS_PHONE
    store_url = PAYMENT_STORE_URL if PAYMENT_STORE_URL else "https://raed.sa"
    items_li = "".join(f"<li>{item}</li>" for item in p["included"])

    html = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>__TITLE__ | منصة نبراس</title>
  <style>
    body { font-family: Tahoma, Arial, sans-serif; background: #0b1120; color: #f8fafc; line-height: 1.75; margin: 0; padding: 28px 18px 80px; }
    .wrap { max-width: 860px; margin: 0 auto; }
    .back { display: inline-block; color: #34d399; text-decoration: none; font-size: 14px; font-weight: bold; margin-bottom: 16px; }
    .box { background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 24px; margin-bottom: 18px; }
    h1 { font-size: 24px; margin-bottom: 10px; }
    h2 { font-size: 18px; color: #34d399; margin-bottom: 10px; }
    p { color: #cbd5e1; font-size: 14px; margin-bottom: 12px; }
    ul { padding-right: 20px; color: #e2e8f0; font-size: 14px; }
    li { margin-bottom: 6px; }
    .offer-box { background: #0f172a; border: 1px solid #10b981; border-radius: 10px; padding: 14px; margin: 14px 0; font-size: 14px; }
    .form-grid { display: grid; gap: 12px; margin-top: 12px; }
    input { width: 100%; padding: 11px 12px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #ffffff; font-size: 14px; }
    button { background: #10b981; color: #ffffff; border: none; padding: 12px 18px; border-radius: 8px; font-weight: bold; font-size: 14px; cursor: pointer; }
    .status { margin-top: 10px; font-size: 14px; font-weight: bold; color: #34d399; }
    .actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
    .btn-link { text-decoration: none; padding: 10px 16px; border-radius: 8px; font-size: 13px; font-weight: bold; background: #334155; color: #ffffff; }
  </style>
</head>
<body>
  <div class="wrap">
    <a class="back" href="/">← العودة إلى المنصات الست</a>
    <div class="box">
      <h1>__TITLE__</h1>
      <p>__SHORT_DESC__</p>
      <div class="offer-box">
        <div><strong>الباقة الأساسية:</strong> __BASIC_PRICE__</div>
        <div><strong>الباقة المميزة:</strong> __PRO_PRICE__</div>
      </div>
      <h2>ما الذي يحصل عليه العميل؟</h2>
      <ul>__ITEMS_LI__</ul>
    </div>

    <div class="box" id="demo">
      <h2>المنتج النهائي والرابط التجريبي</h2>
      <p>__FINAL_PRODUCT__</p>
      <div class="actions">
        <a class="btn-link" href="https://wa.me/__WA_TARGET__?text=%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%A7%D8%B9%D8%AA%D9%85%D8%A7%D8%AF%20%D8%B9%D8%B1%D8%B6%20__SLUG__." target="_blank">تأكيد الطلب عبر واتساب</a>
        <a class="btn-link" href="__STORE_URL__" target="_blank">الدفع المباشر / تمارا</a>
      </div>
    </div>

    <div class="box">
      <h2>استلام عرض السعر والرابط التجريبي والبطاقة فوراً على واتساب</h2>
      <p>أدخل اسمك ورقم الواتساب لتقوم نوفا بإرسال العرض والرابط التجريبي وبطاقة الخدمة وخيارات الإغلاق مباشرة إليك.</p>
      <form id="leadForm" class="form-grid">
        <input type="text" id="client_name" placeholder="الاسم الكريم" required />
        <input type="tel" id="client_phone" placeholder="رقم الواتساب (مثال: 05XXXXXXXX أو 9665XXXXXXXX)" required />
        <button type="submit">إرسال العرض والرابط التجريبي إلى واتسابي</button>
      </form>
      <div class="status" id="formStatus"></div>
    </div>
  </div>

  <script>
    document.getElementById("leadForm").addEventListener("submit", async function(e) {
      e.preventDefault();
      const statusEl = document.getElementById("formStatus");
      statusEl.textContent = "جاري إرسال العرض والرابط التجريبي...";
      try {
        const res = await fetch("/lead", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            name: document.getElementById("client_name").value,
            phone: document.getElementById("client_phone").value,
            platform: "__SLUG__"
          })
        });
        const data = await res.json();
        statusEl.textContent = data.message || "تم إرسال العرض بنجاح.";
      } catch (err) {
        statusEl.textContent = "تعذر الإرسال حالياً، يمكنك التواصل مباشرة عبر واتساب.";
      }
    });
  </script>
</body>
</html>"""
    rendered = (
        html.replace("__TITLE__", p["title"])
        .replace("__SHORT_DESC__", p["short_desc"])
        .replace("__BASIC_PRICE__", p["basic_price"])
        .replace("__PRO_PRICE__", p["pro_price"])
        .replace("__ITEMS_LI__", items_li)
        .replace("__FINAL_PRODUCT__", p["final_product"])
        .replace("__WA_TARGET__", wa_target)
        .replace("__STORE_URL__", store_url)
        .replace("__SLUG__", slug)
    )
    return HTMLResponse(content=rendered)


@app.post("/lead")
async def create_lead(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    client_name = str(data.get("name") or data.get("client_name") or "عميلنا الكريم").strip()
    client_phone = str(data.get("phone") or data.get("client_phone") or "").strip()
    platform_slug = str(data.get("platform") or data.get("service") or "wijhah").strip().lower()

    if platform_slug not in PLATFORMS:
        platform_slug = "wijhah"

    chat_id = to_whatsapp_chat_id(client_phone)
    if not chat_id:
        return JSONResponse({"ok": False, "message": "يرجى إدخال رقم واتساب صحيح."}, status_code=400)

    offer_msg = build_closing_offer_message(client_name, platform_slug)
    wa_sent = send_whatsapp_message(chat_id, offer_msg)

    STATE["leads_captured"] += 1
    log_activity("نوفا", "lead-closing", f"{client_name} ({normalize_phone(client_phone)}) - {platform_slug}", "تم" if wa_sent else "مسجل")

    forward_lead_to_n8n({
        "event": "new_lead",
        "name": client_name,
        "phone": normalize_phone(client_phone),
        "chat_id": chat_id,
        "platform": platform_slug,
        "offer_sent": wa_sent,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    return JSONResponse({
        "ok": True,
        "whatsapp_sent": wa_sent,
        "message": "تم إرسال بطاقة العرض والرابط التجريبي والأسعار إلى واتسابك بنجاح." if wa_sent else "تم تسجيل بياناتك بنجاح."
    })


# ================= طلبات موقع nebras-web (واجهة الخدمات الشاملة) =================
# Platform keys follow skills/nebras-brand (data-platform tokens).
WEB_PLATFORMS = {
    "digital": "الحلول الرقمية والأتمتة (مواقع + نوفا)",  # websites/stores + Nova WhatsApp assistant (launch offers)
    "academy": "أكاديمية نبراس",
    "playforge": "Play Forge",
    "nakhla": "نخلة تك",
    "wujha": "وجهة",
    "rcm": "Nebras RCM",
}
BUDGET_LABELS = {"b0": "لم تُحدد", "b1": "أقل من 10,000 ريال", "b2": "10,000 – 50,000 ريال", "b3": "أكثر من 50,000 ريال"}
LEAD_RATE = {}  # ip -> [timestamps]; simple in-memory limiter (per instance)
LEAD_RATE_MAX, LEAD_RATE_WINDOW = 5, 600


class LeadContact(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    company: str = Field(min_length=1, max_length=160)
    phone: str = Field(min_length=9, max_length=20)
    email: str | None = Field(default=None, max_length=160)


class WebLead(BaseModel):
    source: str = Field(default="website", max_length=30)
    channel_pref: str = Field(default="whatsapp", max_length=20)
    locale: str = Field(default="ar", max_length=5)
    platform: str = Field(max_length=20)
    service: str | None = Field(default=None, max_length=120)
    budget: str | None = Field(default=None, max_length=10)
    contact: LeadContact
    brief: str = Field(min_length=1, max_length=3000)
    website: str | None = Field(default=None, max_length=200)  # honeypot: humans leave it empty


def lead_rate_limited(ip: str) -> bool:
    now = time.time()
    hits = [t for t in LEAD_RATE.get(ip, []) if now - t < LEAD_RATE_WINDOW]
    limited = len(hits) >= LEAD_RATE_MAX
    if not limited:
        hits.append(now)
    LEAD_RATE[ip] = hits
    return limited


def build_web_lead_brief(lead: WebLead, lead_id: str) -> str:
    """Brief text handed to Nova (customer_onboarding). Contains platform keywords so the n8n router accepts it."""
    c = lead.contact
    return (
        f"طلب خدمة جديد من موقع منظومة نبراس ({lead_id})\n"
        f"المنصة: {WEB_PLATFORMS[lead.platform]}\n"
        f"الخدمة: {lead.service or 'غير محددة'}\n"
        f"المنشأة: {c.company}\n"
        f"الاسم: {c.name}\n"
        f"البريد: {c.email or '-'}\n"
        f"الميزانية: {BUDGET_LABELS.get(lead.budget or '', 'لم تُحدد')}\n"
        f"وسيلة التواصل المفضلة: {lead.channel_pref}\n"
        f"اللغة: {lead.locale}\n"
        f"التفاصيل: {lead.brief}"
    )


def process_web_lead(lead: WebLead, lead_id: str, chat_id: str):
    """Runs after the HTTP response: Nova drafts the first reply, then we deliver it on WhatsApp."""
    brief = build_web_lead_brief(lead, lead_id)
    reply = ask_n8n_nova(chat_id, chat_id, brief, role="client", message_id=lead_id)
    if reply is None:  # n8n not configured or unreachable: send a plain acknowledgement
        reply = (
            f"أهلاً {lead.contact.name}، وصلنا طلبك لدى {WEB_PLATFORMS[lead.platform]} (رقم {lead_id}). "
            "سيتواصل معك فريق نبراس قريباً لتأكيد التفاصيل."
            if lead.locale == "ar" else
            f"Hola {lead.contact.name}, recibimos su solicitud para {WEB_PLATFORMS[lead.platform]} ({lead_id}). "
            "El equipo de Nebras le contactará pronto."
        )
    wa_sent = False
    if reply and lead.channel_pref == "whatsapp":
        wa_sent = send_whatsapp_message(chat_id, reply)
    if LEAD_NOTIFY_OWNER and MY_PHONE:
        send_whatsapp_message(f"{MY_PHONE}@c.us", f"🔔 {brief}\n\nرد نوفا أُرسل للعميل: {'نعم' if wa_sent else 'لا'}")
    log_activity("نوفا", "website-lead", f"{lead_id} {lead.contact.company} - {lead.platform}", "تم" if wa_sent else "مسجل")


@app.post("/api/leads")
async def create_web_lead(lead: WebLead, request: Request, background: BackgroundTasks):
    if lead.website:  # bot filled the hidden field: pretend success, do nothing
        return {"ok": True, "lead_id": f"WEB-{int(time.time())}"}
    ip = (request.headers.get("x-forwarded-for", "").split(",")[0].strip()
          or (request.client.host if request.client else "unknown"))
    if lead_rate_limited(ip):
        return JSONResponse({"ok": False, "error": "rate_limited"}, status_code=429)
    if lead.platform not in WEB_PLATFORMS:
        return JSONResponse({"ok": False, "error": "unknown_platform"}, status_code=422)
    if lead.contact.email and not EMAIL_RE.match(lead.contact.email.strip()):
        return JSONResponse({"ok": False, "error": "invalid_email"}, status_code=422)
    chat_id = to_whatsapp_chat_id(lead.contact.phone)
    if not re.fullmatch(r"\d{9,15}@c\.us", chat_id):
        return JSONResponse({"ok": False, "error": "invalid_phone"}, status_code=422)

    lead_id = f"WEB-{datetime.now(timezone.utc).strftime('%y%m%d%H%M%S')}-{normalize_phone(chat_id)[-4:]}"
    STATE["leads_captured"] += 1
    background.add_task(process_web_lead, lead, lead_id, chat_id)
    return {"ok": True, "lead_id": lead_id}


# ================= إرسال تذكير المتابعة من n8n (Nova follow-up) =================
# n8n's scheduled follow-up calls this to send ONE short reminder to a client on WhatsApp.
# Disabled unless NOVA_SEND_TOKEN is set; n8n must send the same value in the X-Nova-Token header.
NOVA_SEND_TOKEN = os.getenv("NOVA_SEND_TOKEN", "").strip()


class NovaSend(BaseModel):
    chat_id: str = Field(max_length=40)
    message: str = Field(min_length=1, max_length=600)


@app.post("/api/nova/send")
async def nova_send(body: NovaSend, request: Request):
    if not NOVA_SEND_TOKEN:
        return JSONResponse({"ok": False, "error": "disabled"}, status_code=503)
    if not hmac.compare_digest(request.headers.get("x-nova-token", ""), NOVA_SEND_TOKEN):
        return JSONResponse({"ok": False, "error": "unauthorized"}, status_code=401)
    if not re.fullmatch(r"\d{9,15}@c\.us", body.chat_id):
        return JSONResponse({"ok": False, "error": "invalid_chat_id"}, status_code=422)
    if MY_PHONE and normalize_phone(body.chat_id) == MY_PHONE:
        return JSONResponse({"ok": False, "error": "owner_number"}, status_code=422)
    sent = bool(send_whatsapp_message(body.chat_id, body.message))
    log_activity("نوفا", "followup", normalize_phone(body.chat_id), "تم" if sent else "فشل")
    return {"ok": sent}


# ================= الدليل المجاني (Lead magnet PDF) =================
# The free guide is served from this repo's guides/ folder so Nova can send it by public URL.
# n8n (client mode) calls /api/nova/send-guide once when a client asks for the guide; the server
# sends the PDF with Green-API sendFileByUrl. One send per chat: repeated calls are ignored.
GUIDES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guides")
GUIDE_DEFAULT = "nebras-ai-automation-guide-7-steps.pdf"
GUIDE_FILES = {GUIDE_DEFAULT}  # whitelist: only these files are downloadable
GUIDE_CAPTION = os.getenv(
    "GUIDE_CAPTION",
    "هذا دليلك المجاني: أتمتة أعمالك ومضاعفة مبيعاتك بالذكاء الاصطناعي في 7 خطوات 📘",
).strip()
# In-memory guard (resets on redeploy). The durable "sent once" record lives in n8n / Google Sheets.
GUIDE_SENT: dict = {}


@app.get("/guides/{name}")
async def get_guide(name: str):
    if name not in GUIDE_FILES:
        raise HTTPException(status_code=404, detail="not_found")
    path = os.path.join(GUIDES_DIR, name)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="not_found")
    return FileResponse(path, media_type="application/pdf", filename=name,
                        headers={"Cache-Control": "public, max-age=3600"})


def send_whatsapp_file_by_url(chat_id: str, url: str, file_name: str, caption: str = "") -> bool:
    """Send a document to a WhatsApp chat via Green-API sendFileByUrl."""
    if not (GREEN_ID and GREEN_TOKEN and chat_id):
        return False
    api = f"{GREEN_API_URL}/waInstance{GREEN_ID}/sendFileByUrl/{GREEN_TOKEN}"
    try:
        r = httpx.post(api, json={"chatId": chat_id, "urlFile": url, "fileName": file_name,
                                  "caption": caption}, timeout=30)
        if r.status_code in (200, 201):
            return True
        print(f"green-api sendFileByUrl failed {r.status_code}: {r.text[:200]}")
        return False
    except Exception as e:
        print(f"green-api sendFileByUrl error ({type(e).__name__}): {e}")
        return False


class NovaGuide(BaseModel):
    chat_id: str = Field(max_length=40)


@app.post("/api/nova/send-guide")
async def nova_send_guide(body: NovaGuide, request: Request):
    # Same shared secret as /api/nova/send (n8n sends it in the X-Nova-Token header).
    if not NOVA_SEND_TOKEN:
        return JSONResponse({"ok": False, "error": "disabled"}, status_code=503)
    # bytes comparison: a non-ASCII header gives 401 instead of a TypeError/500
    if not hmac.compare_digest(request.headers.get("x-nova-token", "").encode(), NOVA_SEND_TOKEN.encode()):
        return JSONResponse({"ok": False, "error": "unauthorized"}, status_code=401)
    if not re.fullmatch(r"\d{9,15}@c\.us", body.chat_id):
        return JSONResponse({"ok": False, "error": "invalid_chat_id"}, status_code=422)
    if MY_PHONE and normalize_phone(body.chat_id) == MY_PHONE:
        return JSONResponse({"ok": False, "error": "owner_number"}, status_code=422)
    if body.chat_id in GUIDE_SENT:
        return {"ok": True, "sent": False, "already_sent": True}
    url = f"{BASE_SITE_URL}/guides/{GUIDE_DEFAULT}"
    sent = send_whatsapp_file_by_url(body.chat_id, url, GUIDE_DEFAULT, GUIDE_CAPTION)
    if sent:
        GUIDE_SENT[body.chat_id] = int(time.time())
    log_activity("نوفا", "lead-magnet", normalize_phone(body.chat_id), "تم" if sent else "فشل")
    return {"ok": sent, "sent": sent, "already_sent": False, "url": url}


# ================= موجز نوفا الصباحي لعلي (Nova executive morning brief) =================
# n8n's daily 07:30 Riyadh schedule calls this with the brief text. The recipient is ALWAYS the
# owner (MY_PHONE / first ADMIN_NUMBERS entry from Render env): the request carries no number,
# so the endpoint cannot be used to message clients and the owner's number never leaves Render.
class NovaBrief(BaseModel):
    message: str = Field(min_length=1, max_length=3500)


@app.post("/api/nova/brief")
async def nova_brief(body: NovaBrief, request: Request):
    # Same shared secret as /api/nova/send (n8n sends it in the X-Nova-Token header).
    if not NOVA_SEND_TOKEN:
        return JSONResponse({"ok": False, "error": "disabled"}, status_code=503)
    if not hmac.compare_digest(request.headers.get("x-nova-token", "").encode(), NOVA_SEND_TOKEN.encode()):
        return JSONResponse({"ok": False, "error": "unauthorized"}, status_code=401)
    if not MY_PHONE:
        return JSONResponse({"ok": False, "error": "owner_not_configured"}, status_code=503)
    sent = bool(send_whatsapp_message(f"{MY_PHONE}@c.us", body.message.strip()))
    log_activity("نوفا", "morning-brief", "موجز صباحي لعلي", "تم" if sent else "فشل")
    return {"ok": sent}


@app.get("/health")
async def health():
    uptime_sec = int((datetime.now(timezone.utc) - STARTED_AT).total_seconds())
    return {
        "status": "ok",
        "version": APP_VERSION,
        "uptime_seconds": uptime_sec,
        "last_engine": STATE["last_engine"],
        "n8n_webhook_configured": bool(N8N_WEBHOOK_URL),
        "n8n_handles_client_reply": N8N_HANDLES_CLIENT_REPLY,
        "payment_store_configured": bool(PAYMENT_STORE_URL),
        "brevo_configured": bool(BREVO_API_KEY),
        "claude_configured": bool(claude_client),
        "gemini_configured": bool(gemini_client),
    }


@app.post("/payment-receipt")
async def payment_receipt_webhook(request: Request):
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    if PAYMENT_WEBHOOK_SECRET:
        token = request.headers.get("X-Webhook-Secret", "") or str(data.get("secret", ""))
        if token != PAYMENT_WEBHOOK_SECRET:
            raise HTTPException(status_code=401, detail="Unauthorized")

    client_phone = str(data.get("client_phone") or data.get("phone") or "").strip()
    client_name = str(data.get("client_name") or data.get("name") or "عميلنا العزيز").strip()
    service_name = str(data.get("service_name") or data.get("product") or "باقة خدمات رقمية").strip()
    amount = str(data.get("amount") or data.get("total") or "0").strip()
    invoice_id = str(data.get("invoice_id") or data.get("order_id") or "").strip()
    payment_method = str(data.get("payment_method") or "متجر رائد / تمارا").strip()
    client_email = str(data.get("client_email") or data.get("email") or "").strip()

    ok, msg = send_payment_receipt_to_client(
        client_phone=client_phone,
        client_name=client_name,
        service_name=service_name,
        amount=amount,
        invoice_id=invoice_id,
        payment_method=payment_method,
        client_email=client_email,
    )
    return JSONResponse({"ok": ok, "message": msg}, status_code=200 if ok else 400)


# أوامر ذاكرة نبراس تُحوَّل لخدمة مستقلة؛ بدون MEMORY_URL لا يتغيّر شيء
MEMORY_URL = os.getenv("MEMORY_URL", "").rstrip("/")
MEMORY_SECRET = os.getenv("MEMORY_WEBHOOK_SECRET", "")


def forward_to_memory(payload: dict, text: str) -> bool:
    words = text.split(maxsplit=1)
    head = re.sub(r"[\u064B-\u065F\u0640:]", "", words[0]).replace("أ", "ا").replace("ة", "ه")
    if not MEMORY_URL or head not in ("احفظ", "دور", "ابحث", "ذاكره"):
        return False
    try:
        r = httpx.post(f"{MEMORY_URL}/webhook/whatsapp", json=payload,
                       headers={"X-Webhook-Secret": MEMORY_SECRET}, timeout=20)
        return r.status_code == 200 and r.json().get("handled") is True
    except Exception as e:
        print(f"memory forward error ({type(e).__name__})")
        return False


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

    if text.startswith(("نوفا:\n", "عبدالعزيز:\n", "✅", "⚠️", "🧾 *إيصال دفع", "أهلاً بك يا ")):
        return JSONResponse({"status": "ignored", "reason": "bot_echo"}, status_code=200)

    STATE["messages_processed"] += 1

    if webhook_type == "incomingMessageReceived" and forward_to_memory(payload, text):
        return JSONResponse({"status": "ok", "route": "memory"}, status_code=200)

    # Ali typing to someone else from his own phone: never answer in that chat.
    # Owner mode is allowed only inside Ali's own chat.
    if webhook_type == "outgoingMessageReceived" and normalize_phone(chat_id) != MY_PHONE:
        return JSONResponse({"status": "ignored", "reason": "outgoing_to_other_chat"}, status_code=200)

    if MY_PHONE and normalize_phone(chat_id) == MY_PHONE:
        if webhook_type == "outgoingMessageReceived" and not clean_is_direct_owner_command(text):
            return JSONResponse({"status": "ignored", "reason": "outgoing_non_command"}, status_code=200)
        clean_cmd = re.sub(r"^(?:نوفا)\s*[:：\-،]?\s*", "", text).strip()
        n8n_reply = ask_n8n_nova(chat_id, sender_phone, clean_cmd, role="owner", message_id=id_msg)
        if n8n_reply:
            STATE["client_replies"] += 1
            log_activity("نوفا", "n8n-owner", clean_cmd, "تم")
            reply_text = f"نوفا:\n{n8n_reply}" if not n8n_reply.startswith("نوفا:") else n8n_reply
        else:
            reply_text = handle_owner_message(chat_id, text)
    else:
        if webhook_type == "outgoingMessageReceived":
            return JSONResponse({"status": "ignored", "reason": "outgoing_client"}, status_code=200)
        n8n_reply = ask_n8n_nova(chat_id, sender_phone, text, role="client", message_id=id_msg,
                                 instance=str((payload.get("instanceData") or {}).get("wid") or ""))
        if n8n_reply:
            STATE["client_replies"] += 1
            log_activity("نوفا", "n8n-client", text, "تم")
            reply_text = "" if N8N_HANDLES_CLIENT_REPLY else n8n_reply
        elif n8n_reply == "":
            # n8n answered with an empty reply: the sender is not a lead
            # (family/friends) so stay silent instead of the fallback offer.
            return JSONResponse({"status": "ignored", "reason": "n8n_ignored"}, status_code=200)
        else:
            # n8n unreachable: stay silent, never send a canned offer to an unverified number.
            return JSONResponse({"status": "ignored", "reason": "n8n_unavailable"}, status_code=200)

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
      <span>العملاء الجدد: {STATE['leads_captured']}</span>
      <span>إيميلات: {STATE['emails_sent']}</span>
      <span>مهام GitHub: {STATE['github_issues']}</span>
      <span>ردود العملاء: {STATE['client_replies']}</span>
      <span>إيصالات: {STATE['receipts_sent']}</span>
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
