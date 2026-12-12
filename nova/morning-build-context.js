// Morning brief context (07:30 Riyadh). Builds the prompt for "Nova Morning Brief".
// Privacy: no patient data is read or written here; suggestions are department management + general awareness only.
const RASED_DAY = 0; // 0 = الأحد: يوم إدراج رادار الفرص من راصد
const now = new Date();
const fmt = (o) => new Intl.DateTimeFormat('ar-SA-u-ca-gregory-nu-latn', { timeZone: 'Asia/Riyadh', ...o }).format(now);
const isoDay = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Riyadh' }).format(now); // YYYY-MM-DD
const wd = new Date(isoDay + 'T12:00:00Z').getUTCDay();
const dayIdx = Math.floor(Date.parse(isoDay + 'T00:00:00Z') / 86400000);

// Rotating focus hints so the 3 suggestions change every day (the model writes the actual ideas).
const DEPT = [
  'رفع كفاءة الجلسات أو تقليل وقت الانتظار في القسم',
  'فكرة فيديو قصير توعوي عام للمرضى (وقاية، وضعيات صحيحة، تمارين منزلية عامة) يكتبه سدن ومجد ويدققه عبدالعزيز',
  'مراجعة مؤشرات القسم بأرقام مجمّعة بلا هوية (الحضور، الإلغاء، وقت الانتظار، رضا المراجعين) بلوحة يبنيها ريان أو تقرير من راصد',
  'تدريب قصير للفريق أو جلسة تطوير مهني داخلية',
  'تخصيص وقت لرصد مؤتمرات وورش واعتمادات مهنية في التأهيل (دون ذكر فعالية بعينها إلا من قائمة راصد)',
  'تحسين نموذج أو إجراء عمل داخلي في القسم (استقبال، توثيق، تسليم بين المناوبات)',
];
const NEBRAS = [
  'حملة لجذب عملاء جدد لإحدى باقات نبراس (سدن للمحتوى، نوفا للمبيعات)',
  'متابعة العملاء المحتملين والمبيعات المعلقة دون إزعاج (راصد يلخص، ثابت يجهز عروض الأسعار)',
  'فكرة منتج رقمي جديد',
  'شراكة استراتيجية مع جهة سعودية مناسبة',
  'تحسين موقع نبراس أو محتواه في البحث والذكاء الاصطناعي (ريان وسدن)',
  'منتج يربط خبرة علي في العلاج الطبيعي بنبراس (دورة في أكاديمية نبراس، لعبة تأهيلية من Play Forge، أو خدمة أتمتة لعيادات التأهيل)',
];
const pick = (arr, k) => [arr[(dayIdx * 2 + k) % arr.length], arr[(dayIdx * 2 + k + 1) % arr.length]];
const deptHints = pick(DEPT, 0), nebrasHints = pick(NEBRAS, 3);

// Rased weekly radar (skills PR #18, skills/opportunity-radar): reports/radar/latest.json on main,
// fetched by "Morning: read Rased radar". Sunday only, top 3, shown verbatim; never filled with guesses.
let opps = [];
let radarOk = false;
if (wd === RASED_DAY) {
  const r = $input.first()?.json || {};
  const fresh = !isNaN(Date.parse(r.generated_at)) && Date.now() - Date.parse(r.generated_at) < 8 * 86400000;
  if (fresh && Array.isArray(r.items)) {
    radarOk = true;
    opps = r.items.slice().sort((x, y) => (x.rank || 99) - (y.rank || 99)).slice(0, 3)
      .map(i => `🎯 [${i.track || '?'}] ${i.title_ar || ''} — ${i.organiser || ''}، ${i.city || ''}، آخر موعد ${i.deadline || 'غير محدد'} (${i.status || 'unverified'})${i.url ? '\n   ' + i.url : ''}`);
  }
}

const prompt = `اكتبي الآن موجز الصباح لعلي (رسالة واتساب واحدة، أقل من 900 حرف) بهذا الترتيب بالضبط:
السطر 1: صباح الخير أستاذ علي، كيف نرتب أولوياتنا اليوم؟
السطر 2: ${fmt({ weekday: 'long' })} ${fmt({ day: 'numeric', month: 'long' })}
ثم عنوان "🩺 *قسم العلاج الطبيعي*" تحته اقتراح أو اثنان.
ثم عنوان "🚀 *منصة نبراس*" تحته اقتراح أو اثنان.
المجموع 3 اقتراحات بالضبط مرقّمة 1 و2 و3 عبر المسارين. كل اقتراح سطران كحد أقصى: الفكرة العملية + من يتولاها من الفريق (سدن، ريان، مجد، راصد، ثابت، عبدالعزيز). اربطي بين الخبرتين في اقتراح واحد على الأقل متى كان ذلك طبيعياً.
السطر الأخير: أي من هذه المقترحات نبدأ بتوزيعه على الفريق الآن، أم لديك توجيهات أخرى لليوم؟

محاور مقترحة لليوم (اختاري منها أو قريباً منها):
- القسم: ${deptHints.join(' / ')}
- نبراس: ${nebrasHints.join(' / ')}

قواعد صارمة:
- لا تخترعي أي أرقام أو نسب أو أخبار أو أسماء مؤتمرات أو جهات أو تواريخ أو عملاء. اقترحي أفعالاً، لا حقائق.
- لا بيانات مرضى إطلاقاً؛ محتوى المرضى توعوي عام فقط ويمر على عبدالعزيز قبل النشر.
- التغليظ بنجمة واحدة *هكذا* فقط. لا تكتبي شيئاً قبل السطر الأول ولا بعد السطر الأخير.`;

return [{ json: { prompt, isoDay, rasedDay: wd === RASED_DAY, radarOk, opps } }];
