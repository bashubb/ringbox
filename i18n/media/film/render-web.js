// node render-web.js OUT.mp4 W H  (LANG_CODE=pl) — web version: keeps the "coming soon" pill, no end fade
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const [out, w, h, crf = "20"] = process.argv.slice(2);
const FPS = 30, SUB = [-0.25, 0, 0.25];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell" });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto("file://" + __dirname + "/film.html?lang=" + (process.env.LANG_CODE || "en"));
  const dur = await p.evaluate(() => window.ready);
  if (process.env.STILL) { await p.evaluate((t) => window.renderReal(t), +process.env.STILL); await p.screenshot({ path: out }); await b.close(); return; }
  const N = Math.round(dur * FPS);
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", String(FPS * SUB.length), "-i", "-",
    "-vf", `tmix=frames=${SUB.length},select='eq(mod(n\\,${SUB.length})\\,${SUB.length - 1})',setpts=N/${FPS}/TB,scale=in_range=pc:out_range=tv:flags=lanczos,format=yuv420p`,
    "-r", String(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", crf, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-an", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = 0; f < N; f++) {
    for (const s of SUB) {
      await p.evaluate((t) => window.renderReal(t), Math.max(0, (f + s) / FPS));
      const buf = await p.screenshot({ type: "jpeg", quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    }
  }
  ff.stdin.end(); await new Promise((r) => ff.on("close", r)); await b.close(); console.log("done", out);
})();
