# Пости до промо-відео «Активні Українці» (пара: відео + текст)

Telegram HTML. Живі цифри — станом на 21–22.12.2026 (11–12: правила на 22.12.2026, n8n-ops 4c70fb1; 13–14: au/product dff9e5c): у день публікації оновити (джерела в `posts.json` → `facts`). Кнопки: inline keyboard (url). Публікує au-engagement; звідси нічого не надсилається.

**Ритм:** один ролик на день, ніколи кілька за раз (координатор 23.12: 22.12 шість роликів вийшли за 21 хвилину, і кожен зібрав 2–5 с перегляду).


## 01-jobs — `au-01-jobs.mp4`

**Куди:** топік 9 «Робота, пошук»; коли: Wed 6.01.2027 (coordinator 24.12; conditional: ≥200 without Danish on 5.01). Topic 9, never within 90 min of another post. Not Monday, the scheduled «AU · post · jobs» already lands in this topic at 09:00. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (289 симв.)**

```html
💼 <b>Шукаєте роботу без данської?</b>

У застосунку є фільтр «🇬🇧 Без данської» — вакансії, де вистачить англійської.

• зараз там <b>642 вакансії</b>
• кожна назва перекладена українською, поруч — оригінал
• вкажіть свою адресу — найближчі будуть зверху

Склад, прибирання та інші сфери — по всій Данії.
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=jobs) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Djobs&text=%D0%A0%D0%BE%D0%B1%D0%BE%D1%82%D0%B0%20%D0%B2%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%2C%20%D0%B4%D0%B5%20%D0%B2%D0%B8%D1%81%D1%82%D0%B0%D1%87%D0%B8%D1%82%D1%8C%20%D0%B0%D0%BD%D0%B3%D0%BB%D1%96%D0%B9%D1%81%D1%8C%D0%BA%D0%BE%D1%97%20%E2%80%94%20%D0%BD%D0%B0%D0%B7%D0%B2%D0%B8%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%8E)

**Сторіз (135 симв.)**

```
💼 642 вакансії в Данії, де вистачить англійської. Назви — українською, найближчі — зверху. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `jobs_no_danish` = 642 (mini app #/jobs, chip «🇬🇧 Без данської (N)» = GET /api/v1/jobs english_total)


## 02-weekend — `au-02-weekend.mp4`

**Куди:** топік 4 «Заходи, зустрічі (плани, обговорення, пропозиції)»; коли: Thu or Fri 17:00 — before the weekend. Канал: yes, same text + video. Сторіз: video + stories text, Friday.

**Довгий (316 симв.)**

```html
🎉 <b>Що робимо на вихідних?</b>

Усі українські події в Данії — в Афіші, в одному місці: свята, концерти, зустрічі, події для дітей.

• зараз в Афіші <b>88 подій</b>, з них <b>11</b> — ці вихідні
• «Ці вихідні» чи «Безкоштовно» — і бачите, що поруч
• нема з ким піти — відмітьте «🤝 Шукаю компанію»
• тиснете «Йду» — нагадаємо напередодні
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=events) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Devents&text=%D0%A3%D1%81%D1%96%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D1%96%20%D0%BF%D0%BE%D0%B4%D1%96%D1%97%20%D0%B2%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%D0%B2%20%D0%BE%D0%B4%D0%BD%D1%96%D0%B9%20%D0%90%D1%84%D1%96%D1%88%D1%96)

**Сторіз (130 симв.)**

```
🎉 Що робимо на вихідних? 88 українських подій у Данії в одній Афіші, 11 — ці вихідні. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `events_total` = 88 (mini app #/events «Знайдено N» (no filters)); `events_weekend` = 11 (mini app #/events chip «Ці вихідні N»)


## 03-travel — `au-03-travel.mp4`

**Куди:** топік 16367 «Туризм/подорожі»; коли: Sun or Mon 18:00 — not Thursday, the scheduled «AU · post · travel» already lands in this topic at 18:00. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (373 симв.)**

```html
🚌 <b>Копенгаген → Київ від 507,00 kr</b>

У застосунку є «🚌 Дешево додому» — найдешевші автобуси з Данії на найближчий місяць, і «✈️ Дешеві рейси» — Ryanair і Wizz Air з Данії, ціни перевіряємо щоранку.

• календар підкаже, в який день найдешевше
• квитки купуєте напряму в перевізника — без націнок

<i>Ціна орієнтовна (FlixBus, 18.01, 1 пересадка) — перевірте на сайті перевізника.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=travel) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dtravel&text=%D0%94%D0%B5%D1%88%D0%B5%D0%B2%D1%96%20%D0%B0%D0%B2%D1%82%D0%BE%D0%B1%D1%83%D1%81%D0%B8%20%D0%B9%20%D1%80%D0%B5%D0%B9%D1%81%D0%B8%20%D0%B7%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%E2%80%94%20%D1%86%D1%96%D0%BD%D0%B8%20%D1%89%D0%BE%D0%B4%D0%BD%D1%8F)

**Сторіз (133 симв.)**

```
🚌 Копенгаген → Київ від 507,00 kr. Найдешевші автобуси й рейси з Данії — в одному місці. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `bus_cph_kyiv` = 507,00 kr (GET /api/v1/travel?country=UA → route København→Kyiv min_price (FlixBus)); `bus_cph_kyiv_meta` = FlixBus, 18.01, 1 пересадка (same route: carriers, cheapest_date, legs-1)


## 04-games — `au-04-games.mp4`

**Куди:** топік general chat (no games topic known) — coordinator picks; коли: Sat or Sun 11:00 — leisure time. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (332 симв.)**

```html
🎮 <b>Маєте пʼять вільних хвилин? Пограйте.</b>

У застосунку Активних Українців — <b>16 ігор</b> просто в Telegram, нічого не треба завантажувати.

• 2048, сапер, анаграми, «Три в ряд»
• вікторина про Данію: документи, свята, міста
• у багатьох ігор є рейтинг тижня — позмагайтеся зі своїми

Зібралися компанією — є гра-шоу з ведучим українською.
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=games) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dgames&text=16%20%D1%96%D0%B3%D0%BE%D1%80%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%8E%20%D0%BF%D1%80%D0%BE%D1%81%D1%82%D0%BE%20%D0%B2%20Telegram%20%E2%80%94%20%D0%B1%D0%B5%D0%B7%20%D0%B7%D0%B0%D0%B2%D0%B0%D0%BD%D1%82%D0%B0%D0%B6%D0%B5%D0%BD%D0%BD%D1%8F)

**Сторіз (126 симв.)**

```
🎮 16 ігор просто в Telegram: 2048, сапер, вікторина про Данію. З рейтингом тижня. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `games_count` = 16 (mini app #/games, cards in «Усі» (prod))


## 05-prices — `au-05-prices.mp4`

**Куди:** топік general chat — coordinator picks; коли: Wed 18:00 or Sat 10:00 — before shopping. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (342 симв.)**

```html
🛒 <b>Де молоко дешевше?</b>

«Де дешевше» порівнює ціни Rema 1000, Bilka й Nemlig — близько <b>22 000 товарів</b>, за кілограм чи літр.

• тиснете «Молоко», «Хліб» чи «Яйця» — найдешевше вже зверху
• сьогодні найдешевше молоко — <b>8,00 kr</b> за літр
• можна залишити лише свій магазин

<i>Ціни з онлайн-магазинів мереж; у вашому магазині можуть трохи відрізнятися.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=prices) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dprices&text=%D0%94%D0%B5%20%D0%B4%D0%B5%D1%88%D0%B5%D0%B2%D1%88%D0%B5%3A%20%D1%86%D1%96%D0%BD%D0%B8%20Rema%201000%2C%20Bilka%20%D0%B9%20Nemlig%20%D0%B7%D0%B0%20%D0%BA%D1%96%D0%BB%D0%BE%D0%B3%D1%80%D0%B0%D0%BC%20%D1%87%D0%B8%20%D0%BB%D1%96%D1%82%D1%80)

**Сторіз (137 симв.)**

```
🛒 Де молоко дешевше? Rema 1000, Bilka й Nemlig в одному списку, найдешевше за літр — зверху. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `price_items` = 22 000 (mini app #/prices header («близько 22 000 товарів»)); `milk_min` = 8,00 kr (mini app #/prices chip «Молоко», sort «Дешевше за кг / л», first card (Nemlig, Naturmælk 1 l))


## 06-household — `au-06-household.mp4`

**Куди:** топік general chat — coordinator picks; коли: Mon or Tue 19:00 — evening chores. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (406 симв.)**

```html
💡 <b>Коли вмикати пралку?</b>

«Світло й пальне» показує ціну електрики по годинах — для Зеландії й Копенгагена та для Ютландії й Фюну.

• найдешевші години сьогодні й «3 години поспіль» — для пральки чи посудомийки
• пальне: бензин чи дизель, найдешевші заправки поруч — зверху
• сьогодні найнижча ціна бензину в Данії — <b>13,49 kr</b>

<i>Спотова ціна біржі — без мережевих тарифів і податків; найдешевші години ті самі.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=household) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dhousehold&text=%D0%9A%D0%BE%D0%BB%D0%B8%20%D0%B5%D0%BB%D0%B5%D0%BA%D1%82%D1%80%D0%B8%D0%BA%D0%B0%20%D0%BD%D0%B0%D0%B9%D0%B4%D0%B5%D1%88%D0%B5%D0%B2%D1%88%D0%B0%20%D1%81%D1%8C%D0%BE%D0%B3%D0%BE%D0%B4%D0%BD%D1%96%20%D0%B9%20%D0%B4%D0%B5%20%D0%BD%D0%B0%D0%B9%D0%B4%D0%B5%D1%88%D0%B5%D0%B2%D1%88%D0%B5%20%D0%BF%D0%B0%D0%BB%D1%8C%D0%BD%D0%B5%20%D0%BF%D0%BE%D1%80%D1%83%D1%87)

**Сторіз (120 симв.)**

```
💡 Коли вмикати пралку? Ціна електрики по годинах і найдешевше пальне поруч. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `fuel_min` = 13,49 kr (mini app #/household «Найнижча ціна в Данії» (Бензин 95 E10; Q8 and F24 only))


## 07-sim — `au-07-sim.mp4`

**Куди:** топік general chat — coordinator picks; коли: Thu 18:00. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (311 симв.)**

```html
📱 <b>Переплачуєте за мобільний?</b>

«Мобільні тарифи» — данські SIM-тарифи від дешевших: ціна на місяць, інтернет і дзвінки.

• від <b>49,00 kr</b> на місяць, без контракту
• фільтри «до 100 kr», «50+ ГБ», «📞 Дзвінки в Україну»
• номер можна взяти за день, онлайн

<i>Ціни з сайтів операторів; умови перевіряйте перед покупкою.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=sim) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dsim&text=%D0%94%D0%B0%D0%BD%D1%81%D1%8C%D0%BA%D1%96%20%D0%BC%D0%BE%D0%B1%D1%96%D0%BB%D1%8C%D0%BD%D1%96%20%D1%82%D0%B0%D1%80%D0%B8%D1%84%D0%B8%20%D0%B2%D1%96%D0%B4%20%D0%B4%D0%B5%D1%88%D0%B5%D0%B2%D1%88%D0%B8%D1%85%20%E2%80%94%20%D0%B7%20%D0%B4%D0%B7%D0%B2%D1%96%D0%BD%D0%BA%D0%B0%D0%BC%D0%B8%20%D0%B2%20%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%83)

**Сторіз (125 симв.)**

```
📱 Переплачуєте за мобільний? Данські тарифи від дешевших, з дзвінками в Україну. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `sim_min` = 49,00 kr (mini app #/sim first card (Lycamobile, 49 kr/міс, перші 3 міс — 19 kr))


## 08-padel — `au-08-padel.mp4`

**Куди:** топік «Спорт…» or main topic — coordinator picks; коли: Wed 18:00. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (339 симв.)**

```html
🎾 <b>Шукаєте, з ким пограти в падел?</b>

Скажіть боту, що, коли й де — падел, теніс, футбол, біг, зал: усього 48 видів спорту.

• щойно поруч хтось шукає те саме — бот спитає обох
• імена й контакти — лише коли погодились обоє
• у застосунку: «Разом» → «🎾 Шукаю партнера», без дати

<i>Вас ніхто не бачить, поки ви самі не погодитесь познайомитися.</i>
```
**Кнопки:** [🎾 Знайти партнера для падела](https://t.me/ActiveUkrainians_bot?start=rz_sport_padel) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%3Fstart%3Drz_sport_padel&text=%D0%9F%D0%B0%D1%80%D1%82%D0%BD%D0%B5%D1%80%20%D0%B4%D0%BB%D1%8F%20%D0%BF%D0%B0%D0%B4%D0%B5%D0%BB%D0%B0%2C%20%D1%82%D0%B5%D0%BD%D1%96%D1%81%D1%83%20%D1%87%D0%B8%20%D0%B1%D1%96%D0%B3%D1%83%20%D0%BF%D0%BE%D1%80%D1%83%D1%87%20%E2%80%94%20%D0%B7%D0%BD%D0%B0%D0%B9%D0%BE%D0%BC%D1%81%D1%82%D0%B2%D0%BE%20%D0%BB%D0%B8%D1%88%D0%B5%20%D0%B7%D0%B0%20%D0%B7%D0%B3%D0%BE%D0%B4%D0%BE%D1%8E%20%D0%BE%D0%B1%D0%BE%D1%85)

**Сторіз (118 симв.)**

```
🎾 Шукаєте, з ким пограти в падел? Скажіть боту, що, коли й де — познайомимо лише за згодою обох. @ActiveUkrainians_bot
```
**Живі факти:** `sport_kinds` = 48 (au-together sport catalog, counted in the full sport list (bot ?start=rz_sport); the reel links to ?start=rz_sport_padel)


## 09-evening — `au-09-evening.mp4`

**Куди:** топік general chat — coordinator picks; коли: Fri or Sat 20:00 — evening. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (334 симв.)**

```html
🎮 <b>Нудно ввечері?</b>

У застосунку — <b>94 гри</b>, просто в Telegram: нічого не треба завантажувати.

• шахи, шашки, пасьянси, слова, аркади
• 35 класичних головоломок в одній збірці «🧩 Головоломки»
• новий рекорд — конфеті й «Поділитися»
• рейтинг тижня: хто з наших найсильніший

<i>У рейтингу ви — «Гравець #…»; ім’я — лише якщо самі ввімкнете.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=games) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dgames&text=94%20%D0%B3%D1%80%D0%B8%20%D0%BF%D1%80%D0%BE%D1%81%D1%82%D0%BE%20%D0%B2%20Telegram%20%E2%80%94%20%D1%88%D0%B0%D1%85%D0%B8%2C%20%D0%BF%D0%B0%D1%81%D1%8C%D1%8F%D0%BD%D1%81%D0%B8%2C%20%D1%81%D0%BB%D0%BE%D0%B2%D0%B0%20%D0%B9%20%D1%80%D0%B5%D0%B9%D1%82%D0%B8%D0%BD%D0%B3%20%D1%82%D0%B8%D0%B6%D0%BD%D1%8F)

**Сторіз (127 симв.)**

```
🎮 Нудно ввечері? 94 гри просто в Telegram — шахи, пасьянси, слова й рейтинг тижня. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `games_total` = 94 гри (mini app #/games: 59 tiles + «Головоломки (35)»); `puzzles` = 35 (mini app #/games collection tile)


## 10-stores — `au-10-stores.mp4`

**Куди:** топік general chat — coordinator picks; коли: 23.12 09:00 (time-sensitive); refresh the numbers that day. Note: 31.12 / 1.1 show «не знайшли» (outside the data window). Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (384 симв.)**

```html
🕯 <b>Як працюють магазини на свята?</b>

«Магазини на свята» показує години Netto, føtex і Bilka поруч з вами — на сьогодні, завтра й святкові дні. Відкриті — зверху.

• на Святвечір відкрито <b>348 з 584</b> Netto, føtex — 22 з 120, Bilka зачинені
• обираєте день і мережу; для кожного магазину — адреса, відстань і «Мапа»

<i>Години від мереж Salling Group; Rema 1000, Lidl і Meny поки не показуємо.</i>
```
**Кнопки:** [📱 Відкрити застосунок](https://t.me/ActiveUkrainians_bot/app?startapp=stores) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dstores&text=%D0%9A%D0%BE%D0%BB%D0%B8%20%D0%BF%D1%80%D0%B0%D1%86%D1%8E%D1%8E%D1%82%D1%8C%20Netto%2C%20f%C3%B8tex%20%D1%96%20Bilka%20%D0%BF%D0%BE%D1%80%D1%83%D1%87%20%D0%BD%D0%B0%20%D1%81%D0%B2%D1%8F%D1%82%D0%B0%20%E2%80%94%20%D0%B2%D1%96%D0%B4%D0%BA%D1%80%D0%B8%D1%82%D1%96%20%D0%B7%D0%B2%D0%B5%D1%80%D1%85%D1%83)

**Сторіз (137 симв.)**

```
🕯 Як працюють магазини на свята? Години Netto, føtex і Bilka поруч з вами — відкриті зверху. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `netto_24` = 348 з 584 (au-ingest Salling store_hours 24.12 (mostly 07:00–15:00)); `foetex_24` = 22 з 120 (au-ingest Salling store_hours 24.12)


## 11-igu — `au-11-igu.mp4`

**Куди:** топік «Робота»; коли: coordinator go 22.12; guide_igu live on prod (au-miniapp c326775). Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (525 симв.)**

```html
<b>Два роки роботи в данській компанії, а данську й курси оплачує держава.</b> Це IGU, і українці зі спецдозволом можуть на нього піти.

• у середньому 25–29 годин роботи на тиждень і ще 23 тижні навчання за два роки
• вік 18–49, данську знати не обов'язково
• за роботу платить компанія за ставкою учня (вона нижча за звичайну зарплату), за навчання — комуна
• приватний роботодавець отримує від держави до 40 000 kr.

Важливо: це не віза, дозвіл на проживання вже має бути. Почати можна до 31.12.2027.

Хто вже був на IGU? Як вам?
```
**Кнопки:** [🎓 Як потрапити на IGU](https://t.me/ActiveUkrainians_bot/app?startapp=guide_igu) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_igu&text=IGU%3A%20%D0%B4%D0%B2%D0%B0%20%D1%80%D0%BE%D0%BA%D0%B8%20%D1%80%D0%BE%D0%B1%D0%BE%D1%82%D0%B8%20%D0%B2%20%D0%B4%D0%B0%D0%BD%D1%81%D1%8C%D0%BA%D1%96%D0%B9%20%D0%BA%D0%BE%D0%BC%D0%BF%D0%B0%D0%BD%D1%96%D1%97%2C%20%D0%B0%20%D0%B4%D0%B0%D0%BD%D1%81%D1%8C%D0%BA%D1%83%20%D0%B9%20%D0%BA%D1%83%D1%80%D1%81%D0%B8%20%D0%BE%D0%BF%D0%BB%D0%B0%D1%87%D1%83%D1%94%20%D0%B4%D0%B5%D1%80%D0%B6%D0%B0%D0%B2%D0%B0)

**Сторіз (144 симв.)**

```
Без данської не беруть на роботу? Є IGU: 2 роки роботи, а мову й курси оплачує держава. Це не віза. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** 


## 16-igu-pay — `au-16-igu-pay.mp4`

**Куди:** топік «Робота»; коли: coordinator go 22.12; publish by 31.12.2026 (the guide screen shows 2026 allowance rates — re-record after 1.1 when 2027 rates are out); not the same day as reel 11. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (468 симв.)**

```html
<b>Навчаєтесь — і отримуєте гроші? Так працює IGU.</b>

• за години роботи платить компанія, за ставкою учня (вона нижча за звичайну зарплату)
• за години навчання платить комуна, виплату просять у своїй комуні
• данська й курси безкоштовні
• через два роки — свідоцтво й досвід; заявку в a-kasse треба подати до 2 тижнів після завершення

Важливо: це не віза, дозвіл на проживання вже має бути. Почати можна до 31.12.2027, місць до 1 500 на рік.

Хто вже був на IGU? Як вам?
```
**Кнопки:** [🎓 Як потрапити на IGU](https://t.me/ActiveUkrainians_bot/app?startapp=guide_igu) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_igu&text=IGU%3A%20%D0%B7%D0%B0%20%D1%80%D0%BE%D0%B1%D0%BE%D1%82%D1%83%20%D0%BF%D0%BB%D0%B0%D1%82%D0%B8%D1%82%D1%8C%20%D0%BA%D0%BE%D0%BC%D0%BF%D0%B0%D0%BD%D1%96%D1%8F%2C%20%D0%B7%D0%B0%20%D0%BD%D0%B0%D0%B2%D1%87%D0%B0%D0%BD%D0%BD%D1%8F%20%E2%80%94%20%D0%BA%D0%BE%D0%BC%D1%83%D0%BD%D0%B0)

**Сторіз (137 симв.)**

```
Навчаєтесь — і отримуєте гроші? IGU: роботу оплачує компанія, навчання — комуна. Це не віза. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** 


## 12-workpermit — `au-12-workpermit.mp4`

**Куди:** топік «Робота»; коли: 29.12; 333 000 kr = SIRI news 14.12.2026 (2027 level), applications from 1.01.2027 via a SIRI-certified company (coordinator 24.12, re-voiced); never with «подавайте зараз». Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (632 симв.)**

```html
<b>З 1 січня для робочої візи українцям може вистачити зарплати 333 000 kr на рік.</b> Але не в кожній компанії.

• робота має бути на повний час і за колективною угодою
• компанія спершу отримує окремий сертифікат SIRI
• пенсійні внески в цю суму рахуються, житло й авто — ні
• 333 000 kr — рівень 2027 року (SIRI); за звичайною схемою зараз — 552 000 kr
• заяву можна подати з 1.01.2027, коли компанія вже має сертифікат SIRI

Маєте спецдозвіл? Переходити не обов'язково, його продовжують до 17.03.2028. Але роки за спецзаконом не рахуються для постійного проживання, а за робочим дозволом рахуються.

Чи є у вашій компанії overenskomst?
```
**Кнопки:** [📄 Умови й порівняння](https://t.me/ActiveUkrainians_bot/app?startapp=guide_workpermit) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_workpermit&text=%D0%97%201%20%D1%81%D1%96%D1%87%D0%BD%D1%8F%20%D1%80%D0%BE%D0%B1%D0%BE%D1%87%D0%B0%20%D0%B2%D1%96%D0%B7%D0%B0%20%D0%B4%D0%BB%D1%8F%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%86%D1%96%D0%B2%20%E2%80%94%20%D0%B2%D1%96%D0%B4%20333%20000%20kr%20%D0%BD%D0%B0%20%D1%80%D1%96%D0%BA%3A%20%D1%83%D0%BC%D0%BE%D0%B2%D0%B8%20%D0%B9%20%D0%BF%D0%BE%D1%80%D1%96%D0%B2%D0%BD%D1%8F%D0%BD%D0%BD%D1%8F)

**Сторіз (174 симв.)**

```
Робоча віза: поріг зарплати знизили. З 1.1 — від 333 000 kr на рік (рівень 2027, SIRI), з колективною угодою й сертифікатом SIRI. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** 


## 13-bank — `au-13-bank.mp4`

**Куди:** топік «Банк, NemKonto, перекази»; коли: coordinator go 22.12 (guide_bank live on prod, walked by the coordinator). Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (498 симв.)**

```html
<b>Банк відмовив у рахунку? Вимагайте письмову відповідь.</b>

• Якщо ви законно перебуваєте в Данії, банк має відкрити вам базовий рахунок
• Відповідь — щонайпізніше за 10 робочих днів після повної заяви
• Відмовити можуть лише з кількох причин і тільки письмово: у листі має бути, куди скаржитися, і зазвичай причина
• Причину можуть не назвати, якщо йдеться про відмивання грошей

Скаргу спершу подають у сам банк, а якщо не вирішили — у Det finansielle ankenævn.

Скільки ви чекали на рахунок у Данії?
```
**Кнопки:** [🏦 Банк у Данії](https://t.me/ActiveUkrainians_bot/app?startapp=guide_bank) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_bank&text=%D0%91%D0%B0%D0%BD%D0%BA%20%D0%B2%D1%96%D0%B4%D0%BC%D0%BE%D0%B2%D0%B8%D0%B2%20%D1%83%20%D1%80%D0%B0%D1%85%D1%83%D0%BD%D0%BA%D1%83%3F%20%D0%91%D0%B0%D0%B7%D0%BE%D0%B2%D0%B8%D0%B9%20%D1%80%D0%B0%D1%85%D1%83%D0%BD%D0%BE%D0%BA%2C%20%D1%81%D1%82%D1%80%D0%BE%D0%BA%D0%B8%20%D0%B9%20%D0%BA%D1%83%D0%B4%D0%B8%20%D1%81%D0%BA%D0%B0%D1%80%D0%B6%D0%B8%D1%82%D0%B8%D1%81%D1%8F)

**Сторіз (148 симв.)**

```
Банк відмовив у рахунку? Вимагайте письмову відповідь. Базовий рахунок — для всіх, хто законно в Данії. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** 


## 14-kids — `au-14-kids.mp4`

**Куди:** топік «Діти, школа, садок, університет»; коли: coordinator go 22.12 (guide_kids with 2027 limits live on prod, checked against BEK 1354); limits are 2027 (BEK 1354 of 16.12.2026; kk.dk, gladsaxe.dk), the 2026 limits are named for December. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (410 симв.)**

```html
<b>Садок у Данії може бути безкоштовним.</b> Якщо дохід родини до 224 400 kr на рік, за місце не платять.

• До 697 099 kr — часткова знижка
• Виховуєте дитину самі? Межа вища
• Місце дають з 26 тижнів, зазвичай протягом 3 місяців після заяви
• Заяву на знижку (friplads) подають онлайн у своїй комуні

Це межі на 2027 рік. До 31 грудня діють межі 2026 року: 218 100 і 677 499 kr.

Скільки ви чекали на місце в садку?
```
**Кнопки:** [👧 Діти в Данії](https://t.me/ActiveUkrainians_bot/app?startapp=guide_kids) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_kids&text=%D0%A1%D0%B0%D0%B4%D0%BE%D0%BA%20%D1%83%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%D0%BC%D0%BE%D0%B6%D0%B5%20%D0%B1%D1%83%D1%82%D0%B8%20%D0%B1%D0%B5%D0%B7%D0%BA%D0%BE%D1%88%D1%82%D0%BE%D0%B2%D0%BD%D0%B8%D0%BC%3A%20%D0%BC%D0%B5%D0%B6%D1%96%20%D0%B4%D0%BE%D1%85%D0%BE%D0%B4%D1%83%20%D0%B9%20%D0%B7%D0%B0%D1%8F%D0%B2%D0%B0%20%D0%BD%D0%B0%20%D0%B7%D0%BD%D0%B8%D0%B6%D0%BA%D1%83)

**Сторіз (129 симв.)**

```
Садок у Данії може бути безкоштовним: дохід родини до 224 400 kr на рік (межа 2027). Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** 


## 15-deals — `au-15-deals.mp4`

**Куди:** топік general chat — coordinator picks; коли: HOLD: recorded 23.12 ~19:00; coffee cards on screen end 24.12 (Bilka), 26.12 (føtex), 31.12 (365discount limit card) — publish by 24.12 or re-record with the next flyers; coordinator says go. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (388 симв.)**

```html
☕ <b>Де цього тижня дешевша кава?</b>

У «Знижках» — акції понад десяти мереж (Netto, Lidl, REMA 1000, føtex, Bilka та інших), зараз <b>2 269 пропозицій</b>.

• пишете «кава» чи «масло» — усі акції на товар поруч
• ціна за кілограм чи літр показує, що вигідніше
• ліміт на кшталт «до 3 шт на людину» видно ще до каси

Акції оновлюються щотижня, з новими буклетами мереж.

Що ви купуєте лише зі знижкою?
```
**Кнопки:** [🛒 Знижки](https://t.me/ActiveUkrainians_bot/app?startapp=deals) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Ddeals&text=%D0%97%D0%BD%D0%B8%D0%B6%D0%BA%D0%B8%20%D1%82%D0%B8%D0%B6%D0%BD%D1%8F%20%D0%B2%20%D1%81%D1%83%D0%BF%D0%B5%D1%80%D0%BC%D0%B0%D1%80%D0%BA%D0%B5%D1%82%D0%B0%D1%85%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%3A%20%D0%B0%D0%BA%D1%86%D1%96%D1%97%20%D0%BF%D0%BE%D0%BD%D0%B0%D0%B4%20%D0%B4%D0%B5%D1%81%D1%8F%D1%82%D0%B8%20%D0%BC%D0%B5%D1%80%D0%B5%D0%B6%20%D0%B2%20%D0%BE%D0%B4%D0%BD%D0%BE%D0%BC%D1%83%20%D1%81%D0%BF%D0%B8%D1%81%D0%BA%D1%83)

**Сторіз (141 симв.)**

```
☕ Де цього тижня дешевша кава? Акції понад десяти мереж в одному списку, ціна за кілограм поруч. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `deals_count` = 2 269 (mini app #/deals «Знайдено» with all chains, 23.12 ~19:00 after the 17:50 update (re-check on the day of posting))


## 18-games — `au-18-games.mp4`

**Куди:** топік general chat — coordinator picks; коли: approved by the coordinator 23.12; not the same day as reel 09 (also games); re-check the game count on the day. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (373 симв.)**

```html
🚆 <b>У поїзді немає чим зайнятися?</b>

У застосунку — <b>120 ігор</b>, і на телефоні вони тепер відкриваються на весь екран.

• «Косинка»: карти тягнете пальцем
• «Захист городу»: не пустіть жуків до картоплі
• «П’ять літер»: вгадайте слово за шість спроб
• рейтинг тижня: хто з наших найсильніший

Нічого не треба завантажувати: грати можна просто в Telegram.

У що ви граєте в дорозі?
```
**Кнопки:** [🎮 Ігри](https://t.me/ActiveUkrainians_bot/app?startapp=games) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dgames&text=120%20%D1%96%D0%B3%D0%BE%D1%80%20%D0%BF%D1%80%D0%BE%D1%81%D1%82%D0%BE%20%D0%B2%20Telegram%20%E2%80%94%20%D0%BD%D0%B0%20%D1%82%D0%B5%D0%BB%D0%B5%D1%84%D0%BE%D0%BD%D1%96%20%D1%82%D0%B5%D0%BF%D0%B5%D1%80%20%D0%BD%D0%B0%20%D0%B2%D0%B5%D1%81%D1%8C%20%D0%B5%D0%BA%D1%80%D0%B0%D0%BD)

**Сторіз (119 симв.)**

```
🚆 У поїзді нудно? 120 ігор просто в Telegram, на телефоні — на весь екран. Відкрийте застосунок у @ActiveUkrainians_bot
```
**Живі факти:** `games_total` = 120 ігор (prod /api/v1/games as QA 061, 23.12 15:23: 120 games, all with covers (re-check on the day of posting))


## 19-jan2027 — `au-19-jan2027.mp4`

**Куди:** топік general chat — coordinator picks; коли: NOT USED (coordinator 23.12): no separate Telegram post — au-engagement posts the January changes on 2.01 10:30; this video is offered to them as that post's media. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (527 симв.)**

```html
📅 <b>З 1 січня українці на kontanthjælp мають бути зайняті 37 годин на тиждень.</b>

• рахують уроки данської, заняття від комуни, оплачувану роботу й зустрічі в комуні
• хто вже отримує kontanthjælp, почне не пізніше 1 травня 2027
• пропустили заняття без поважної причини — допомогу зменшать за ці дні

Податки: перевірте forskudsopgørelse 2027 на skat.dk, особливо якщо змінили роботу.
Допомога на дітей на рік: до 2 років — 21 912,00 kr, 3–6 — 17 328,00 kr, 7–17 — 13 632,00 kr. Робити нічого не треба.

Що з цього стосується вас?
```
**Кнопки:** [📅 Що змінюється з 1 січня](https://t.me/ActiveUkrainians_bot/app?startapp=guide_jan2027) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_jan2027&text=%D0%A9%D0%BE%20%D0%B7%D0%BC%D1%96%D0%BD%D1%8E%D1%94%D1%82%D1%8C%D1%81%D1%8F%20%D0%B2%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%D0%B7%201%20%D1%81%D1%96%D1%87%D0%BD%D1%8F%202027%3A%20%D0%BA%D0%BE%D1%80%D0%BE%D1%82%D0%BA%D0%BE%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%8E)

**Сторіз (128 симв.)**

```
📅 З 1 січня: 37 годин на тиждень для українців на kontanthjælp, нові суми допомоги на дітей. Усі зміни — у @ActiveUkrainians_bot
```
**Живі факти:** 


## 21-danish — `au-21-danish.mp4`

**Куди:** топік general chat — coordinator picks; коли: 24.12 (publishing calendar; Facebook had it from the owner on 24.12). Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (608 симв.)**

```html
⏳ <b>Приїхали в Данію навесні 2022? Безкоштовні уроки данської можуть скоро закінчитися.</b>

• вчитися можна до 5 років від дня, коли вам дозволили почати, а не від приїзду; для багатьох це весна 2027 — свою дату запитайте в комуні
• хворіли, були в декреті або працювали щонайменше 30 годин на тиждень без løntilskud і через це не могли ходити на уроки — комуна має дати стільки ж часу додатково; попросіть про це й додайте довідку
• не встигли — комуна може дозволити вчитися далі, але не мусить

Просіть відповідь письмово. Готові листи в комуну данською, з перекладом, — у застосунку.

Ви вже знаєте свою дату?
```
**Кнопки:** [🗣 Уроки данської](https://t.me/ActiveUkrainians_bot/app?startapp=guide_danish) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_danish&text=%D0%91%D0%B5%D0%B7%D0%BA%D0%BE%D1%88%D1%82%D0%BE%D0%B2%D0%BD%D1%96%20%D1%83%D1%80%D0%BE%D0%BA%D0%B8%20%D0%B4%D0%B0%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%97%3A%20%D0%B4%D0%BE%205%20%D1%80%D0%BE%D0%BA%D1%96%D0%B2%20%E2%80%94%20%D1%96%20%D1%8F%D0%BA%20%D0%BF%D0%BE%D0%BF%D1%80%D0%BE%D1%81%D0%B8%D1%82%D0%B8%20%D0%B1%D1%96%D0%BB%D1%8C%D1%88%D0%B5%20%D1%87%D0%B0%D1%81%D1%83)

**Сторіз (125 симв.)**

```
⏳ Приїхали навесні 2022? Безкоштовні уроки данської можуть скоро закінчитися. Готові листи в комуну — у @ActiveUkrainians_bot
```
**Живі факти:** 


## 22-lapse — `au-22-lapse.mp4`

**Куди:** топік general chat — coordinator picks; коли: 25.12 (publishing calendar), the day after 21. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (530 симв.)**

```html
✈️ <b>Їдете з Данії надовго? Що варто знати про дозвіл за спецзаконом.</b>

• коротка поїздка, наприклад на свята, — не проблема, якщо житло в Данії лишається за вами
• дозвіл може припинитися, якщо ви понад 6 місяців поспіль за кордоном або відмовилися від житла
• плануєте понад 6 місяців — подайте BF1/US ще до виїзду; уже за кордоном довше — BF2-3/US до повернення
• для поїздки в Україну з поважною причиною є виняток, вирішує Udlændingestyrelsen

Щоб повернутися, потрібна чинна opholdskort. Перевірено 23.12.2026 за nyidanmark.dk.
```
**Кнопки:** [🛡 Довга поїздка](https://t.me/ActiveUkrainians_bot/app?startapp=guide_lapse) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_lapse&text=%D0%9F%D0%BE%D1%97%D1%85%D0%B0%D0%BB%D0%B8%20%D0%B7%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%20%D0%BD%D0%B0%D0%B4%D0%BE%D0%B2%D0%B3%D0%BE%3F%20%D0%9A%D0%BE%D0%BB%D0%B8%20%D0%B4%D0%BE%D0%B7%D0%B2%D1%96%D0%BB%20%D0%B7%D0%B0%20%D1%81%D0%BF%D0%B5%D1%86%D0%B7%D0%B0%D0%BA%D0%BE%D0%BD%D0%BE%D0%BC%20%D0%BC%D0%BE%D0%B6%D0%B5%20%D0%BF%D1%80%D0%B8%D0%BF%D0%B8%D0%BD%D0%B8%D1%82%D0%B8%D1%81%D1%8F)

**Сторіз (108 симв.)**

```
✈️ Їдете з Данії надовго? Коли дозвіл може припинитися і яку заяву подати. Коротко — у @ActiveUkrainians_bot
```
**Живі факти:** 


## 23-phone — `au-23-phone.mp4`

**Куди:** топік general chat — coordinator picks; коли: READY 24.12 (frame 4 from prod, link checked); the owner posts it when the coordinator hands over 23+24; not later than January 2027; the reel expires on 4.03.2027 (recheck 1.03.2027). Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (463 симв.)**

```html
📱 <b>Живете в Данії з українським номером — чи буде доплата?</b>

• «як удома» з 1 січня 2026 — це правило роумінгу ЄС для поїздок
• хто живе тут постійно, тим оператор може після попередження брати доплату
• для українців за кордоном через війну оператори домовилися про пільгові умови до 4 березня 2027; участь добровільна — уточніть у свого

Ми не радимо жодного оператора. Як зберегти номер і як мати данський — коротко в застосунку.

Як у вас з українським номером?
```
**Кнопки:** [📱 Телефон і SIM](https://t.me/ActiveUkrainians_bot/app?startapp=guide_phone) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_phone&text=%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B8%D0%B9%20%D0%BD%D0%BE%D0%BC%D0%B5%D1%80%20%D1%83%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%3A%20%D1%87%D0%B8%20%D0%B1%D1%83%D0%B4%D0%B5%20%D0%B4%D0%BE%D0%BF%D0%BB%D0%B0%D1%82%D0%B0%20%E2%80%94%20%D0%BA%D0%BE%D1%80%D0%BE%D1%82%D0%BA%D0%BE%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%8E)

**Сторіз (139 симв.)**

```
📱 Український номер у Данії: пільгові умови для українців — до 4 березня 2027. Уточніть у свого оператора. Деталі — у @ActiveUkrainians_bot
```
**Живі факти:** 


## 24-diploma — `au-24-diploma.mp4`

**Куди:** топік general chat — coordinator picks; коли: READY 24.12 (frame 4 from prod, link checked); the owner posts it when the coordinator hands over 23+24. Канал: yes, same text + video. Сторіз: video + stories text.

**Довгий (537 симв.)**

```html
🎓 <b>Український диплом у Данії можна оцінити безкоштовно</b>

• зазвичай 1–2 місяці, файли лише PDF
• переклад документів — за ваш рахунок, але він не потрібен, якщо документ англійською або є Diploma Supplement англійською
• оцінка — не дозвіл: про роботу вирішує роботодавець, про навчання — навчальний заклад
• шкільні Свідоцтво й Атестат перекладати не треба
• лікарі й медсестри з громадянством або освітою поза ЄС: нові заяви зупинені, але є виняток, якщо ви вже легально живете в Данії

Як подати — коротко в застосунку. Який у вас фах?
```
**Кнопки:** [🎓 Визнання дипломів](https://t.me/ActiveUkrainians_bot/app?startapp=guide_diploma) · [📤 Поділитися](https://t.me/share/url?url=https%3A%2F%2Ft.me%2FActiveUkrainians_bot%2Fapp%3Fstartapp%3Dguide_diploma&text=%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B8%D0%B9%20%D0%B4%D0%B8%D0%BF%D0%BB%D0%BE%D0%BC%20%D1%83%20%D0%94%D0%B0%D0%BD%D1%96%D1%97%3A%20%D0%BE%D1%86%D1%96%D0%BD%D0%BA%D0%B0%20%D0%B1%D0%B5%D0%B7%D0%BA%D0%BE%D1%88%D1%82%D0%BE%D0%B2%D0%BD%D0%B0%20%E2%80%94%20%D0%BA%D0%BE%D1%80%D0%BE%D1%82%D0%BA%D0%BE%20%D1%83%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%BE%D1%8E)

**Сторіз (109 симв.)**

```
🎓 Оцінка українського диплома в Данії — безкоштовно, зазвичай 1–2 місяці. Як подати — у @ActiveUkrainians_bot
```
**Живі факти:** 
