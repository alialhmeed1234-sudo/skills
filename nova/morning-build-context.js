// Morning brief context (07:30 Riyadh). Reads: Rased radar, Nova_Executive_Memory, Nova_Followups (orders).
// Privacy: no patient data is read or written; orders are summarised as counts only.
const RASED_DAY = 0; // 0 = الأحد: يوم إدراج رادار الفرص من راصد
const now = new Date();
const fmt = (o) => new Intl.DateTimeFormat('ar-SA-u-ca-gregory-nu-latn', { timeZone: 'Asia/Riyadh', ...o }).format(now);
const isoDay = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Riyadh' }).format(now); // YYYY-MM-DD
const wd = new Date(isoDay + 'T12:00:00Z').getUTCDay();
const dayIdx = Math.floor(Date.parse(isoDay + 'T00:00:00Z') / 86400000);
const rows = (name) => { try { return $(name).all().map(i => i.json).filter(r => r && Object.keys(r).length); } catch (e) { return []; } };
const daysAgo = (d) => { const t = Date.parse(d); return isNaN(t) ? 999 : (Date.now() - t) / 86400000; };

// 1) Executive memory: open goals/projects + suggestions of the last 14 days (to avoid repeats)
const mem = rows('Morning: read exec memory');
const open = mem.filter(r => /goal|project|decision/.test(r.type || '') && !/done|rejected|cancel/i.test(r.status || ''))
  .slice(-12).map(r => `- [${r.type}/${r.track || '-'}] ${r.title}${r.details ? ': ' + String(r.details).slice(0, 120) : ''} (${r.status || 'open'})`);
const recentSugg = mem.filter(r => r.type === 'suggestion' && daysAgo(r.date) <= 14).slice(-12).map(r => `- ${r.title}`);

// 2) Orders (WhatsApp clients tracked in Nova_Followups), last 7 days, counts only
const fol = rows('Morning: read orders').filter(r => r.chat_id && daysAgo(r.first_msg_at) <= 7);
const cnt = (s) => fol.filter(r => r.status === s).length;
const orders = fol.length
  ? `🛒 طلبات نبراس (آخر 7 أيام): ${fol.length} محادثة طلب، ${cnt('pending_payment')} بانتظار الدفع، ${cnt('followup_sent')} أُرسلت لها متابعة، ${cnt('paid')} مدفوعة.`
  : '🛒 طلبات نبراس (آخر 7 أيام): لا توجد طلبات جديدة مسجلة.';

// 3) Rased weekly radar (Sunday only), shown verbatim, never filled with guesses
let opps = [], radarOk = false;
if (wd === RASED_DAY) {
  const r = rows('Morning: read Rased radar')[0] || {};
  const fresh = !isNaN(Date.parse(r.generated_at)) && Date.now() - Date.parse(r.generated_at) < 8 * 86400000;
  if (fresh && Array.isArray(r.items)) {
    radarOk = true;
    opps = r.items.slice().sort((x, y) => (x.rank || 99) - (y.rank || 99)).slice(0, 3)
      .map(i => `🎯 [${i.track || '?'}] ${i.title_ar || ''} — ${i.organiser || ''}، ${i.city || ''}، آخر موعد ${i.deadline || 'غير محدد'} (${i.status || 'unverified'})${i.url ? '\n   ' + i.url : ''}`);
  }
}

// Rotating angles so ideas vary daily (the model writes the actual idea)
const PHYSIO = ['رفع كفاءة الجلسات أو تقليل وقت الانتظار', 'محتوى توعوي ثلاثي الأبعاد أو ريلز يشرح إصابة شائعة بأسلوب مبسط', 'أتمتة تجربة المراجعين بلا بيانات مرضى (تذكير، استبيان رضا مجمّع)', 'لوحة مؤشرات القسم بأرقام مجمّعة', 'تدريب قصير للفريق أو تطوير مهني', 'تحسين إجراء داخلي (استقبال، توثيق، تسليم مناوبات)'];
const NEBRAS = ['حملة لجذب عملاء جدد لإحدى الباقات', 'متابعة الطلبات المعلقة دون إزعاج', 'خدمة رقمية موجهة للمراكز الصحية والعيادات', 'شراكة استراتيجية مع جهة سعودية', 'محتوى للموقع أو المدونة يجلب بحثاً عضوياً', 'منتج رقمي جديد في أكاديمية نبراس أو Play Forge'];

const prompt = `أنتِ نوفا، مديرة أعمال علي الاستباقية. اكتبي محتوى موجز الصباح ليوم ${fmt({ weekday: 'long' })} ${fmt({ day: 'numeric', month: 'long' })}.

الذاكرة التنفيذية (أهداف ومشاريع مفتوحة):
${open.join('\n') || '- (لا شيء مسجل بعد)'}

اقتراحات طُرحت خلال آخر 14 يوماً (لا تكرريها):
${recentSugg.join('\n') || '- (لا شيء)'}

${orders}

زاوية اليوم المقترحة: القسم: ${PHYSIO[dayIdx % PHYSIO.length]} / نبراس: ${NEBRAS[(dayIdx + 2) % NEBRAS.length]}

أعيدي JSON فقط بدون أي نص آخر، بهذه المفاتيح:
{"priority": "أهم أولوية معلّقة من الذاكرة أعلاه في جملة واحدة مع الخطوة التالية. إن كانت الذاكرة فارغة فاكتبي: لا توجد أولوية مسجلة بعد؛ أخبرني بأهم هدف لهذا الأسبوع لأسجله.",
 "physio": "اقتراح عملي مبتكر لتطوير قسم العلاج الطبيعي اليوم في سطرين كحد أقصى، مع من يتولاه من الفريق",
 "physio_title": "عنوان قصير للاقتراح (5 كلمات)",
 "nebras": "اقتراح عملي لزيادة مبيعات أو انتشار منصة نبراس اليوم في سطرين كحد أقصى، مع من يتولاه، ويستحسن أن يستثمر خبرة علي في العلاج الطبيعي",
 "nebras_title": "عنوان قصير للاقتراح (5 كلمات)"}

قواعد صارمة: لا تخترعي أرقاماً أو نسباً أو أخباراً أو أسماء جهات أو مؤتمرات أو تواريخ. لا بيانات مرضى إطلاقاً. أي محتوى طبي يمر على عبدالعزيز. الفريق: سدن، ريان، مجد، راصد، ثابت، عبدالعزيز.`;

return [{ json: { prompt, isoDay, dateLine: `${fmt({ weekday: 'long' })} ${fmt({ day: 'numeric', month: 'long' })}`, orders, rasedDay: wd === RASED_DAY, radarOk, opps } }];
