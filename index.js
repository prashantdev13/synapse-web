const pkgPath = process.env.PW_PKG_PATH;
const { chromium } = require(pkgPath);
const url = process.argv[2] || 'https://example.com';

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  console.log('URL:', url);
  console.log('TITLE:', await page.title());
  await browser.close();
})();
