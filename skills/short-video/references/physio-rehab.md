# Physiotherapy & rehabilitation awareness track (مسار التوعية بالعلاج الطبيعي والتأهيل)

Short, visual, Arabic-first videos that explain how the body works and why rehabilitation
helps: spine and nerve conditions, common injuries, posture myths, safe general exercise.
Used by `sadan-designer` (visual storyboard, animation prompts) and `majd-edtech` (learning
objective, script, quiz). Every clip goes through the scientific review in `abdulaziz-qa`
(rule 9) before publishing. Nothing here replaces an assessment by a clinician.

## 1. Content rules (blocking)

1. **General education only.** Explain what a condition is, how it usually behaves, what helps
   in general and when to see someone. No diagnosis ("if you feel X you have Y"), no individual
   treatment plans, no dosage tailored to a viewer.
2. **No cure promises or overclaiming.** Avoid "يعالج نهائياً"، "بدون عمليات مضمون"، "في 3 أيام".
   Use measured language: "يساعد غالباً"، "تشير الأدلة إلى"، "يختلف من شخص لآخر".
3. **Evidence first.** Each medical claim maps to a current, citable source (clinical practice
   guideline, systematic review, or a recognised body). List them in the production notes;
   if no source supports a claim, cut the claim.
4. **Red flags in every clip about pain.** One line on screen and in the caption: when to seek
   urgent care (see §4). Never tell viewers to "push through" nerve symptoms.
5. **Disclaimer** on the last frame and in the caption:
   - ar: «محتوى توعوي عام ولا يغني عن تقييم أخصائي العلاج الطبيعي أو الطبيب.»
   - en: "General education only. It does not replace an assessment by your physiotherapist or doctor."
   - es: «Contenido educativo general. No sustituye la valoración de tu fisioterapeuta o médico.»
6. **No patient data, no identifiable patients.** No real cases, X-rays/MRIs with names or
   dates, clinic screens, or before/after of real people. Use animation, anatomy models, or a
   consenting actor/staff member with a signed consent noted in the production notes.
7. **Professional conduct.** Follow the SCFHS code of ethics for health practitioners and the
   employer's media policy: content filmed in or about a hospital department needs that
   department's/hospital's approval and uses **their** branding, not a Nebras palette.
8. **No products or brands.** No device, supplement or brace recommendations by brand name;
   no selling inside an awareness clip (a soft CTA to follow or to "ask your physiotherapist"
   only). Nebras service promos are separate videos (§7).
9. **Exercises** are shown only as general, low-risk movement education, demonstrated by a
   licensed physiotherapist, with: "توقف إذا زاد الألم أو ظهر تنميل أو ضعف" on screen.

## 2. Brand

- Published by Nebras: **academy** palette (healthcare training) — still "colors to confirm".
- Published for Ali's physiotherapy department or a client clinic: that organisation's own brand.
- Anatomy colour coding stays the same in every video so viewers learn it:
  bone = off-white, muscle = soft red, **nerve = warm yellow**, disc = light blue,
  inflammation/irritation = pulsing orange glow (subtle, no gore). Pain is shown as a glow or
  a "signal" travelling along the nerve, never as injury imagery.

## 3. Structure (45–60 s default for this track)

| Beat | Time | Content |
| --- | --- | --- |
| Hook | 0–3 s | A familiar sensation or myth: «ألم ينزل من الظهر للرجل؟», «هل الطقطقة خطيرة؟» |
| Simple anatomy | 3–15 s | Animated model: where it is and what normally happens |
| What goes wrong | 15–28 s | One mechanism, simplified (disc irritates nerve root → signal down the leg) |
| What generally helps | 28–42 s | Evidence-based general advice (stay active within comfort, graded activity, see a physio) |
| Red flags | 42–50 s | When to seek urgent care (card, `danger` token) |
| Close | 50–60 s | Disclaimer + soft CTA («احفظ الفيديو، وشاركه مع من يحتاجه») |

Learning objective (from majd): one sentence the viewer can repeat, e.g. "Sciatica is a nerve
symptom, and most cases improve with staying active and guided exercise."

## 4. Red flags (للعرض في نهاية مقاطع الألم)

Short Arabic card, adapt per topic, reviewer confirms wording:
- تنميل في منطقة السرج (بين الفخذين) أو تغيّر في التحكم بالبول أو البراز
- ضعف يزداد في الساق أو القدم
- ألم بعد سقوط أو حادث، أو مع حرارة أو نقص وزن غير مبرر
- ألم ليلي شديد لا يتغير بالحركة أو الراحة
→ «راجع الطوارئ أو الطبيب فوراً»

## 5. Topic bank (رتّبها حسب الأسبوع)

| # | Topic (ar) | Angle | Key sources to check |
| --- | --- | --- | --- |
| 1 | عرق النسا: ماذا يحدث فعلاً؟ | disc / nerve root, why rest-in-bed is not the answer | NICE NG59 (low back pain & sciatica) |
| 2 | الانزلاق الغضروفي ليس نهاية الطريق | many improve without surgery; imaging findings common without pain | NICE NG59, systematic reviews on disc resorption |
| 3 | آلام الرقبة والجوال | load, not "damage"; movement breaks | neck pain CPGs (e.g. JOSPT) |
| 4 | خرافة: الظهر المنحني يسبب الألم دائماً | posture variety > one "perfect" posture | posture & pain reviews |
| 5 | النفق الرسغي | median nerve, night symptoms, when to see a doctor | AAOS / NICE CKS |
| 6 | التهاب الأعصاب الطرفية (معلومة عامة) | nerve signals, balance and foot care, refer to doctor | general neurology patient-education sources |
| 7 | التأهيل بعد الجلطة الدماغية | why early, guided rehab matters (awareness only) | stroke rehabilitation guidelines |
| 8 | التواء الكاحل | modern advice beyond "rest only" | ankle sprain CPGs |
| 9 | الكتف المتجمد | phases and patience; see a clinician | frozen shoulder reviews |
| 10 | ماذا يفعل أخصائي العلاج الطبيعي؟ | demystify the first session | professional body materials |
| 11 | المشي: أبسط تمرين للظهر | general activity guidance | WHO physical activity guidelines |
| 12 | الرباط الصليبي: لماذا التأهيل طويل؟ | return-to-sport timeline concept | ACL rehab CPGs |

