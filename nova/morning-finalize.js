// Compose the WhatsApp brief deterministically from the model's JSON, remember it, and prepare memory rows.
const ctx = $('Morning: build context').first().json;
const raw = String($json.text || $json.output || '');
let j = {};
try { j = JSON.parse(raw.slice(raw.indexOf('{'), raw.lastIndexOf('}') + 1)); } catch (e) { j = {}; }
const clean = (s, d) => String(s || d).replace(/\*\*(.+?)\*\*/g, '*$1*').trim();
const priority = clean(j.priority, 'لا توجد أولوية مسجلة بعد؛ أخبرني بأهم هدف لهذا الأسبوع لأسجله.');
const physio = clean(j.physio, 'خصّص 20 دقيقة اليوم لمراجعة أبرز ما يعيق كفاءة الجلسات، وأجهز لك قالباً بسيطاً لجمعه (ريان).');
const nebras = clean(j.nebras, 'نجهز اليوم منشوراً واحداً يعرّف بخدمات نبراس للعيادات ومراكز التأهيل (سدن) وترسله لعملائك الحاليين بموافقتك.');
let msg = `☀ *موجز واقتراحات مديرة أعمالك اليوم*\n${ctx.dateLine}\n\n📌 *أهم أولوية معلّقة:*\n${priority}\n\n${ctx.orders}\n\n1️⃣ 🩺 *قسم العلاج الطبيعي:*\n${physio}\n\n2️⃣ 🚀 *منصة نبراس:*\n${nebras}`;
if (ctx.rasedDay) {
  msg += !ctx.radarOk ? '\n\n📡 *رادار الفرص:* تقرير راصد لهذا الأسبوع لم يصل بعد.'
    : ctx.opps.length ? '\n\n📡 *رادار الفرص من راصد (هذا الأسبوع)*\n' + ctx.opps.join('\n')
    : '\n\n📡 *رادار الفرص:* لا فرص جديدة مؤكدة هذا الأسبوع.';
}
msg += '\n\nأي اقتراح نبدأ بتنفيذه الآن (1 أم 2)؟';
const message = msg.slice(0, 3400);
// So Nova Executive understands "1" / "2" when Ali replies (production runs only)
$getWorkflowStaticData('global').lastBrief = { ts: Date.now(), date: ctx.isoDay, text: message };
const memRows = [
  { date: ctx.isoDay, type: 'suggestion', track: 'physio', title: clean(j.physio_title, 'اقتراح القسم'), details: physio.slice(0, 300), status: 'proposed', source: 'nova-morning' },
  { date: ctx.isoDay, type: 'suggestion', track: 'nebras', title: clean(j.nebras_title, 'اقتراح نبراس'), details: nebras.slice(0, 300), status: 'proposed', source: 'nova-morning' },
];
return [{ json: { message, memRows } }];
