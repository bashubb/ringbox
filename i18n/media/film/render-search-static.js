// LANG_CODE=pl node render-search-static.js OUT.png PHONE.png [W H SCALE]
// Statyczny asset wyników wyszukiwania: 3:2, domyślnie 1620×1080 × 2.3704 = 3840×2560, PNG bez alfy.
const { chromium } = require("playwright");
const [out, phone, w = "1620", h = "1080", scale = "2.3703704"] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell" });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +scale });
  await p.goto("file://" + __dirname + "/search-static.html?lang=" + (process.env.LANG_CODE || "en") + "&phone=" + encodeURIComponent("file://" + require("path").resolve(phone)));
  await p.evaluate(() => window.ready);
  await p.waitForFunction(() => document.getElementById("phone").complete);
  await p.screenshot({ path: out, type: "png" });
  await b.close();
})();
