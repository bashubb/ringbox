#!/usr/bin/env python3
"""Buduje wersje językowe strony Ringboxa z angielskich stron w docs/.

Źródłem jest angielski HTML (docs/index.html, privacy, support). Napisy są
wyciągane tak samo jak w extract.py, a tłumaczenia leżą w i18n/<kod>.py
(słownik T: numer napisu z en.json -> tekst). Brak tłumaczenia = zostaje angielski.

    python3 i18n/build.py            # zapisuje docs/<kod>/..., sitemap.xml i hreflang w stronach angielskich
    python3 i18n/build.py --check    # tylko raport (braki, nieznane napisy), nic nie zapisuje

Angielskich stron nie ruszamy poza blokami między znacznikami <!--i18n-...-->.
"""
import html, importlib.util, json, os, posixpath, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DOCS = os.path.join(ROOT, "docs")
BASE = "https://bashubb.com/ringbox/"
PAGES = {"index.html": "", "privacy/index.html": "privacy/", "support/index.html": "support/"}
# katalog, atrybut lang, nazwa własna języka
LANGS = [
    ("de", "de", "Deutsch"), ("es", "es", "Español"), ("fr", "fr", "Français"),
    ("it", "it", "Italiano"), ("ja", "ja", "日本語"), ("ko", "ko", "한국어"),
    ("pl", "pl", "Polski"), ("pt-br", "pt-BR", "Português (Brasil)"),
]
EN = ("", "en", "English")
ALL = [EN] + LANGS

sys.path.insert(0, ROOT + "/i18n")
from extract import segments  # noqa: E402

EN_STRINGS = json.load(open(ROOT + "/i18n/en.json", encoding="utf-8"))
INDEX = {t: i for i, t in enumerate(EN_STRINGS)}
MARK = re.compile(r"\n?[ \t]*<!--i18n-(head|langs)-->.*?<!--/i18n-\1-->", re.S)
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
DETAILS = re.compile(r"<details><summary>(.*?)<svg.*?</svg></summary><div>(.*?)</div></details>", re.S)


def load(dirname):
    path = os.path.join(ROOT, "i18n", dirname + ".py")
    spec = importlib.util.spec_from_file_location("t_" + dirname.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def page_url(dirname, sub):
    return BASE + (dirname + "/" if dirname else "") + sub


def rel(from_dir, to_dir, sub):
    """Względny adres do strony sub w katalogu językowym to_dir, patrząc ze strony w from_dir."""
    to = posixpath.join(to_dir, sub).rstrip("/") or "."
    start = from_dir.rstrip("/") or "."
    r = posixpath.relpath(to, start)
    return ("./" if r == "." else r + "/")


def plain(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()


def head_block(sub):
    out = ["<!--i18n-head-->"]
    for d, code, _ in ALL:
        out.append(f'<link rel="alternate" hreflang="{code}" href="{page_url(d, sub)}">')
    out.append(f'<link rel="alternate" hreflang="x-default" href="{page_url("", sub)}">')
    out.append("<!--/i18n-head-->")
    return "\n".join(out)


def langs_block(cur_dir, sub, depth_dir):
    """Wybór języka w stopce (styl .footer .langs jest już w landing.css).
    depth_dir: katalog strony względem docs/ (np. 'de/privacy', 'privacy' albo '')."""
    items = []
    for d, code, name in ALL:
        cur = ' aria-current="true"' if d == cur_dir else ""
        items.append(f'<a lang="{code}" hreflang="{code}" href="{rel(depth_dir, d, sub)}"{cur}>{name}</a>')
    return '<!--i18n-langs-->\n    <nav class="langs">' + "".join(items) + "</nav>\n    <!--/i18n-langs-->"


def translate_text(src, T, warn, label):
    for s, e, t in reversed(segments(src)):
        i = INDEX.get(t)
        if i is None:
            warn.append(f"{label}: napis spoza en.json: {t[:60]!r}")
            continue
        if i not in T:
            continue
        new = T[i]
        if src[s - 1] == '"':
            new = new.replace('"', "&quot;")
        src = src[:s] + new + src[e:]
    return src


def fix_jsonld(src, dirname, code, sub, T):
    def one(m):
        try:
            data = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        kind = data.get("@type")
        if kind == "SoftwareApplication":
            data["url"] = page_url(dirname, "")
            d = data.get("description")
            if d in INDEX and INDEX[d] in T:
                data["description"] = T[INDEX[d]]
            data["inLanguage"] = code
        elif kind == "FAQPage":
            data["mainEntity"] = [
                {"@type": "Question", "name": plain(q),
                 "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                for q, a in DETAILS.findall(src)
            ]
        else:
            for k in ("url", "item"):
                if isinstance(data.get(k), str) and data[k].startswith(BASE) and "/assets/" not in data[k]:
                    data[k] = page_url(dirname, data[k][len(BASE):])
        return m.group(1) + "\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n" + m.group(3)
    return LD.sub(one, src)


def localize_media(src, dirname):
    """Podmienia assets/media/<plik> na assets/<kod>/<plik>, gdy wersja językowa istnieje
    (zrzuty telefonu, film hero i plakaty); brak pliku = zostaje angielski."""
    mdir = os.path.join(DOCS, "assets", dirname)
    if not os.path.isdir(mdir):
        return src
    for name in sorted(os.listdir(mdir)):
        if os.path.exists(os.path.join(DOCS, "assets", "media", name)):
            src = src.replace("assets/media/" + name, f"assets/{dirname}/{name}")
    return src


def build_lang(dirname, code, mod, source, warn):
    T = mod.T
    out = {}
    for page, sub in PAGES.items():
        src = source[page]
        label = f"{dirname}/{page}"
        src = translate_text(src, T, warn, label)
        # bęben alarmów na stronie głównej (napisy w skrypcie)
        if page == "index.html":
            names = ["Coffee machine ☕", "“Rise and shine, it’s Friday”", "Take your meds 💊", "Woof 🐕",
                     "Pick up Leo", "Take the cake out 🎂", "Call Mom", "Wind down 🌙"]
            new = [T[79]] + list(mod.DRUM)
            for a, b in zip(names, new):
                if f'"{a}"' not in src:
                    warn.append(f"{label}: brak w skrypcie: {a}")
                src = src.replace(f'"{a}"', '"' + b.replace('"', '\\"') + '"')
        src = re.sub(r'(<html lang=")en(")', lambda m: m.group(1) + code + m.group(2), src, count=1)
        url = page_url(dirname, sub)
        src = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), src, count=1)
        src = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), src, count=1)
        src = localize_media(src, dirname)
        # zasoby leżą piętro wyżej; adresy absolutne (…/ringbox/assets/) zostają
        src = re.sub(r"(?<![\w/])((?:\.\./)*)assets/", lambda m: "../" + m.group(1) + "assets/", src)
        src = fix_jsonld(src, dirname, code, sub, T)
        src = re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + "\n" + head_block(sub), src, count=1)
        depth = posixpath.join(dirname, sub).rstrip("/")
        src = src.replace("<span>© 2026 bashubb</span>", "<span>© 2026 bashubb</span>\n    " + langs_block(dirname, sub, depth), 1)
        out[page] = src
    return out


