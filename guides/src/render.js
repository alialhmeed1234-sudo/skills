const { chromium } = require('playwright');
(async () => {
  const [,, html, pdf, png] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: pdf, format: 'A4', printBackground: true, preferCSSPageSize: true });
  if (png) { await p.setViewportSize({width: 794, height: 1123}); 
    const pages = await p.$$('.page'); for (let i=0;i<pages.length;i++) await pages[i].screenshot({path: `${png}-${i+1}.png`}); }
  // overflow check
  const over = await p.$$eval('.page', ps => ps.map((e,i)=>{const f=e.querySelector('.foot'); const kids=[...e.children].filter(c=>c!==f && !c.classList.contains('bar')); const maxB=Math.max(...kids.map(c=>c.getBoundingClientRect().bottom)); const fTop=f?f.getBoundingClientRect().top:e.getBoundingClientRect().bottom; return [i+1, Math.round(fTop-maxB)];}));
  console.log('gap above footer (px):', JSON.stringify(over));
  await b.close();
})();
