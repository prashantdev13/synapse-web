const pkgPath = process.env.PW_PKG_PATH;
const { chromium } = require(pkgPath);
const url = process.argv[2] || 'https://example.com';

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  const title = await page.title();
  const snippet = await page.evaluate(() =>
    (document.body?.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 220)
  );
  console.log('URL:', url);
  console.log('TITLE:', title);
  console.log('SNIPPET:', snippet);
  await browser.close();
})();