def main():
    check = "--check" in sys.argv
    source = {}
    for page in PAGES:
        s = open(os.path.join(DOCS, page), encoding="utf-8").read()
        s = MARK.sub("", s)
        s = re.sub(r"[ \t]+(<span>© 2026 bashubb</span>)\s*\n\s*</div>\n</footer>", r"    \1\n  </div>\n</footer>", s)
        source[page] = s
    warn = []
    written = []
    for dirname, code, _ in LANGS:
        mod = load(dirname)
        missing = [i for i in range(len(EN_STRINGS)) if i not in mod.T]
        print(f"{dirname}: {len(mod.T)} tłumaczeń, bez tłumaczenia {len(missing)}: {missing}")
        pages = build_lang(dirname, code, mod, source, warn)
        for page, text in pages.items():
            path = os.path.join(DOCS, dirname, page)
            written.append(path)
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "w", encoding="utf-8").write(text)
    # strony angielskie: tylko hreflang i wybór języka
    for page, sub in PAGES.items():
        src = source[page]
        src = re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + "\n" + head_block(sub), src, count=1)
        depth = posixpath.dirname(page) if "/" in page else ""
        src = src.replace("<span>© 2026 bashubb</span>", "<span>© 2026 bashubb</span>\n    " + langs_block("", sub, depth), 1)
        if not check:
            open(os.path.join(DOCS, page), "w", encoding="utf-8").write(src)
    # sitemap
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for sub in PAGES.values():
        for d, code, _ in ALL:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{page_url(dd, sub)}"/>' for dd, c, _ in ALL)
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{page_url("", sub)}"/>'
            rows.append(f"  <url><loc>{page_url(d, sub)}</loc><lastmod>{"2026-12-24" if sub == "privacy/" else "2026-12-28"}</lastmod>{alts}</url>")
    rows.append("</urlset>")
    if not check:
        open(os.path.join(DOCS, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    for w in sorted(set(warn)):
        print("UWAGA", w)
    print(("sprawdzono" if check else "zapisano") + f": {len(written)} stron, {len(warn)} uwag")


if __name__ == "__main__":
    main()
