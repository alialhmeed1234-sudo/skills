# إرسال الدليل المجاني عبر نوفا (Lead magnet delivery)

**الملف:** `guides/nebras-ai-automation-guide-7-steps.pdf` (11 صفحة، عربي RTL، خط IBM Plex Sans Arabic مضمّن، لوحة core).
**الرابط العام بعد الدمج والنشر على Render:**
`https://skills-5fpk.onrender.com/guides/nebras-ai-automation-guide-7-steps.pdf`

المصدر قابل للتعديل: `guides/src/nebras-ai-automation-guide-7-steps.html`، وإعادة التوليد:

```bash
node guides/src/render.js "$PWD/guides/src/nebras-ai-automation-guide-7-steps.html" "$PWD/guides/nebras-ai-automation-guide-7-steps.pdf"
```

## الخادم (main.py)

| المسار | الوظيفة |
| --- | --- |
| `GET /guides/{name}` | يقدّم ملفات القائمة البيضاء فقط (`GUIDE_FILES`). |
| `POST /api/nova/send-guide` | يرسل الـ PDF للعميل عبر Green-API `sendFileByUrl` مع تعليق قصير. |

- الحماية: نفس الترويسة `X-Nova-Token` = متغير البيئة `NOVA_SEND_TOKEN` (المستخدم في المتابعة). بدونه ترجع 503.
- مرة واحدة لكل محادثة: الطلب المكرر يرجع `{"sent": false, "already_sent": true}` دون إرسال.
  الحارس في الذاكرة ويُصفَّر عند إعادة النشر، لذلك سجل n8n هو المرجع الدائم.
- يرفض رقم المالك (`MY_PHONE`)، ولا يضيف العميل لأي متابعة تلقائية.
- `GUIDE_CAPTION` (اختياري) لتغيير نص التعليق.

جسم الطلب: `{"chat_id": "9665XXXXXXXX@c.us"}`

## التعديل المقترح في n8n (وضع العميل فقط) — يُنشر بعد اعتماد علي

1. **Nova Mode Router (Code):** في وضع `client` أضف:
   ```js
   // Match the website button text or a short standalone request only, not any message containing "دليل".
   const msg = (item.message || '').trim();
   const GUIDE_RE = /^(?:أريد |ابي |أبي |ابغى |أبغى |ارسل |أرسل )?(?:ال)?دليل(?: المجاني)?(?:[:：].*)?$|^(?:free )?guide$|^gu[ií]a(?: gratis)?$/i;
   item.guide_request = item.mode === 'client' && msg.length <= 80 && GUIDE_RE.test(msg);
   ```
2. **If "Guide request?"** بعد الراوتر وقبل Nova: إذا `guide_request` صحيح نذهب للفرع التالي، وإلا يكمل المسار الحالي كما هو.
3. **HTTP Request "Send guide":** `POST https://skills-5fpk.onrender.com/api/nova/send-guide`،
   Header Auth `X-Nova-Token` (نفس بيانات اعتماد Followup)، الجسم `{"chat_id": "{{ $json.chat_id }}"}`.
4. **Respond to Webhook** بنص قصير (سطر أو سطرين):
   - إذا `sent`: «أرسلت لك الدليل المجاني الآن 📘 إذا تحب أساعدك تطبّق أول خطوة على مشروعك، اكتب لي نوع نشاطك.»
   - إذا `already_sent`: «الدليل وصلك سابقاً في الأعلى 📘 تحب أساعدك في خطوة معينة منه؟»
   - إذا فشل: `{reply: ""}` (صمت) ويظهر الفشل في سجل الخادم.
5. قبل الإرسال: إذا كان العميل مسجلاً بحالة توقف/STOP في الشيت فلا يُرسل شيء ({reply: ""}).
6. لا يمر هذا الفرع على عقد `Followup:*`، فلا تُنشأ أي متابعة تلقائية لطلب الدليل وحده.

**نص زر الموقع المقترح** (wa.me): «أريد الدليل المجاني: أتمتة أعمالي في 7 خطوات» — يحتوي كلمة «الدليل» فيطابق الشرط.

## ملاحظات
- الدليل بالعربية فقط حالياً؛ من يطلبه بالإنجليزية أو الإسبانية يصله الملف العربي مع رد بلغته، حتى تُعتمد نسخ EN/ES.

## الاختبار
- محلياً بـ TestClient وأرقام وهمية فقط: الملف 200 `application/pdf`، الملفات غير المدرجة 404، بلا توكن 401،
  الإرسال الأول يستدعي `sendFileByUrl` مرة واحدة، والثاني `already_sent`، ورقم المالك مرفوض.
- بعد النشر: اختبار حي برقم تجريبي يوافق عليه علي فقط.
