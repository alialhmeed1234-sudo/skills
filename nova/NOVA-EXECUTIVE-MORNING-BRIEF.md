# نوفا مديرة الأعمال: الموجز الصباحي (وضع executive_assistant فقط)

وضع العملاء (المبيعات) لا يتغير. هذا الملف يوثّق ما أضيف في مسار n8n `FxG16DUIxtM6cWWi` وفي `main.py`.

## المسار في n8n
```
Morning: 07:30 Riyadh (Schedule, cron 30 7 * * *, منطقة الوقت Asia/Riyadh)
  → Morning: read Rased radar           (GET raw.githubusercontent.com/.../main/reports/radar/latest.json)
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
- المصدر: `reports/radar/latest.json` على `main` (تعريفه في `skills/opportunity-radar/SKILL.md` القسم 4، PR #18).
- موجز الأحد يعرض أعلى 3 عناصر حسب `rank`، سطر لكل فرصة:
  `🎯 [A] <title_ar> — <organiser>، <city>، آخر موعد <deadline> (<status>)` مع الرابط.
- `items` فارغة: "لا فرص جديدة مؤكدة هذا الأسبوع". الملف قديم (أكثر من 8 أيام) أو مفقود: "تقرير راصد لهذا الأسبوع لم يصل بعد".
  لا يكتب النموذج فرصاً من عنده أبداً.

## الإرسال: `POST /api/nova/brief`
- يرسل دائماً إلى رقم المالك من متغيرات Render (`MY_PHONE` أو أول `ADMIN_NUMBERS`). الطلب لا يحمل رقماً.
- يتطلب `NOVA_SEND_TOKEN` في Render، وبيانات اعتماد Header Auth في n8n باسم `Nova Send Token`
  (Name: `X-Nova-Token`, Value: نفس القيمة). بدونها يرجع 503/401 ولا يُرسل شيء.

## الخصوصية
لا تدخل بيانات مرضى إلى n8n أو Sheets أو التعليمات أو واتساب. اقتراحات القسم إدارية وتوعوية عامة فقط،
وأي محتوى طبي يمر على عبدالعزيز قبل النشر.
