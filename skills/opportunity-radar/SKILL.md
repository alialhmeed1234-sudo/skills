---
name: opportunity-radar
description: Use for the weekly opportunity radar (رادار الفرص) that rased-analyst runs for Ali - professional opportunities, grants, tenders, conferences and consulting roles in healthcare management, physiotherapy/rehabilitation and business development in Saudi Arabia (Riyadh and Eastern Province), verified with sources and formatted for Nova's morning brief.
license: Proprietary (Nebras). Internal use only.
---

# Weekly Opportunity Radar (رادار الفرص الأسبوعي)

Owner: `rased-analyst`. Consumer: Nova's executive morning brief (07:30 WhatsApp to Ali) and Ali.
Purpose: every week, find the few opportunities that are actually worth Ali's time across his
two tracks, with a link for each and an honest verification status.

## 1. Ali's two tracks (match against these)

| Track | Fits | Examples |
| --- | --- | --- |
| A · Healthcare / physiotherapy management | head of a physiotherapy department | leadership or consulting roles in rehab services, quality/accreditation projects, rehab-centre setup, CPD-accredited conferences and courses, research grants on rehabilitation or health services, awards |
| B · Nebras business development | owner of a digital-services business | government/semi-government tenders for websites, automation, e-learning, dashboards, health-tech or RCM services; SME programmes, accelerators and grants; partnership calls |

Geography: Riyadh and the Eastern Province first (Dammam, Khobar, Dhahran, Jubail, Al-Ahsa),
then Kingdom-wide remote or online. Ignore opportunities outside Saudi Arabia unless online and
clearly relevant.

## 2. Weekly run (Sunday morning, Riyadh time)

1. **Search** the sources in `references/sources.md` with WebSearch/WebFetch, Arabic and English
   queries (query bank in the same file). Look back 10 days to cover overlap.
2. **Open every candidate page.** No item from a search snippet alone.
3. **Extract**: title, organiser, track (A/B), type (job · consulting · tender · grant ·
   conference/CPD · programme · partnership), city, deadline (exact date or "not stated"),
   eligibility in one line, link.
4. **Verify** and label each item:
   - `verified` — seen on the organiser's official site or official platform (gov.sa, edu.sa,
     med.sa, Etimad, Jadarat, the organiser's own careers page), deadline in the future.
   - `unverified` — only seen on an aggregator, news article or social post; say where.
   - Drop: expired, outside Saudi Arabia, needs a licence or classification Ali clearly lacks
     (say so if it is a near miss), or behind a login you could not open (list under "gaps").
5. **Score** 1–5 for fit (track match × seniority × location × deadline reachable). Keep score ≥ 3.
6. **Write** `reports/radar/YYYY-Www.md` (human report) and `reports/radar/latest.json` (for Nova).
7. Hand to `abdulaziz-qa` only if something will be sent outside; the brief to Ali needs no QA gate.

## 3. Output: human report `reports/radar/YYYY-Www.md`

```
# رادار الفرص · الأسبوع YYYY-Www · (تاريخ التشغيل)
الخلاصة: n فرص (A: x · B: y) · أقرب موعد نهائي: ...

## أبرز 3
1. [العنوان](الرابط) — الجهة · المدينة · النوع · آخر موعد: YYYY-MM-DD · verified
   لماذا تناسبك: سطر واحد. الخطوة التالية: سطر واحد.
...
## كل الفرص
| # | المسار | النوع | العنوان | الجهة | المدينة | آخر موعد | التحقق | الملاءمة | الرابط |
## فجوات هذا الأسبوع
- مصادر لم تُفتح (تسجيل دخول / حجب) وما الذي قد يفوت بسببها.
```

## 4. Output for Nova: `reports/radar/latest.json`

Nova (n8n) reads this file or the same object passed through a webhook, and puts at most the
top 3 items in the morning brief, one line each. Keep every string short and in Arabic.

```json
{
  "week": "2026-W50",
  "generated_at": "2026-12-13T05:00:00+03:00",
  "summary_ar": "5 فرص هذا الأسبوع: 2 صحية و3 أعمال. أقرب موعد 2026-12-18.",
  "items": [
    {
      "rank": 1,
      "track": "A",
      "type": "conference",
      "title_ar": "...",
      "organiser": "...",
      "city": "Riyadh",
      "deadline": "2026-12-18",
      "status": "verified",
      "fit": 5,
      "why_ar": "سطر واحد",
      "next_step_ar": "سطر واحد",
      "url": "https://..."
    }
  ],
  "gaps_ar": ["..."]
}
```
Line format Nova uses in the brief:
`🎯 [A] <title_ar> — <organiser>، <city>، آخر موعد <deadline> (<status>)`
If `items` is empty, Nova says: «لا فرص جديدة مؤكدة هذا الأسبوع.» Never fill the gap with guesses.

## 5. Rules

- **No invention.** Every item has a working link opened this week. Dates exactly as published.
- **Honest about gaps.** LinkedIn, Etimad tender details and some portals need a login; list
  them under gaps rather than guessing what they contain.
- **No applying or contacting.** The radar only reports; Ali decides. No messages to organisers.
- **Privacy.** No personal data of other people (recruiters' phone numbers etc.) in the files.
- **Healthcare context:** opportunities for Ali as a manager or consultant; nothing that involves
  patient data or individual patient care advertising.
- Keep the report short: top 3 first, at most 15 items in total.
