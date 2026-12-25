// node render-search.js OUT.mp4 [W H SCALE]
// Header strony produktu (21:9, 3840×1646): node render-search.js OUT.mp4 1920 823 2
// Język filmu: LANG_CODE=pl (domyślnie en), teksty w strings.js
// Podgląd jednej klatki: STILL=<sekundy> node render-search.js OUT.png [W H SCALE]
// Assety App Store (wyniki wyszukiwania 3:2, header 21:9): ten sam film co na stronie
// (domyślnie 1620×1080 × 2.3704 = 3840×2560), 30 fps, bez dźwięku, w pętli.
// Różnice względem wersji ze strony: bez pigułki „Coming soon to the App Store" i wygaszenie
// do koloru otwarcia (#f4f2ed) w ostatnich 0.5 s, żeby pętla zaczynała się czysto.
// Każda klatka to 3 podklatki (jak render.js + blend.py), mieszane w ffmpeg (tmix).
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const [out, w = "1620", h = "1080", scale = "2.3703704"] = process.argv.slice(2);
const FPS = 30, SUB = [-0.25, 0, 0.25], FADE = 0.5;
(async () => {
  const b = await chromium.launch({ executablePath: process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell" });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +scale });
  await p.goto("file://" + __dirname + "/film.html?lang=" + (process.env.LANG_CODE || "en"));
  await p.addStyleTag({ content: ".cta { display: none !important; }" });
  const dur = await p.evaluate(() => window.ready);
  await p.evaluate(() => {
    const o = document.createElement("div");
    o.id = "fade"; o.style.cssText = "position:absolute;inset:0;background:#f4f2ed;opacity:0;pointer-events:none;z-index:99";
    document.body.appendChild(o);
  });
  if (process.env.STILL) {
    await p.evaluate((t) => window.renderReal(t), +process.env.STILL);
    await p.screenshot({ path: out });
    await b.close();
    return;
  }
  const N = Math.round(dur * FPS);
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", String(FPS * SUB.length), "-i", "-",
    "-vf", `tmix=frames=${SUB.length},select='eq(mod(n\\,${SUB.length})\\,${SUB.length - 1})',setpts=N/${FPS}/TB,scale=in_range=pc:out_range=tv:flags=lanczos,format=yuv420p`,
    "-r", String(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-an", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = 0; f < N; f++) {
    for (const s of SUB) {
      const t = Math.max(0, (f + s) / FPS);
      await p.evaluate(([t, dur, FADE]) => {
        window.renderReal(t);
        document.getElementById("fade").style.opacity = String(Math.min(1, Math.max(0, (t - (dur - FADE)) / FADE)));
      }, [t, dur, FADE]);
      const buf = await p.screenshot({ type: "jpeg", quality: 96 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    }
    if (f % 60 === 0) console.log(f, "/", N);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on("close", r));
  await b.close();
  console.log("done", out);
})();
