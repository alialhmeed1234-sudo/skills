# نوفا مديرة الأعمال: الموجز الصباحي (وضع executive_assistant فقط)

وضع العملاء (المبيعات) لا يتغير. هذا الملف يوثّق ما أضيف في مسار n8n `FxG16DUIxtM6cWWi` وفي `main.py`.

## المسار في n8n
```
Morning: 07:30 Riyadh (Schedule, cron 30 7 * * *, منطقة الوقت Asia/Riyadh)
  → Morning: read Rased radar      (GET reports/radar/latest.json)
  → Morning: read exec memory      (Sheets: Nova_Executive_Memory)
  → Morning: read orders           (Sheets: Nova_Followups، أعداد فقط)
  → Morning: build context         (nova/morning-build-context.js)
  → Nova Morning Brief             (Basic LLM Chain + Gemini، يعيد JSON)
  → Morning: finalize              (nova/morning-finalize.js، يبني الرسالة)
  → Morning: send to Ali           (POST /api/nova/brief + بيانات اعتماد Nova Send Token)
  → Morning: memory rows → Morning: log suggestions (يسجل اقتراحي اليوم في الذاكرة)
```
- الرسالة: "☀ موجز واقتراحات مديرة أعمالك اليوم" ثم: أهم أولوية معلّقة من الذاكرة، حالة الطلبات (أعداد)،
  1) اقتراح للقسم، 2) اقتراح لنبراس، ثم "أي اقتراح نبدأ بتنفيذه الآن (1 أم 2)؟". يوم الأحد يضاف رادار راصد.
- `finalize` يحفظ آخر موجز في static data، و`Nova Mode Router` يضيفه لتعليمات Nova Executive خلال 20 ساعة.
- بداية `EXEC_PROMPT` = `nova/exec-prompt-head.txt`: قسم "💡 اقتراحي الاستباقي لك" إلزامي في كل رد،
  3 خيارات مع توصية عند التردد، الربط بين القسم ونبراس، واستخدام الذاكرة التنفيذية.

## الذاكرة التنفيذية `Nova_Executive_Memory`
- الأعمدة: `date, type (goal|project|suggestion|decision), track (physio|nebras|both), title, details, status, source`.
- أداتا Nova Executive: `Exec memory: read` و`Exec memory: add`. لا بيانات مرضى ولا أرقام هواتف.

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
