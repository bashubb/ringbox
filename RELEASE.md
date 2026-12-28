# Ringbox: release checklist

Stan na 17.10.2026. Strona gotowa (bashubb.com/ringbox/), film motion graphics (16:9 i 9:16), privacy i support w nowym stylu, karta podglądu linku zrobiona.

## Stan na 28.12.2026: gotowe do przełączenia
- Strona w 9 językach sprawdzona z kodem aplikacji. Nazwy (Quick timer) i zakres Plusa na stronie wsparcia poprawione.
- Tytuły i opisy pod frazy z Google (DataForSEO, 28.12.2026). Teksty nie mówią już „coming soon”; status pokazują tylko przyciski.
- Próba premiery na kopii: linki, baner Safari i przyciski działają. Układy komputera i telefonów mieszczą się.
- Polityka prywatności bez zmian.

## W dniu premiery (App Store pokazuje aplikację)
1. `Tools/bashubb-tools/store.py`: Ringbox `"live": True`, potem `python3 store.py ringbox studio`.
2. Poradniki `content/ringbox/*.md`: `status: published`, daty `published` i `updated`, potem `python3 guides.py build` i `check`. Najpierw recenzent i zgoda Huberta.
3. Dodać link do poradników na angielskiej stronie głównej Ringboxa, potem `python3 i18n/build.py`.
4. bashubb.com: karta Ringbox do „Available now”, JSON-LD.
5. Commit i push, sprawdzenie na żywo, posty z `flahship bets/Ringbox/Docs/social/posts.md`.

Poniżej starsza lista z października, częściowo nieaktualna (`store.py` robi większość jej punktów).

## Do potwierdzenia z aplikacją
- [ ] Cennik: Free (nielimitowane alarmy + 1 własny dźwięk) i **Ringbox Plus** „yearly or once”. Strona nie podaje kwot („price for your country in the app”). Zgadza się z wersją do review?
- [ ] Privacy „Last updated: October 13, 2026”: RevenueCat, subskrypcja roczna / dożywotnia, AlarmKit, widżety. Aktualne?
- [ ] Support: nazwy funkcji (Record & time / Quick timer, widżety Next alarm i Record & time, kontrolki Control Center, Action button). Aktualne?
- [ ] Fakty na stronie: 1:30 nagrania, 29 s dźwięku alarmu, Silent Mode i Focus. Aktualne?
- [ ] Film: jeśli zmieniły się nazwy funkcji, przerenderować (źródło: `PromoVideos/Ringbox/film/`, `render.js` + `blend.py`, ok. 26 s).

## Na stronie (wszystko w `docs/`)
- [ ] Link do App Store: podmień `https://apps.apple.com/us/search?term=…` na adres aplikacji (`…/app/idXXXXXXXXXX`) we wszystkich `data-store-link` (index, privacy, support).
- [ ] `<html data-store="soon">` → `"live"` w `index.html`. Jednym ruchem zamienia „Coming soon” na odznakę App Store w pasku, hero, stopce.
- [ ] Baner Safari: `<meta name="apple-itunes-app" content="app-id=XXXXXXXXXX">` w `<head>` strony głównej.
- [ ] JSON-LD `SoftwareApplication`: dodać/poprawić `offers` (cena lub usunąć) i link do App Store.
- [ ] Podbić `?v=` przy zmienionym CSS/JS, wypchnąć, sprawdzić na żywo: desktop, telefon pionowo, telefon poziomo.
- [ ] Odpalić `fit-audit.js` (desktop) i `phone-audit.js` (telefony) ze skilla `bashubb-app-sites` → „ALL … FIT”.

## bashubb.com (repo `Bashubb`)
- [ ] Przenieść kartę Ringbox z sekcji **Coming soon** do **Available now**, dodać odznakę App Store z linkiem.
- [ ] Dodać Ringbox do JSON-LD (`@graph`, jak Shrink) i do `sitemap.xml`.

## App Store Connect
- [ ] Privacy Policy URL: `https://bashubb.com/ringbox/privacy/`
- [ ] Support URL: `https://bashubb.com/ringbox/support/`
- [ ] Marketing URL: `https://bashubb.com/ringbox/`
