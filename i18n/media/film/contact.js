// node contact.js OUT_DIR [lang …] — arkusz klatek kontrolnych na język (QA tłumaczeń i zawijania)
const { chromium } = require("playwright");
const fs = require("fs");
const [out, ...langs] = process.argv.slice(2);
// czasy filmu (nie rzeczywiste): sceny w stanie ustalonym
const T = [1.9, 3.45, 4.95, 6.5, 8.3, 9.7, 12.5, 14.4, 15.9, 18.2];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell" });
  fs.mkdirSync(out, { recursive: true });
  for (const lang of langs) {
    const p = await b.newPage({ viewport: { width: 1620, height: 1080 }, deviceScaleFactor: 0.3 });
    await p.goto("file://" + __dirname + "/film.html?lang=" + lang);
    await p.addStyleTag({ content: ".cta { display: none !important; }" });
    await p.evaluate(() => window.ready);
    for (const t of T) { await p.evaluate((t) => window.render(t), t); await p.screenshot({ path: `${out}/${lang}-${t}.png` }); }
    await p.close();
  }
  await b.close();
})();
