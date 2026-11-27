@app.get("/", response_class=HTMLResponse)
async def home():
    wa_target = MY_PHONE if MY_PHONE else "966550298556"
    html = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>منصة نبراس | وجهة للابتكار والتدريب</title>
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --accent: #10b981;
      --accent-hover: #059669;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: Tahoma, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.7;
    }
    header {
      padding: 44px 20px 32px;
      text-align: center;
      background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
      border-bottom: 1px solid #334155;
    }
    .badge {
      display: inline-block;
      background: rgba(16, 185, 129, 0.15);
      color: var(--accent);
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: bold;
      margin-bottom: 14px;
    }
    h1 { font-size: 26px; margin-bottom: 12px; }
    header p { color: var(--muted); max-width: 640px; margin: 0 auto 22px; font-size: 15px; }
    .cta-group { display: flex; flex-wrap: wrap; justify-content: center; gap: 12px; }
    .btn {
      display: inline-block;
      padding: 12px 22px;
      border-radius: 10px;
      font-weight: bold;
      text-decoration: none;
      font-size: 14px;
    }
    .btn-primary { background: var(--accent); color: #ffffff; }
    .btn-primary:hover { background: var(--accent-hover); }
    .btn-secondary { background: #334155; color: #f8fafc; }
    .container { max-width: 1020px; margin: 0 auto; padding: 32px 20px 84px; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
      gap: 18px;
    }
    .card {
      background: var(--card);
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .card h3 { font-size: 17px; margin-bottom: 8px; color: #ffffff; }
    .card p { color: var(--muted); font-size: 14px; margin-bottom: 14px; }
    .price { font-size: 14px; font-weight: bold; color: var(--accent); margin-bottom: 12px; }
    .card a {
      text-align: center;
      background: #0f172a;
      color: #f8fafc;
      border: 1px solid #475569;
      padding: 10px;
      border-radius: 8px;
      text-decoration: none;
      font-size: 13px;
      font-weight: bold;
    }
    footer {
      text-align: center;
      padding: 20px 16px 88px;
      color: var(--muted);
      font-size: 13px;
      border-top: 1px solid #1e293b;
    }
    .wa-float {
      position: fixed;
      bottom: 18px;
      left: 18px;
      z-index: 9999;
      background: #25D366;
      color: #ffffff;
      padding: 12px 18px;
      border-radius: 50px;
      font-weight: bold;
      font-size: 14px;
      text-decoration: none;
      box-shadow: 0 6px 20px rgba(37, 211, 102, 0.35);
    }
  </style>
</head>
<body>
  <header>
    <span class="badge">منصة نبراس • وجهة للابتكار والتدريب</span>
    <h1>تعلّم تفاعلي، ألعاب تدريبية مخصصة، وحلول أتمتة ذكية</h1>
    <p>نحوّل التدريب والخدمات الرقمية إلى تجربة تطبيقية متكاملة بشهادات معتمدة، ألعاب تفاعلية عبر Play Forge، وخدمة عملاء آلية عبر واتساب مع الدفع المباشر والتقسيط عبر تمارا.</p>
    <div class="cta-group">
      <a class="btn btn-primary" href="https://wa.me/__WA_TARGET__?text=%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%D9%8A%D9%83%D9%85%D8%8C%20%D8%B2%D8%B1%D8%AA%20%D9%85%D9%86%D8%B5%D8%A9%20%D9%86%D8%A8%D8%B1%D8%A7%D8%B3%20%D9%88%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%A7%D9%84%D8%A7%D8%B3%D8%AA%D9%81%D8%B3%D8%A7%D8%B1." target="_blank">ابدأ المحادثة مع نوفا عبر واتساب</a>
      <a class="btn btn-secondary" href="https://www.instagram.com/nebras_academy2030" target="_blank">حساب إنستغرام الرسمي</a>
    </div>
  </header>

  <main class="container">
    <div class="grid">
      <div class="card">
        <div>
          <h3>التدريب الأونلاين المعتمد بشهادات</h3>
          <p>برامج تدريبية تطبيقية أونلاين بمحتوى معتمد، إدارة كاملة للدعوات واستقطاب المتدربين، وشهادات إتمام برقم تحقق تسلسلي.</p>
        </div>
        <div>
          <div class="price">يبدأ من 290 ريال للمتدرب • باقات خاصة للجهات</div>
          <a href="https://wa.me/__WA_TARGET__?text=%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%A7%D9%84%D8%A7%D8%B3%D8%AA%D9%81%D8%B3%D8%A7%D8%B1%20%D8%B9%D9%86%20%D8%A7%D9%84%D8%AA%D8%AF%D8%B1%D9%8A%D8%A8%20%D8%A7%D9%84%D8%A3%D9%88%D9%86%D9%84%D8%A7%D9%8A%D9%86%20%D9%88%D8%A7%D9%84%D8%B4%D9%87%D8%A7%D8%AF%D8%A7%D8%AA." target="_blank">اطلب تفاصيل البرامج</a>
        </div>
      </div>

      <div class="card">
        <div>
          <h3>استوديو Play Forge للألعاب التعليمية</h3>
          <p>تصميم ألعاب تعليمية وتدريبية تفاعلية مخصصة بهوية مدرستك أو مركزك التدريبي مع تقارير أداء المتدربين.</p>
        </div>
        <div>
          <div class="price">تبدأ الباقات من 1,490 ريال (متاح تقسيط تمارا)</div>
          <a href="https://wa.me/__WA_TARGET__?text=%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%AA%D8%B5%D9%85%D9%8A%D9%85%20%D9%84%D8%B9%D8%A8%D8%A9%20%D8%AA%D8%B9%D9%84%D9%8A%D9%85%D9%8A%D8%A9%20%D8%B9%D8%A8%D8%B1%20Play%20Forge." target="_blank">اطلب لعبتك التفاعلية</a>
        </div>
      </div>

      <div class="card">
        <div>
          <h3>أتمتة المبيعات وخدمة العملاء (وجهة)</h3>
          <p>ربط واتساب منشأتك بنظام رد آلي ذكي 24/7، إرسال روابط الدفع والإيصالات الرسمية، وتوثيق الطلبات تلقائياً.</p>
        </div>
        <div>
          <div class="price">باقة الإطلاق تبدأ من 1,800 ريال</div>
          <a href="https://wa.me/__WA_TARGET__?text=%D8%A3%D8%B1%D8%BA%D8%A8%20%D9%81%D9%8A%20%D8%AA%D9%81%D8%B9%D9%8A%D9%84%20%D8%A3%D8%AA%D9%85%D8%AA%D8%A9%20%D8%A7%D9%84%D9%88%D8%A7%D8%AA%D8%B3%D8%A7%D8%A8%20%D9%84%D9%85%D8%B4%D8%B1%D9%88%D8%B9%D9%8A." target="_blank">فعّل نظامك الآن</a>
        </div>
      </div>
    </div>
  </main>

  <footer>
    جميع الحقوق محفوظة © منصة نبراس &amp; وجهة • الدفع الإلكتروني متاح عبر مدى / Apple Pay / تمارا
  </footer>

  <a class="wa-float" href="https://wa.me/__WA_TARGET__?text=%D8%A7%D9%84%D8%B3%D9%84%D8%A7%D9%85%20%D8%B9%D9%84%D9%8A%D9%83%D9%85%D8%8C%20%D8%B2%D8%B1%D8%AA%20%D9%85%D9%86%D8%B5%D8%A9%20%D9%86%D8%A8%D8%B1%D8%A7%D8%B3." target="_blank">تواصل عبر واتساب</a>
</body>
</html>"""
    return HTMLResponse(content=html.replace("__WA_TARGET__", wa_target))
