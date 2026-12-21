# Пости до промо-відео «Активні Українці» (пара: відео + текст)

Telegram HTML. Живі цифри — станом на 21.12.2026: у день публікації оновити (джерела в `posts.json` → `facts`). Кнопки: inline keyboard (url). Публікує au-engagement; звідси нічого не надсилається.


## 01-jobs — `au-01-jobs.mp4`

**Куди:** топік 9 «Робота, пошук»; коли: Tue or Wed 18:00 — not Monday, the scheduled «AU · post · jobs» already lands in this topic at 09:00. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (285 симв.)**

```html
💼 <b>Шукаєш роботу без данської?</b>

У застосунку є фільтр «🇬🇧 Без данської» — вакансії, де вистачить англійської.

• зараз там <b>83 вакансії</b>
• кожна назва перекладена українською, поруч — оригінал
• вкажи свою адресу — найближчі будуть зверху

Склад, прибирання та інші сфери — по всій Данії.
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=jobs) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Djobs&text=%D0%A0%D0%BE%D0%B1%D0%BE%D1%82%D0%B0%20%D0%B2%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%2C%20%D0%B4%D0%B5%20%D0%B2%D0%B8%D1%81%D1%82%D0%B0%D1%87%D0%B8%D1%82%D1%8C%20%D0%B0%D0%BD%D0%B3%D0%BB%D1%96%D0%B9%D1%81%D1%8C%D0%BA%D0%BE%D1%97%20%E2%80%94%20%D0%BD%D0%B0%D0%B7%D0%B2%D0%B8%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%8E)

**Сторіз (132 симв.)**

```
💼 83 вакансії в Данії, де вистачить англійської. Назви — українською, найближчі — зверху. Відкрий застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `jobs_no_danish` = 83 (mini app #/jobs, chip «🇬🇧 Без данської (N)» = GET /api/v1/jobs english_total)


## 02-weekend — `au-02-weekend.mp4`

**Куди:** топік 4 «Заходи, зустрічі (плани, обговорення, пропозиції)»; коли: Thu or Fri 17:00 — before the weekend. Канал: yes, same text + video. Сторіз: video + stories text, Friday.

**Довгий (312 симв.)**

```html
🎉 <b>Що робимо на вихідних?</b>

Усі українські події в Данії — в Афіші, в одному місці: свята, концерти, зустрічі, події для дітей.

• зараз в Афіші <b>88 подій</b>, з них <b>11</b> — ці вихідні
• «Ці вихідні» чи «Безкоштовно» — і бачиш, що поруч
• нема з ким піти — відміть «🤝 Шукаю компанію»
• тиснеш «Йду» — нагадаємо напередодні
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=events) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Devents&text=%D0%A3%D1%81%D1%96%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D1%96%20%D0%BF%D0%BE%D0%B4%D1%96%D1%97%20%D0%B2%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%D0%B2%20%D0%BE%D0%B4%D0%BD%D1%96%D0%B9%20%D0%90%D1%84%D1%96%D1%88%D1%96)

**Сторіз (128 симв.)**

```
🎉 Що робимо на вихідних? 88 українських подій у Данії в одній Афіші, 11 — ці вихідні. Відкрий застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `events_total` = 88 (mini app #/events «Знайдено N» (no filters)); `events_weekend` = 11 (mini app #/events chip «Ці вихідні N»)


## 03-travel — `au-03-travel.mp4`

**Куди:** топік 16367 «Туризм/подорожі»; коли: Sun or Mon 18:00 — not Thursday, the scheduled «AU · post · travel» already lands in this topic at 18:00. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (372 симв.)**

```html
🚌 <b>Копенгаген → Київ від 507,00 kr</b>

У застосунку є «🚌 Дешево додому» — найдешевші автобуси з Данії на найближчий місяць, і «✈️ Дешеві рейси» — Ryanair і Wizz Air з Данії, ціни перевіряємо щоранку.

• календар підкаже, в який день найдешевше
• квитки купуєш напряму в перевізника — без націнок

<i>Ціна орієнтовна (FlixBus, 18.01, 1 пересадка) — перевірте на сайті перевізника.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=travel) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dtravel&text=%D0%94%D0%B5%D1%88%D0%B5%D0%B2%D1%96%20%D0%B0%D0%B2%D1%82%D0%BE%D0%B1%D1%83%D1%81%D0%B8%20%D0%B9%20%D1%80%D0%B5%D0%B9%D1%81%D0%B8%20%D0%B7%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%E2%80%94%20%D1%86%D1%96%D0%BD%D0%B8%20%D1%89%D0%BE%D0%B4%D0%BD%D1%8F)

**Сторіз (131 симв.)**

```
🚌 Копенгаген → Київ від 507,00 kr. Найдешевші автобуси й рейси з Данії — в одному місці. Відкрий застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `bus_cph_kyiv` = 507,00 kr (GET /api/v1/travel?country=UA → route København→Kyiv min_price (FlixBus)); `bus_cph_kyiv_meta` = FlixBus, 18.01, 1 пересадка (same route: carriers, cheapest_date, legs-1)