The reviewer must open and confirm every source; this column is a starting point, not a citation.

## 6. Animation prompts (for AI video/image tools or a motion designer)

Write prompts in English (tools handle it better) and keep text out of the generated frames;
add Arabic captions in the editor. Template:

```
[Shot type], [subject], [style], [colour coding], [motion], [camera], 9:16, no text, no gore, no real person
```

Examples:
- "Medium close-up of a stylised translucent 3D human lower spine, clean medical-illustration
  style, off-white vertebrae, light-blue discs, warm yellow nerve roots, soft studio light;
  one disc gently bulges and a soft orange glow appears where it touches the nerve root;
  slow 20° orbit, 9:16, no text, no gore, no real person."
- "Side view of a simplified human silhouette walking, a warm yellow line traces the sciatic
  nerve from lower back down the leg with a pulsing light signal, calm background in the platform palette,
  smooth loop-free motion, 9:16, no text."
- "Flat 2D infographic animation: phone held at eye level vs. tilted down, neck line changes
  colour from soft red to calm green, minimal style, 9:16, no text."

Label AI-generated visuals per platform rules and record the tool used in the production notes.

## 7. Nebras promo track (فيديوهات ترويج خدمات نبراس)

Separate from awareness clips. Use `core` (umbrella) or the service's own platform palette,
templates T1–T4 in `templates.md`, and prices only from `offers.js`. Ideas that connect
Ali's two worlds without crossing the line:
- "How a physiotherapy clinic stops losing WhatsApp bookings" (Nova demo on a test number, no
  patient chats; audience is the clinic owner, not patients).
- "From paper exercise sheets to a branded exercise-library site" (Nebras web service).
- "A dashboard for a rehab department's KPIs" (sample data labelled «بيانات تجريبية»).
- Academy: "short courses for healthcare teams" (only courses that actually exist).
Rules: business audience, no clinical outcome claims, no hospital names or logos without written
permission, CTA to the public order number 966559950014 or the guide.

## 8. Worked example (academy · 50 s · ar)

**العنوان:** عرق النسا: ماذا يحدث فعلاً؟ · academy · 50s · ar
Goal: education | Audience: adults with back/leg pain (public) | CTA: احفظ وشارك
Objective: المشاهد يعرف أن عرق النسا عَرَض عصبي، وأن الحركة المتدرجة والتقييم المتخصص يساعدان غالباً، ومتى يراجع فوراً.

Hook options:
1. «ألم ينزل من ظهرك لرجلك؟ خلّنا نفهم وش يصير.»
2. «عرق النسا مو عرق… هو عصب!»
3. «هل الراحة في السرير تعالج عرق النسا؟»

| # | Time | Shot / visual | On-screen text | Voice-over | Sound | Color token |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–3 | Silhouette, yellow signal runs down the leg | عرق النسا… مو عرق! | ألم ينزل من ظهرك لرجلك؟ | soft whoosh | primary bg |
| 2 | 3–14 | 3D lower spine orbit (prompt 1) | العصب الوركي: أطول عصب بالجسم | هذا العصب الوركي، يبدأ من أسفل الظهر وينزل للقدم | ambient | surface |
| 3 | 14–26 | Disc bulge + orange glow at nerve root | تهيّج جذر العصب | أحياناً يضغط غضروف أو يهيّج جذر العصب، فيصير الألم أو التنميل على طول مساره | low pulse | accent glow |
| 4 | 26–38 | Person walking, then physio guiding gentle movement (actor, consent) | الحركة المتدرجة تساعد غالباً | الأدلة تشير إن البقاء نشيط قدر المستطاع، مع تقييم أخصائي، يساعد أغلب الحالات على التحسن | light beat | primary |
| 5 | 38–45 | Red-flag card | راجع فوراً إذا: تنميل منطقة السرج · تغيّر التحكم بالبول · ضعف يزداد | لكن إذا عندك هذي العلامات، راجع الطوارئ فوراً | alert tone | danger |
| 6 | 45–50 | Logo card + disclaimer | محتوى توعوي عام ولا يغني عن تقييم المختص | احفظ الفيديو وشاركه مع من يحتاجه | sting | primary + accent |

Caption: عرق النسا عَرَض عصبي، وأغلب الحالات تتحسن مع الحركة المتدرجة والتقييم المتخصص. اعرف علامات الخطر وراجع فوراً عند ظهورها.
محتوى توعوي عام ولا يغني عن تقييم أخصائي العلاج الطبيعي أو الطبيب.
#العلاج_الطبيعي #عرق_النسا #صحة_الظهر #توعية_صحية

Cover text: عرق النسا… مو عرق!

Production notes: sources to verify — NICE NG59 (Low back pain and sciatica in over 16s);
red-flag wording reviewed by a licensed physiotherapist; animation AI-generated (label it);
actor consent form on file; no clinic or patient footage; music from in-app library.
Status: draft → `abdulaziz-qa` rule 9 (scientific review) → Ali's approval.
