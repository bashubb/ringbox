// node render-header.js OUT.png — statyczny header App Store (21:9, 3840×1646, bez napisów)
const { chromium } = require("playwright");
const out = process.argv[2];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell" });
  const p = await b.newPage({ viewport: { width: 1920, height: 823 }, deviceScaleFactor: 2 });
  await p.goto("file://" + __dirname + "/header.html");
  await p.evaluate(() => window.ready);
  await p.screenshot({ path: out });
  await b.close();
})();
