#!/usr/bin/env python3
"""Wyciąga teksty z angielskich stron docs/ do i18n/en.json (lista unikalnych napisów)."""
import re, json, html, sys
PAGES = ["index.html", "privacy/index.html", "support/index.html"]
ATTRS = ["title", "aria-label", "alt", "placeholder"]
META = re.compile(r'(<meta\s+(?:name|property)="(?:description|og:title|og:description|og:image:alt|twitter:image:alt)"\s+content=")([^"]*)(")')
SKIP = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<svg\b.*?</svg>)", re.S)

def segments(src):
    """Zwraca listę (start, end, tekst) napisów do tłumaczenia."""
    out = []
    # ukryj skrypty/style/svg zachowując pozycje, ale zostaw JSON-LD do osobnej obsługi
    masked = SKIP.sub(lambda m: " " * len(m.group(0)), src)
    for m in re.finditer(r">([^<>]+)<", masked):
        t = m.group(1)
        if t.strip() and re.search(r"[A-Za-z]", t):
            s = m.start(1) + (len(t) - len(t.lstrip()))
            out.append((s, s + len(t.strip()), t.strip()))
    for m in META.finditer(masked):
        out.append((m.start(2), m.end(2), m.group(2)))
    for a in ATTRS:
        for m in re.finditer(r'\b%s="([^"]+)"' % a, masked):
            if re.search(r"[A-Za-z]{3}", m.group(1)):
                out.append((m.start(1), m.end(1), m.group(1)))
    return sorted(out)

if __name__ == "__main__":
    uniq = []
    for p in PAGES:
        src = open("docs/" + p, encoding="utf-8").read()
        for _, _, t in segments(src):
            t = html.unescape(t) if False else t
            if t not in uniq: uniq.append(t)
    # opis w JSON-LD (pytania i odpowiedzi FAQ są już na liście z HTML-a)
    for p in PAGES:
        src = open("docs/" + p, encoding="utf-8").read()
        for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
            for d in re.findall(r'"description":\s*"([^"]+)"', blk):
                if d not in uniq: uniq.append(d)
    json.dump(uniq, open("i18n/en.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(uniq), "napisów,", sum(len(u.split()) for u in uniq), "słów")
