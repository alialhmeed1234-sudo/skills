# نوفا مديرة الأعمال: الموجز الصباحي (وضع executive_assistant فقط)

وضع العملاء (المبيعات) لا يتغير. هذا الملف يوثّق ما أضيف في مسار n8n `FxG16DUIxtM6cWWi` وفي `main.py`.

## المسار في n8n
```
Morning: 07:30 Riyadh (Schedule, cron 30 7 * * *, منطقة الوقت Asia/Riyadh)
  → Morning: read Rased opportunities   (Google Sheets: Client_Behavior_Log / تبويب Rased_Opportunities)
  → Morning: build context              (nova/morning-build-context.js)
  → Nova Morning Brief                  (Basic LLM Chain + Gemini، بلا أدوات)
  → Morning: finalize                   (nova/morning-finalize.js)
  → Morning: send to Ali                (POST /api/nova/brief + X-Nova-Token)
```
- المحاور تتبدل يومياً (قائمتان: القسم ونبراس) والنموذج يكتب 3 اقتراحات بلا أرقام أو أخبار مخترعة.
- `finalize` يحفظ آخر موجز في static data للمسار، و`Nova Mode Router` يضيفه لتعليمات Nova Executive
  خلال 20 ساعة، فإذا ردّ علي "ابدأ بالثاني" تعرف نوفا المقصود.
- بداية `EXEC_PROMPT` استبدلت بـ `nova/exec-prompt-head.txt` (مديرة مكتب استباقية + حدود القسم الصارمة)،
  وبقيت قائمة الفريق والمنصات والقواعد كما هي.

## رادار الفرص من راصد (أسبوعي، الأحد)
- المصدر الوحيد: تبويب `Rased_Opportunities` بالأعمدة
  `added_at, track, title, org, city, deadline, source_url, status`.
- يُدرج في موجز الأحد فقط ما له `source_url` وأضيف خلال 7 أيام وحالته ليست done/closed، حتى 3 فرص، كما هي حرفياً.
- إن لم توجد صفوف يقول الموجز بصراحة: "لا توجد فرص موثّقة بمصدر هذا الأسبوع". لا يكتب النموذج فرصاً من عنده.
- من يملأ التبويب: وكيل راصد (Claude) عبر بحث ويب أسبوعي بروابط، أو علي يدوياً. وكيل راصد داخل n8n لا يملك بحث ويب، لذلك لا يُطلب منه.

## الإرسال: `POST /api/nova/brief`
- يرسل دائماً إلى رقم المالك من متغيرات Render (`MY_PHONE` أو أول `ADMIN_NUMBERS`). الطلب لا يحمل رقماً.
- يتطلب `NOVA_SEND_TOKEN` في Render، وبيانات اعتماد Header Auth في n8n باسم `Nova Send Token`
  (Name: `X-Nova-Token`, Value: نفس القيمة). بدونها يرجع 503/401 ولا يُرسل شيء.

## الخصوصية
لا تدخل بيانات مرضى إلى n8n أو Sheets أو التعليمات أو واتساب. اقتراحات القسم إدارية وتوعوية عامة فقط،
وأي محتوى طبي يمر على عبدالعزيز قبل النشر.
