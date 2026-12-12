// Clean the model text for WhatsApp, add Rased's verified opportunities (verbatim, with links), remember the brief.
const TEST_HEADER = ''; // filled only for a one-off test run
const ctx = $('Morning: build context').first().json;
let text = String($json.text || $json.output || '').trim()
  .replace(/\*\*(.+?)\*\*/g, '*$1*')   // WhatsApp bold = single asterisks
  .replace(/^#+\s*/gm, '');
const CLOSE = 'أي من هذه المقترحات نبدأ بتوزيعه على الفريق الآن، أم لديك توجيهات أخرى لليوم؟';
if (!text.startsWith('صباح الخير')) text = 'صباح الخير أستاذ علي، كيف نرتب أولوياتنا اليوم؟\n\n' + text;
const lines = text.split('\n');
let closeLine = lines.length && lines[lines.length - 1].includes('نبدأ بتوزيعه') ? lines.pop() : CLOSE;
let body = lines.join('\n').trim();
if (ctx.rasedDay) {
  body += !ctx.radarOk
    ? '\n\n📡 *رادار الفرص:* تقرير راصد لهذا الأسبوع لم يصل بعد.'
    : ctx.opps.length
      ? '\n\n📡 *رادار الفرص من راصد (هذا الأسبوع)*\n' + ctx.opps.join('\n')
      : '\n\n📡 *رادار الفرص:* لا فرص جديدة مؤكدة هذا الأسبوع.';
}
const message = (TEST_HEADER + body + '\n\n' + closeLine).slice(0, 3400);
// Remember today's brief so "Nova Executive" knows what "الاقتراح 2" means when Ali replies (production runs only).
const sd = $getWorkflowStaticData('global');
sd.lastBrief = { ts: Date.now(), date: ctx.isoDay, text: message };
return [{ json: { message } }];
