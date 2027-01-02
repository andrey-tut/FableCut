"""Telegram post texts paired with each promo video → docs/au-promo-video/posts.json + POSTS.uk.md.

Telegram HTML (b, i, a). Live facts are marked in `facts` with the value seen on 2026-12-21 and where to re-read it:
refresh them on the publish day (au-engagement publishes; nothing is posted from here).
Limits: long ≤ 1 024 visible chars (Telegram caption; guideline 600 — shorten a bullet, never the question or a condition), stories ≤ 200. Money always with 2 decimals.
"""
import html, json, pathlib, re, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "au-promo-video"
BOT = "ActiveUkrainians_bot"


def deep(section):
    return f"https://t.me/{BOT}/app?startapp={section}"


def share(section, text, url=None):
    return "https://t.me/share/url?" + urllib.parse.urlencode({"url": url or deep(section), "text": text}, quote_via=urllib.parse.quote)


def link(p):
    """Main button: the app section, or a bot deep link (p["url"]) for bot flows such as «Разом» (?start=rz_sport_padel)."""
    return p.get("url") or deep(p["section"])


POSTS = [
    {"pilot": "01-jobs", "video": "au-01-jobs.mp4", "section": "jobs",
     "share_text": "Вакансії в Данії англійською — назви українською",
     "long": (
         "💼 <b>Шукаєте роботу без данської?</b>\n\n"
         "У застосунку є фільтр «🇬🇧 Без данської» — вакансії, написані англійською.\n\n"
         "• зараз там <b>понад {jobs_no_danish} вакансій</b>\n"
         "• кожна назва перекладена українською, поруч — оригінал\n"
         "• вкажіть свою адресу — найближчі будуть зверху\n\n"
         "Офіс, виробництво, IT, склад, кухня — по всій Данії."),
     "stories": "💼 Понад {jobs_no_danish} вакансій у Данії англійською. Назви — українською, найближчі — зверху. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"jobs_no_danish": {"value": "700", "as_of": "2027-01-02",
                                  "source": "mini app #/jobs chip «Без данської» (742 as QA 062 on 02.01, 770 on 1.01); «понад 700», the same words as 41 and 43",
                                  "note": "round down to the hundred under the count of the day; text reads «понад N вакансій»"}},
     "placement": {"topic": "9 «Робота, пошук»",
                   "when": "Wed 6.01.2027 (coordinator 24.12; conditional: ≥200 without Danish on 5.01). Topic 9, never within 90 min of another post. Not Monday, the scheduled «AU · post · jobs» already lands in this topic at 09:00",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "02-weekend", "video": "au-02-weekend.mp4", "section": "events",
     "share_text": "Усі українські події в Данії в одній Афіші",
     "long": (
         "🎉 <b>Що робимо на вихідних?</b>\n\n"
         "Усі українські події в Данії — в Афіші, в одному місці: свята, концерти, зустрічі, події для дітей.\n\n"
         "• зараз в Афіші <b>{events_total} подій</b>, з них <b>{events_weekend}</b> — ці вихідні\n"
         "• «Ці вихідні» чи «Безкоштовно» — і бачите, що поруч\n"
         "• нема з ким піти — відмітьте «🤝 Шукаю компанію»\n"
         "• тиснете «Йду» — нагадаємо напередодні"),
     "stories": "🎉 Що робимо на вихідних? {events_total} українських подій у Данії в одній Афіші, {events_weekend} — ці вихідні. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"events_total": {"value": "88", "as_of": "2026-12-21", "source": "mini app #/events «Знайдено N» (no filters)",
                                "note": "plural: 5–20/25–30… → «подій», 21/31 → «подія», 2–4/22–24 → «події»"},
               "events_weekend": {"value": "11", "as_of": "2026-12-21", "source": "mini app #/events chip «Ці вихідні N»"}},
     "placement": {"topic": "4 «Заходи, зустрічі (плани, обговорення, пропозиції)»", "when": "Thu or Fri 17:00 — before the weekend",
                   "channel": "yes, same text + video", "stories": "video + stories text, Friday"}},
    {"pilot": "03-travel", "video": "au-03-travel.mp4", "section": "travel",
     "share_text": "Дешеві автобуси й рейси з Данії — ціни щодня",
     "long": (
         "🚌 <b>Копенгаген → Київ від {bus_cph_kyiv}</b>\n\n"
         "У застосунку є «🚌 Дешево додому» — найдешевші автобуси "
         "з Данії на найближчий місяць, і «✈️ Дешеві рейси» — Ryanair і Wizz Air з Данії, ціни перевіряємо щоранку.\n\n"
         "• календар підкаже, в який день найдешевше\n"
         "• квитки купуєте напряму в перевізника — без націнок\n\n"
         "<i>Ціна орієнтовна ({bus_cph_kyiv_meta}) — перевірте на сайті перевізника.</i>"),
     "stories": "🚌 Копенгаген → Київ від {bus_cph_kyiv}. Найдешевші автобуси й рейси з Данії — в одному місці. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"bus_cph_kyiv": {"value": "517,00 kr", "as_of": "2027-01-02",
                                "source": "app #/travel (prod, QA 062), Копенгаген → Київ (FlixBus); reel v2 says «близько 500»"},
               "bus_cph_kyiv_meta": {"value": "FlixBus, 19.01, 1 пересадка", "as_of": "2027-01-02",
                                     "source": "same route: carriers, cheapest_date, legs-1"}},
     "placement": {"topic": "16367 «Туризм/подорожі»",
                   "when": "Sun or Mon 18:00 — not Thursday, the scheduled «AU · post · travel» already lands in this topic at 18:00",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "04-games", "video": "au-04-games.mp4", "section": "games",
     "share_text": "Понад 90 ігор українською просто в Telegram — без завантаження",
     "long": (
         "🎮 <b>Маєте пʼять вільних хвилин? Пограйте.</b>\n\n"
         "У застосунку Активних Українців — <b>понад {games_count} ігор</b> просто в Telegram, нічого не треба завантажувати.\n\n"
         "• 2048, сапер, шахи, косинка, «Три в ряд»\n"
         "• вікторина про Данію: документи, свята, міста\n"
         "• у багатьох ігор є рейтинг тижня — позмагайтеся зі своїми\n\n"
         "Зібралися компанією — є гра-шоу з ведучим українською."),
     "stories": "🎮 Понад {games_count} ігор просто в Telegram: 2048, сапер, вікторина про Данію. З рейтингом тижня. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"games_count": {"value": "90", "as_of": "2027-01-02", "source": "mini app #/games (prod, QA 062): 85 game cards + 34 more in «Головоломки (35)» = 119; reel v2 says «понад 90»"}},
     "placement": {"topic": "general chat (no games topic known) — coordinator picks",
                   "when": "20.01 (calendar, only after the re-voice «понад 90 ігор»)",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "05-prices", "video": "au-05-prices.mp4", "section": "prices",
     "share_text": "Де дешевше: ціни Rema 1000, Bilka й Nemlig за кілограм чи літр",
     "long": (
         "🛒 <b>Де молоко дешевше?</b>\n\n"
         "«Де дешевше» порівнює ціни Rema 1000, Bilka й Nemlig — близько <b>{price_items} товарів</b>, за кілограм чи літр.\n\n"
         "• тиснете «Молоко», «Хліб» чи «Яйця» — найдешевше вже зверху\n"
         "• сьогодні найдешевше молоко — <b>{milk_min}</b> за літр\n"
         "• можна залишити лише свій магазин\n\n"
         "<i>Ціни з онлайн-магазинів мереж; у вашому магазині можуть трохи відрізнятися.</i>"),
     "stories": "🛒 Де молоко дешевше? Rema 1000, Bilka й Nemlig в одному списку, найдешевше за літр — зверху. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"price_items": {"value": "22 000", "as_of": "2026-12-22", "source": "mini app #/prices header («близько 22 000 товарів»)"},
               "milk_min": {"value": "8,00 kr", "as_of": "2026-12-22",
                            "source": "mini app #/prices chip «Молоко», sort «Дешевше за кг / л», first card (Nemlig, Naturmælk 1 l)"}},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "Wed 18:00 or Sat 10:00 — before shopping",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "06-household", "video": "au-06-household.mp4", "section": "household",
     "share_text": "Коли електрика найдешевша сьогодні й де найдешевше пальне поруч",
     "long": (
         "💡 <b>Коли вмикати пралку?</b>\n\n"
         "«Світло й пальне» показує ціну електрики по годинах — для Зеландії й Копенгагена та для Ютландії й Фюну.\n\n"
         "• найдешевші години сьогодні й «3 години поспіль» — для пральки чи посудомийки\n"
         "• пальне: бензин чи дизель, найдешевші заправки поруч — зверху\n"
         "• сьогодні найнижча ціна бензину в Данії — <b>{fuel_min}</b>\n\n"
         "<i>Спотова ціна біржі — без мережевих тарифів і податків; найдешевші години ті самі.</i>"),
     "stories": "💡 Коли вмикати пралку? Ціна електрики по годинах і найдешевше пальне поруч. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"fuel_min": {"value": "13,49 kr", "as_of": "2026-12-24",
                            "source": "mini app #/household «Найнижча ціна в Данії» (Бензин 95 E10; Q8 and F24 only)"}},
     "placement": {"topic": "general chat — coordinator picks", "when": "Mon or Tue 19:00 — evening chores",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "07-sim", "video": "au-07-sim.mp4", "section": "sim",
     "share_text": "Данські мобільні тарифи від дешевших — з дзвінками за кордон",
     "long": (
         "📱 <b>Переплачуєте за мобільний?</b>\n\n"
         "«Мобільні тарифи» — данські SIM-тарифи від дешевших: ціна на місяць, інтернет і дзвінки.\n\n"
         "• від <b>{sim_min}</b> на місяць, без контракту\n"
         "• фільтри «до 100 kr», «50+ ГБ», «🌍 Дзвінки за кордон»\n"
         "• номер можна взяти за день, онлайн\n\n"
         "<i>Ціни з сайтів операторів; умови перевіряйте перед покупкою.</i>"),
     "stories": "📱 Переплачуєте за мобільний? Данські тарифи від дешевших, з дзвінками за кордон. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"sim_min": {"value": "49,00 kr", "as_of": "2027-01-02",
                           "source": "mini app #/sim first card (Lycamobile, 49 kr/міс, перші 3 міс — 19 kr)"}},
     "placement": {"topic": "general chat — coordinator picks", "when": "Thu 18:00",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "08-padel", "video": "au-08-padel.mp4", "section": "sport",
     "url": "https://t.me/ActiveUkrainians_bot?start=rz_sport_padel", "button": "🎾 Знайти партнера для падела",
     "share_text": "Партнер для падела, тенісу чи бігу поруч — знайомство лише за згодою обох",
     "long": (
         "🎾 <b>Шукаєте, з ким пограти в падел?</b>\n\n"
         "Скажіть боту, що, коли й де — падел, теніс, футбол, біг, зал: усього {sport_kinds} видів спорту.\n\n"
         "• щойно поруч хтось шукає те саме — бот спитає обох\n"
         "• імена й контакти — лише коли погодились обоє\n"
         "• у застосунку: «Разом» → «🎾 Шукаю партнера», без дати\n\n"
         "<i>Вас ніхто не бачить, поки ви самі не погодитесь познайомитися.</i>"),
     "stories": "🎾 Шукаєте, з ким пограти в падел? Скажіть боту, що, коли й де — познайомимо лише за згодою обох. "
                "@ActiveUkrainians_bot",
     "facts": {"sport_kinds": {"value": "48", "as_of": "2026-12-22", "source": "au-together sport catalog, counted in the full sport list (bot ?start=rz_sport); the reel links to ?start=rz_sport_padel"}},
     "placement": {"topic": "«Спорт…» or main topic — coordinator picks", "when": "Wed 18:00",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "09-evening", "video": "au-09-evening.mp4", "section": "games",
     "share_text": "94 гри просто в Telegram — шахи, пасьянси, слова й рейтинг тижня",
     "long": (
         "🎮 <b>Нудно ввечері?</b>\n\n"
         "У застосунку — <b>{games_total}</b>, просто в Telegram: нічого не треба завантажувати.\n\n"
         "• шахи, шашки, пасьянси, слова, аркади\n"
         "• {puzzles} класичних головоломок в одній збірці «🧩 Головоломки»\n"
         "• новий рекорд — конфеті й «Поділитися»\n"
         "• рейтинг тижня: хто з наших найсильніший\n\n"
         "<i>У рейтингу ви — «Гравець #…»; ім’я — лише якщо самі ввімкнете.</i>"),
     "stories": "🎮 Нудно ввечері? {games_total} просто в Telegram — шахи, пасьянси, слова й рейтинг тижня. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"games_total": {"value": "94 гри", "as_of": "2026-12-22", "source": "mini app #/games: 59 tiles + «Головоломки (35)»"},
               "puzzles": {"value": "35", "as_of": "2026-12-22", "source": "mini app #/games collection tile"}},
     "placement": {"topic": "general chat — coordinator picks", "when": "Fri or Sat 20:00 — evening",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "10-stores", "video": "au-10-stores.mp4", "section": "stores",
     "share_text": "Коли працюють Netto, føtex і Bilka поруч на свята — відкриті зверху",
     "long": (
         "🕯 <b>Як працюють магазини на свята?</b>\n\n"
         "«Магазини на свята» показує години Netto, føtex і Bilka поруч з вами — на сьогодні, завтра й святкові дні. "
         "Відкриті — зверху.\n\n"
         "• на Святвечір відкрито <b>{netto_24}</b> Netto, føtex — {foetex_24}, Bilka зачинені\n"
         "• обираєте день і мережу; для кожного магазину — адреса, відстань і «Мапа»\n\n"
         "<i>Години від мереж Salling Group; Rema 1000, Lidl і Meny поки не показуємо.</i>"),
     "stories": "🕯 Як працюють магазини на свята? Години Netto, føtex і Bilka поруч з вами — відкриті зверху. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"netto_24": {"value": "348 з 584", "as_of": "2026-12-22", "source": "au-ingest Salling store_hours 24.12 (mostly 07:00–15:00)"},
               "foetex_24": {"value": "22 з 120", "as_of": "2026-12-22", "source": "au-ingest Salling store_hours 24.12"}},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "23.12 09:00 (time-sensitive); refresh the numbers that day. Note: 31.12 / 1.1 show «не знайшли» (outside the data window)",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "11-igu", "video": "au-11-igu.mp4", "section": "guide_igu", "button": "🎓 Як потрапити на IGU",
     "share_text": "IGU: два роки роботи в данській компанії, а данську й курси оплачує держава",
     "long": (
         "<b>Два роки роботи в данській компанії, а данську й курси оплачує держава.</b> "
         "Це IGU, і українці зі спецдозволом можуть на нього піти.\n\n"
         "• у середньому 25–29 годин роботи на тиждень і ще 23 тижні навчання за два роки\n"
         "• вік 18–49, данську знати не обов'язково\n"
         "• за роботу платить компанія за ставкою учня (вона нижча за звичайну зарплату), за навчання — комуна\n"
         "• приватний роботодавець отримує від держави до 40 000,00 kr.\n\n"
         "Важливо: це не віза, дозвіл на проживання вже має бути. Почати можна до 31.12.2027.\n\n"
         "Хто вже був на IGU? Як вам?"),
     "stories": "Без данської не беруть на роботу? Є IGU: 2 роки роботи, а мову й курси оплачує держава. "
                "Це не віза. Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "«Робота»",
                   "when": "coordinator go 22.12; guide_igu live on prod (au-miniapp c326775)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "n8n-ops 4c70fb1 docs/au/laws/IGU-AND-WORK-PERMIT.uk.md (Пост 1)"},
    {"pilot": "16-igu-pay", "video": "au-16-igu-pay.mp4", "section": "guide_igu", "button": "🎓 Як потрапити на IGU",
     "share_text": "IGU: за роботу платить компанія, за навчання — комуна",
     "long": (
         "<b>Навчаєтесь — і отримуєте гроші? Так працює IGU.</b>\n\n"
         "• за години роботи платить компанія, за ставкою учня (вона нижча за звичайну зарплату)\n"
         "• за години навчання платить комуна, виплату просять у своїй комуні\n"
         "• данська й курси безкоштовні\n"
         "• через два роки — свідоцтво й досвід; заявку в a-kasse треба подати до 2 тижнів після завершення\n\n"
         "Важливо: це не віза, дозвіл на проживання вже має бути. Почати можна до 31.12.2027, місць до 1 500 на рік.\n\n"
         "Хто вже був на IGU? Як вам?"),
     "stories": "Навчаєтесь — і отримуєте гроші? IGU: роботу оплачує компанія, навчання — комуна. "
                "Це не віза. Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "«Робота»",
                   "when": "posted 22.12; v2 02.01.2027: guide screen re-recorded with the 2027 rates (uim.dk); not the same day as reel 11",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "coordinator-checked IGU material 22.12 (LBK 466/2026, integrationogjob.dk/igu, cabiweb a-kasse 2 weeks)"},
    {"pilot": "12-workpermit", "video": "au-12-workpermit.mp4", "section": "guide_workpermit", "button": "📄 Умови й порівняння",
     "share_text": "З 1 січня робоча віза для українців — від 333 000 kr на рік: умови й порівняння",
     "long": (
         "<b>З 1 січня для робочої візи українцям може вистачити зарплати 333 000 kr на рік.</b> "
         "Але не в кожній компанії.\n\n"
         "• з 1 січня фірма подає на сертифікат SIRI, і лише після нього можна просити дозвіл для працівника\n"
         "• робота має бути на повний час і за колективною угодою\n"
         "• пенсійні внески в цю суму рахуються, житло й авто — ні\n"
         "• 333 000 kr на рік — рівень 2027 року (SIRI); за звичайною схемою у 2027 році — 571 000 kr на рік\n\n"
         "Маєте дозвіл за спецзаконом? Він тимчасовий, зараз до 17.03.2028, і роки за ним не рахуються для постійного проживання. "
         "За робочим дозволом рахуються. Подати можна, поки діє захист.\n\n"
         "Чи є у вашій компанії overenskomst?"),
     "stories": "Робоча віза: поріг зарплати знизили. З 1.1 — від 333 000 kr на рік (рівень 2027, SIRI), "
                "з колективною угодою й сертифікатом SIRI. Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "«Робота»",
                   "when": "29.12; 333 000 kr = SIRI news 14.12.2026 (2027 level), applications from 1.01.2027 via a SIRI-certified company (coordinator 24.12, re-voiced); never with «подавайте зараз»",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "n8n-ops 4c70fb1 docs/au/laws/IGU-AND-WORK-PERMIT.uk.md (Пост 2)"},
    {"pilot": "13-bank", "video": "au-13-bank.mp4", "section": "guide_bank", "button": "🏦 Банк у Данії",
     "share_text": "Банк відмовив у рахунку? Базовий рахунок, строки й куди скаржитися",
     "long": (
         "<b>Банк відмовив у рахунку? Вимагайте письмову відповідь.</b>\n\n"
         "• Якщо ви законно перебуваєте в Данії, банк має відкрити вам базовий рахунок\n"
         "• Відповідь — щонайпізніше за 10 робочих днів після повної заяви\n"
         "• Відмовити можуть лише з кількох причин і тільки письмово: у листі має бути, куди скаржитися, і зазвичай причина\n"
         "• Причину можуть не назвати, якщо йдеться про відмивання грошей\n\n"
         "Скаргу спершу подають у сам банк, а якщо не вирішили — у Det finansielle ankenævn.\n\n"
         "Скільки ви чекали на рахунок у Данії?"),
     "stories": "Банк відмовив у рахунку? Вимагайте письмову відповідь. Базовий рахунок — для всіх, хто законно в Данії. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "«Банк, NemKonto, перекази»",
                   "when": "coordinator go 22.12 (guide_bank live on prod, walked by the coordinator)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "n8n-ops au/product dff9e5c docs/au/guides/BANK.uk.md (LBK 1462 § 11); coordinator fact check 22.12"},
    {"pilot": "14-kids", "video": "au-14-kids.mp4", "section": "guide_kids", "button": "👧 Діти в Данії",
     "share_text": "Садок у Данії може бути безкоштовним: межі доходу й заява на знижку",
     "long": (
         "<b>Садок у Данії може бути безкоштовним.</b> Якщо дохід родини до 224 400 kr на рік, за місце не платять.\n\n"
         "• До 697 099 kr на рік — часткова знижка\n"
         "• Виховуєте дитину самі? Межа вища\n"
         "• Місце дають з 26 тижнів, зазвичай протягом 3 місяців після заяви\n"
         "• Заяву на знижку (friplads) подають онлайн у своїй комуні\n\n"
         "Це межі на 2027 рік. До 31 грудня діють межі 2026 року: 218 100 і 677 499 kr на рік.\n\n"
         "Скільки ви чекали на місце в садку?"),
     "stories": "Садок у Данії може бути безкоштовним: дохід родини до 224 400 kr на рік (межа 2027). "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "«Діти, школа, садок, університет»",
                   "when": "coordinator go 22.12 (guide_kids with 2027 limits live on prod, checked against BEK 1354); limits are 2027 (BEK 1354 of 16.12.2026; kk.dk, gladsaxe.dk), the 2026 limits are named for December",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "n8n-ops au/product dff9e5c docs/au/guides/KIDS.uk.md (friplads 2026); coordinator fact check 22.12; FB text also: parents pay at most 21.3 % from 1.1.2027 (LOV 1286 of 15.12.2026, read by the coordinator)"},
    {"pilot": "15-deals", "video": "au-15-deals.mp4", "section": "deals", "button": "🛒 Знижки",
     "share_text": "Знижки тижня в супермаркетах Данії: акції понад десяти мереж в одному списку",
     "long": (
         "☕ <b>Де цього тижня дешевша кава?</b>\n\n"
         "У «Знижках» — акції понад десяти мереж (Netto, Lidl, REMA 1000, føtex, Bilka та інших), зараз <b>{deals_count} пропозицій</b>.\n\n"
         "• пишете «кава» чи «масло» — усі акції на товар поруч\n"
         "• ціна за кілограм чи літр показує, що вигідніше\n"
         "• ліміт на кшталт «до 3 шт на людину» видно ще до каси\n\n"
         "Акції оновлюються щотижня, з новими буклетами мереж.\n\n"
         "Що ви купуєте лише зі знижкою?"),
     "stories": "☕ Де цього тижня дешевша кава? Акції понад десяти мереж в одному списку, ціна за кілограм поруч. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"deals_count": {"value": "2 269", "as_of": "2026-12-23", "source": "mini app #/deals «Знайдено» with all chains, 23.12 ~19:00 after the 17:50 update (re-check on the day of posting)"}},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "HOLD: recorded 23.12 ~19:00; coffee cards on screen end 24.12 (Bilka), 26.12 (føtex), 31.12 (365discount limit card) — publish by 24.12 or re-record with the next flyers; coordinator says go",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "mini app #/deals on prod (QA 061), 22.12: 13 chains, 1 591 offers; script approved by the coordinator 22.12"},    {"pilot": "18-games", "video": "au-18-games.mp4", "section": "games", "button": "🎮 Ігри",
     "share_text": "Понад 100 ігор просто в Telegram — на телефоні тепер на весь екран",
     "long": (
         "🚆 <b>У поїзді немає чим зайнятися?</b>\n\n"
         "У застосунку — <b>{games_total}</b>, і на телефоні вони тепер відкриваються на весь екран.\n\n"
         "• «Косинка»: карти тягнете пальцем\n"
         "• «Захист городу»: не пустіть жуків до картоплі\n"
         "• «П’ять літер»: вгадайте слово за шість спроб\n"
         "• рейтинг тижня: хто з наших найсильніший\n\n"
         "Нічого не треба завантажувати: грати можна просто в Telegram.\n\n"
         "У що ви граєте в дорозі?"),
     "stories": "🚆 У поїзді нудно? {games_total} просто в Telegram, на телефоні — на весь екран. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"games_total": {"value": "понад 100 ігор", "as_of": "2027-01-02", "source": "mini app #/games as QA 062, 02.01: 85 game cards + 34 more in «Головоломки (35)» = 119; the reel's voice says «понад сто» (04 on 20.01 says «понад 90», also true)"}},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "approved by the coordinator 23.12; not the same day as reel 09 (also games); re-check the game count on the day",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "mini app #/games on prod (QA 061, full screen via the test event), recorded 23.12 after the 15:15 deploy; script approved by the coordinator 23.12"},
    {"pilot": "19-jan2027", "video": "au-19-jan2027.mp4", "section": "guide_jan2027", "button": "📅 Що змінюється з 1 січня",
     "share_text": "Що змінюється в Данії з 1 січня 2027: коротко українською",
     "long": (
         "📅 <b>З 1 січня українці на kontanthjælp мають бути зайняті 37 годин на тиждень.</b>\n\n"
         "• рахують уроки данської, заняття від комуни, оплачувану роботу й зустрічі в комуні\n"
         "• хто вже отримує kontanthjælp, почне не пізніше 1 травня 2027\n"
         "• пропустили заняття без поважної причини — допомогу зменшать за ці дні\n\n"
         "Податки: перевірте forskudsopgørelse 2027 на skat.dk, особливо якщо змінили роботу.\n"
         "Допомога на дітей: до 2 років — 21 912 kr на рік, 3–6 — 17 328 kr на рік, 7–17 — 13 632 kr на рік. Робити нічого не треба.\n\n"
         "Що з цього стосується вас?"),
     "stories": "📅 З 1 січня: 37 годин на тиждень для українців на kontanthjælp, нові суми допомоги на дітей. "
                "Усі зміни — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "NOT USED (coordinator 23.12): no separate Telegram post — au-engagement posts the January changes on 2.01 10:30; this video is offered to them as that post's media",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-product JAN-2027-CHANGES v3.1 (6a84627, checked 23.12.2026): lines 1, 2, 3, 4; script and v3 cut approved by the coordinator 23.12"},
    {"pilot": "21-danish", "video": "au-21-danish.mp4", "section": "guide_danish", "button": "🗣 Уроки данської",
     "share_text": "Безкоштовні уроки данської: до 5 років — і як попросити більше часу",
     "long": (
         "⏳ <b>Приїхали в Данію навесні 2022? Безкоштовні уроки данської можуть скоро закінчитися.</b>\n\n"
         "• вчитися можна до 5 років від дня, коли вам дозволили почати, а не від приїзду; для багатьох це весна 2027 — свою дату запитайте в комуні\n"
         "• хворіли, були в декреті або працювали щонайменше 30 годин на тиждень без løntilskud і через це не могли ходити на уроки — комуна має дати стільки ж часу додатково; попросіть про це й додайте довідку\n"
         "• не встигли — комуна може дозволити вчитися далі, але не мусить\n\n"
         "Просіть відповідь письмово. Готові листи в комуну данською, з перекладом, — у застосунку.\n\n"
         "Ви вже знаєте свою дату?"),
     "stories": "⏳ Приїхали навесні 2022? Безкоштовні уроки данської можуть скоро закінчитися. "
                "Готові листи в комуну — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "general chat — coordinator picks", "when": "24.12 (publishing calendar; Facebook had it from the owner on 24.12)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "SOCIAL §21 (checked 23.12.2026, danskuddannelsesloven); approved by the coordinator 23.12"},
    {"pilot": "22-lapse", "video": "au-22-lapse.mp4", "section": "guide_lapse", "button": "🛡 Довга поїздка",
     "share_text": "Поїхали з Данії надовго? Коли дозвіл за спецзаконом може припинитися",
     "long": (
         "✈️ <b>Їдете з Данії надовго? Що варто знати про дозвіл за спецзаконом.</b>\n\n"
         "• коротка поїздка, наприклад на свята, — не проблема, якщо житло в Данії лишається за вами\n"
         "• дозвіл може припинитися, якщо ви понад 6 місяців поспіль за кордоном або відмовилися від житла\n"
         "• плануєте понад 6 місяців — подайте BF1/US ще до виїзду; уже за кордоном довше — BF2-3/US до повернення\n"
         "• для поїздки в Україну з поважною причиною є виняток, вирішує Udlændingestyrelsen\n\n"
         "Щоб повернутися, потрібна чинна opholdskort. Перевірено 23.12.2026 за nyidanmark.dk."),
     "stories": "✈️ Їдете з Данії надовго? Коли дозвіл може припинитися і яку заяву подати. "
                "Коротко — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "general chat — coordinator picks", "when": "25.12 (publishing calendar), the day after 21",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "SOCIAL §22 (checked 23.12.2026, nyidanmark.dk); approved by the coordinator 23.12; startapp=guide_lapse live since release 2 (24.12)"},
    {"pilot": "23-phone", "video": "au-23-phone.mp4", "section": "guide_phone", "button": "📱 Телефон і SIM",
     "share_text": "Український номер у Данії: чи буде доплата — коротко українською",
     "long": (
         "📱 <b>Живете в Данії з українським номером — чи буде доплата?</b>\n\n"
         "• «як удома» з 1 січня 2026 — це правило роумінгу ЄС для поїздок\n"
         "• хто живе тут постійно, тим оператор може після попередження брати доплату\n"
         "• для українців за кордоном через війну оператори домовилися про пільгові умови до 4 березня 2027; участь добровільна — уточніть у свого\n\n"
         "Ми не радимо жодного оператора. Як зберегти номер і як мати данський — коротко в застосунку.\n\n"
         "Як у вас з українським номером?"),
     "stories": "📱 Український номер у Данії: пільгові умови для українців — до 4 березня 2027. Уточніть у свого оператора. "
                "Деталі — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "READY 24.12 (frame 4 from prod, link checked); the owner posts it when the coordinator hands over 23+24; not later than January 2027; the reel expires on 4.03.2027 (recheck 1.03.2027)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-product PHONE.uk.md 2e2b80f (coordinator review 23.12, 22:30): EEAS 12.01.2026, Your Europe «Mobile roaming costs», NCEC joint statement «until 4 March 2027»"},
    {"pilot": "24-diploma", "video": "au-24-diploma.mp4", "section": "guide_diploma", "button": "🎓 Визнання дипломів",
     "share_text": "Український диплом у Данії: оцінка безкоштовна — коротко українською",
     "long": (
         "🎓 <b>Український диплом у Данії можна оцінити безкоштовно</b>\n\n"
         "• зазвичай 1–2 місяці, файли лише PDF\n"
         "• переклад документів — за ваш рахунок, але він не потрібен, якщо документ англійською або є Diploma Supplement англійською\n"
         "• оцінка — не дозвіл: про роботу вирішує роботодавець, про навчання — навчальний заклад\n"
         "• шкільні Свідоцтво й Атестат перекладати не треба\n"
         "• лікарі й медсестри з громадянством або освітою поза ЄС: нові заяви зупинені, але є виняток, якщо ви вже легально живете в Данії\n\n"
         "Як подати — коротко в застосунку. Який у вас фах?"),
     "stories": "🎓 Оцінка українського диплома в Данії — безкоштовно, зазвичай 1–2 місяці. Як подати — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "general chat — coordinator picks",
                   "when": "READY 24.12 (frame 4 from prod, link checked); the owner posts it when the coordinator hands over 23+24",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-product DIPLOMA.uk.md 147b17b (coordinator read against ufsn.dk and stps.dk 23.12, 22:30)"},
    # --- Ad reels (ad-v4 family, coordinator 28.12: daily calendar 29.12–21.01; owner: «запости все що нагенеровано, озвучено, перевірено»).
    # Hook first, «ви», few emoji, no pay figures. Live numbers sit in `facts` — re-read them on the publish day.
    {"pilot": "25-bus", "video": "au-25-bus.mp4", "section": "bus", "button": "🚌 Автобуси в Україну",
     "share_text": "Найдешевші автобуси з Данії в Україну",
     "long": (
         "🚌 <b>Додому автобусом — дешевше, ніж здається.</b>\n\n"
         "• найдешевші автобуси з Данії в Україну на найближчі тижні — зверху\n"
         "• дата й пересадки одразу видно\n"
         "• квиток купуєте напряму в перевізника\n\n"
         "Ціни орієнтовні й можуть змінитися.\n\n"
         "Коли ви востаннє їздили додому?"),
     "stories": "🚌 Найдешевші автобуси з Данії в Україну — дата й пересадки одразу видно. Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "travel (16367)", "when": "19.01 (calendar); hook frame must be re-captured first (it shows 24.12 prices and a 18.01 trip)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "reel 25 spoken text; no numbers in the text on purpose"},
    {"pilot": "26-flights", "video": "au-26-flights.mp4", "section": "flights_from_CPH", "button": "✈️ Дешеві рейси",
     "share_text": "Дешеві рейси з Данії — найдешевший день у календарі",
     "long": (
         "✈️ <b>Куди полетіти з Данії недорого? Застосунок перевіряє за вас.</b>\n\n"
         "• Ryanair і Wizz Air з Копенгагена, Біллунна, Орхуса й Мальме — регулярно\n"
         "• календар покаже найдешевший день у кожному місяці\n"
         "• квиток купуєте напряму в авіакомпанії\n\n"
         "Ціни змінюються щодня — актуальні в застосунку.\n\n"
         "Куди б ви полетіли на вихідні?"),
     "stories": "✈️ Дешеві рейси з Копенгагена, Біллунна, Орхуса й Мальме — найдешевший день у календарі. Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "travel (16367)", "when": "15.01 (calendar); hook frame must be re-captured first (it shows Rome, 24.12)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "reel 26 spoken text; no numbers in the text on purpose"},
    {"pilot": "35-stats", "video": "au-35-stats.mp4", "section": "stats", "button": "📊 Українці у вашій комуні",
     "share_text": "Скільки українців у вашій комуні — офіційні цифри",
     "long": (
         "📊 <b>Майже всі українці Данії живуть у Копенгагені? Ні.</b>\n\n"
         "• {outside_cph} — в інших комунах\n"
         "• знайдіть свою комуну — і побачите, скільки нас там і скільки нам років\n"
         "• лише офіційні цифри Статистики Данії, з датою\n\n"
         "У якій комуні живете ви?"),
     "stories": "📊 9 з 10 українців Данії живуть не в Копенгагені. Скільки нас у вашій комуні — у @ActiveUkrainians_bot",
     "facts": {"outside_cph": {"value": "девʼять із десяти", "as_of": "1.10.2026", "source": "Statistics Denmark (FOLK1AM via app #/stats)",
                               "note": "next release ~11.02.2027"}},
     "placement": {"topic": "general chat (1)", "when": "17.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "reel 35 spoken text"},
    {"pilot": "41-ad-general", "video": "au-41-ad-general.mp4", "section": "home",
     "share_text": "Застосунок для українців у Данії — рейси, робота, житло, данська",
     "long": (
         "✈️ <b>До Парижа за 112 kr? Так, буває.</b>\n\n"
         "І це лише одна з речей у застосунку:\n"
         "• рейси з Копенгагена в один бік від {flight_min}\n"
         "• понад {jobs_no_danish} вакансій у фільтрі «Без данської»\n"
         "• двокімнатне житло від {home_min} на місяць, не в Копенгагені\n"
         "• безкоштовна данська: для багатьох може закінчитися вже навесні 2027\n"
         "• компанія на падел, пробіжку чи каву\n"
         "• скільки нас у вашій комуні\n\n"
         "Українською і безкоштовно. Ціни та кількість станом на {as_of}, можуть змінитися; оренда без комунальних.\n\n"
         "Що з цього подивитеся першим?"),
     "stories": "Рейси від 112 kr, робота без данської, житло, данська — усе в одному застосунку. Відкрийте його у @ActiveUkrainians_bot",
     "facts": {"flight_min": {"value": "112,05 kr", "as_of": "02.01.2027", "source": "app #/flights from CPH (Ryanair; Paris-Beauvais 112,06)"},
               "jobs_no_danish": {"value": "700", "as_of": "02.01.2027", "source": "app #/jobs chip «Без данської» (742 as QA 062, 770 on 1.01); reel v2 says «понад 700»"},
               "home_min": {"value": "3 275,00 kr", "as_of": "02.01.2027", "source": "app #/housing cheapest «2-кімнатна» (BoligPortal, Гольстебро 41 m²)"},
               "as_of": {"value": "02.01.2027", "as_of": "02.01.2027", "source": "date of the numbers above"}},
     "placement": {"topic": "general chat (1)", "when": "21.01 (calendar, last ad reel)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/general text (Rome left out on purpose); reel 41 badges dated 27.12"},
    {"pilot": "42-ad-flights", "video": "au-42-ad-flights.mp4", "section": "flights_from_CPH", "button": "✈️ Куди полетіти",
     "share_text": "Рейси з Копенгагена від 112 kr — Лондон, Варшава, Каунас, Единбург, Мілан",
     "long": (
         "✈️ <b>Лондон. Варшава. Каунас. Единбург. Мілан. Кожен — від {flight_min}.</b>\n\n"
         "І це не помилка: квиток в один бік із Копенгагена, базовий тариф з однією маленькою сумкою.\n\n"
         "• застосунок регулярно перевіряє Ryanair і Wizz Air\n"
         "• видно найдешевший день у кожному місяці\n"
         "• квиток купуєте напряму в авіакомпанії\n\n"
         "Ціни станом на {as_of}, можуть змінитися.\n\n"
         "Куди б ви полетіли на вихідні?"),
     "stories": "✈️ Лондон, Варшава, Каунас, Единбург, Мілан — від 112,05 kr в один бік із Копенгагена. Дивіться у @ActiveUkrainians_bot",
     "facts": {"flight_min": {"value": "112,05 kr", "as_of": "28.12.2026", "source": "app #/flights (Ryanair, CPH→STN/WAW/KUN/EDI/BGY)"},
               "as_of": {"value": "28.12.2026", "as_of": "28.12.2026", "source": "date of the fares"}},
     "placement": {"topic": "travel (16367)", "when": "3.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/flights2 text; reel 42 spoken text (Rome removed)"},
    {"pilot": "43-ad-jobs", "video": "au-43-ad-jobs.mp4", "section": "jobs_nodanish", "button": "💼 Вакансії без данської",
     "share_text": "Вакансії в Данії без данської — назви українською",
     "long": (
         "💼 <b>Без данської роботи не знайти? Подивіться самі.</b>\n\n"
         "Понад {jobs_no_danish} вакансій у фільтрі «Без данської» — оголошення, де данську не вимагають або не згадують.\n\n"
         "• склад, кухня, прибирання, виробництво, офіс, IT\n"
         "• назва кожної українською, поруч оригінал\n"
         "• вкажіть своє місто — найближчі будуть зверху\n\n"
         "Кількість станом на {as_of}.\n\n"
         "Яку роботу шукаєте?"),
     "stories": "💼 Понад 700 вакансій у Данії без данської, назви українською. Дивіться у @ActiveUkrainians_bot",
     "facts": {"jobs_no_danish": {"value": "700", "as_of": "01.01.2027", "source": "app #/jobs chip «Без данської» (770 live 1.01 22:50, QA 062; reel re-voiced to «понад 700»)"},
               "as_of": {"value": "01.01.2027", "as_of": "01.01.2027", "source": "date of the count"}},
     "placement": {"topic": "jobs (9)", "when": "4.01 (calendar, Monday — keep ≥90 min from the «AU · post · jobs» 09:00 post)",
                   "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/jobs text"},
    {"pilot": "44-ad-housing", "video": "au-44-ad-housing.mp4", "section": "housing_cheap", "button": "🏠 Шукати житло",
     "share_text": "Двокімнатне житло в Данії близько 3 000 kr — приклади",
     "long": (
         "🏠 <b>2 кімнати, близько 3 000 kr на місяць. Де? Не в Копенгагені.</b>\n\n"
         "• Горсенс, 57 м²: {horsens}\n"
         "• Фредеріксгавн, 55 м²: {frederikshavn}\n"
         "• Раннерс, 66 м²: {randers}, на 6 місяців\n\n"
         "У застосунку одразу видно ціну, депозит і комунальні. Не платіть, поки не побачили житло й не підписали договір.\n\n"
         "Оренда без комунальних, BoligPortal, станом на {as_of}.\n\n"
         "У якому місті шукаєте?"),
     "stories": "🏠 Двокімнатне житло в Данії від 2 960,00 kr — не в Копенгагені. Як не втратити гроші — у @ActiveUkrainians_bot",
     "facts": {"horsens": {"value": "2 960,00 kr", "as_of": "27.12.2026", "source": "app #/housing (BoligPortal)"},
               "frederikshavn": {"value": "3 100,00 kr", "as_of": "27.12.2026", "source": "app #/housing (BoligPortal)"},
               "randers": {"value": "3 200,00 kr", "as_of": "27.12.2026", "source": "app #/housing (BoligPortal)"},
               "as_of": {"value": "27.12.2026", "as_of": "27.12.2026", "source": "date of the listings"}},
     "placement": {"topic": "general chat (1)", "when": "5.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/housing text"},
    {"pilot": "45-ad-danish", "video": "au-45-ad-danish.mp4", "section": "guide_danish", "button": "📚 Строк данської",
     "share_text": "Безкоштовна данська — до 5 років. Як повернути час",
     "long": (
         "📚 <b>Безкоштовна данська — не назавжди.</b>\n\n"
         "Її дають на строк до 5 років. Хто почав навесні 2022, для багатьох це до весни 2027.\n\n"
         "Цей час можна повернути, якщо були:\n"
         "• хвороба\n"
         "• декрет\n"
         "• робота від 30 годин на тиждень (без løntilskud)\n\n"
         "Треба попросити комуну. Готовий лист данською — у застосунку: скопіюйте й надішліть. Перевірено 23.12.2026.\n\n"
         "Коли ви почали курси?"),
     "stories": "📚 Безкоштовна данська — до 5 років. Хвороба, декрет чи робота від 30 год — час можна повернути. Готовий лист — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "general chat (1)", "when": "5.01 (calendar; moved from 20.01, coordinator 01.01)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/danish text (checked 23.12.2026)"},
    {"pilot": "46-ad-stats", "video": "au-46-ad-stats.mp4", "section": "stats", "button": "📊 Знайти свою комуну",
     "share_text": "Скільки українців у Данії і у вашій комуні",
     "long": (
         "📊 <b>Скільки нас у Данії? {total}.</b>\n\n"
         "• {employees} працюють за наймом\n"
         "• {born} малюки народилися тут за 2025 рік\n"
         "• 9 із 10 живуть поза комуною Копенгаген\n\n"
         "А скільки нас у вашій комуні? Офіційні цифри — в застосунку.\n\n"
         "Статистика Данії, 1.10.2026; працівники — липень–вересень 2026.\n\n"
         "У якій ви комуні?"),
     "stories": "📊 Нас у Данії вже 64 256. А скільки у вашій комуні? Дивіться у @ActiveUkrainians_bot",
     "facts": {"total": {"value": "64 256", "as_of": "1.10.2026", "source": "Statistics Denmark via app #/stats"},
               "employees": {"value": "31 483", "as_of": "Jul–Sep 2026", "source": "Statistics Denmark via app #/stats"},
               "born": {"value": "553", "as_of": "2025", "source": "Statistics Denmark via app #/stats"}},
     "placement": {"topic": "general chat (1)", "when": "11.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/stats text"},
    {"pilot": "48-ad-bus", "video": "au-48-ad-bus.mp4", "section": "bus", "button": "🚌 Дивитися квитки",
     "share_text": "Копенгаген → Київ автобусом — найдешевші рейси",
     "long": (
         "🚌 <b>Додому в Україну — автобусом?</b>\n\n"
         "Копенгаген → Київ — від {bus_min} в один бік ({bus_trip}).\n\n"
         "• найдешевші рейси зверху\n"
         "• дата й пересадки одразу видно\n"
         "• квиток купуєте напряму в перевізника\n\n"
         "Ціни станом на {as_of}, орієнтовні — можуть змінитися.\n\n"
         "Коли їдете додому?"),
     "stories": "🚌 Копенгаген → Київ автобусом від 519,00 kr в один бік. Найдешевші рейси — у @ActiveUkrainians_bot",
     "facts": {"bus_min": {"value": "519,00 kr", "as_of": "28.12.2026", "source": "app #/bus (FlixBus)"},
               "bus_trip": {"value": "пн, 18 січня, 1 пересадка", "as_of": "28.12.2026", "source": "app #/bus"},
               "as_of": {"value": "28.12.2026", "as_of": "28.12.2026", "source": "date of the fare"}},
     "placement": {"topic": "travel (16367)", "when": "10.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/bus text"},
    {"pilot": "49-ad-jan2027", "video": "au-49-ad-jan2027.mp4", "section": "laws_calendar", "button": "📅 Усі зміни",
     "share_text": "Що змінилося з 1 січня 2027 у Данії — коротко українською",
     "long": (
         "📅 <b>З 1 січня 2027 — нові правила. Ось головне.</b>\n\n"
         "• ліки: за рік платите не більше 4 975,00 kr\n"
         "• kontanthjælp: 37 годин на тиждень; хто вже отримує — почне не пізніше 1 травня\n"
         "• садок: батьки платять щонайбільше 21,3 % вартості (було 25 %)\n"
         "• громадський транспорт: нові ціни з 17 січня\n\n"
         "Усі зміни по датах, з офіційним джерелом. Станом на 28.12.2026; laegemiddelstyrelsen.dk, retsinformation.dk, dsb.dk.\n\n"
         "Яка зміна стосується вас?"),
     "stories": "📅 З 1 січня 2027: ліки, kontanthjælp, садок, нові ціни на проїзд з 17 січня. Усі зміни — у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "help (7)", "when": "7.01 (calendar; must go before 17.01)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/jan2027 text; no dental line (L 64)"},
    {"pilot": "50-ad-dates", "video": "au-50-ad-dates.mp4", "section": "laws_calendar", "button": "📅 Календар змін",
     "share_text": "Календар змін у Данії українською — з кнопкою «У календар»",
     "long": (
         "📅 <b>Знову дізналися про зміни запізно?</b>\n\n"
         "У застосунку — календар змін українською: що діє з 1 січня 2027 і що буде далі, з офіційним джерелом.\n\n"
         "• усі зміни по датах\n"
         "• у законі — що це означає для вас\n"
         "• кнопка «У календар»: дата — у календарі вашого телефону\n\n"
         "Про яку зміну ви дізналися запізно?"),
     "stories": "📅 Календар змін у Данії українською. Одна кнопка — і дата в календарі вашого телефону. У @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "help (7)", "when": "1.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/dates text; no dental line (L 64)"},
    {"pilot": "51-ad-events", "video": "au-51-ad-events.mp4", "section": "events_weekend", "button": "🎟 Афіша на вихідні",
     "share_text": "Куди піти на вихідних у Данії — афіша українською",
     "long": (
         "🎟 <b>Куди піти на вихідних?</b>\n\n"
         "В Афіші застосунку — понад {events_total} заходів у Данії: для дітей, спорт, музика, свята. Понад {events_free} — безкоштовні, є й українською.\n\n"
         "• що поруч з вами — угорі\n"
         "• фільтри: «Ці вихідні», «Безкоштовно», «Для дітей», «Українською»\n\n"
         "Кількість станом на {as_of}.\n\n"
         "Куди підете цими вихідними?"),
     "stories": "🎟 Понад 400 заходів у Данії, понад 200 безкоштовні. Фільтр «Ці вихідні» — у @ActiveUkrainians_bot",
     "facts": {"events_total": {"value": "400", "as_of": "28.12.2026", "source": "app #/events"},
               "events_free": {"value": "200", "as_of": "28.12.2026", "source": "app #/events filter «Безкоштовно»"},
               "as_of": {"value": "28.12.2026", "as_of": "28.12.2026", "source": "date of the count"}},
     "placement": {"topic": "general chat (1)", "when": "8.01 (calendar, Friday)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/events text"},
    {"pilot": "52-ad-together", "video": "au-52-ad-together.mp4", "section": "events", "button": "⛸ Знайти заходи",
     "share_text": "Спорт і ігри компанією для українців у Данії",
     "long": (
         "⛸ <b>Нема з ким покататися на ковзанах? Чи просто побігати?</b>\n\n"
         "У застосунку — спортивні заходи: ковзанка, паркран, сквош. Прийдіть — і познайомтеся на місці. А вдома — ігри компанією.\n\n"
         "• фільтр «Спорт» в Афіші\n"
         "• що поруч з вами — угорі\n"
         "• ігри на телефонах, до 12 гравців\n\n"
         "Чим би ви зайнялися разом?"),
     "stories": "⛸ Ковзанка, паркран, сквош — і ігри компанією до 12 гравців. Знайдіть своїх у @ActiveUkrainians_bot",
     "facts": {},
     "placement": {"topic": "sport (88276)", "when": "9.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/together text"},
    {"pilot": "53-ad-ukrbiz", "video": "au-53-ad-ukrbiz.mp4", "section": "ukrbiz", "button": "🔧 Знайти фірму",
     "share_text": "Українські фірми в Данії — найближчі зверху",
     "long": (
         "🔧 <b>Шукаєте українське кафе, манікюр чи автосервіс у Данії?</b>\n\n"
         "У застосунку — {firms} українських фірм. Напишіть, що треба, і своє місто — найближчі будуть зверху.\n\n"
         "• кафе, бʼюті, автосервіс та інші послуги\n"
         "• після авторизації дзвоніть або пишіть просто з картки\n"
         "• немає української фірми поруч — застосунок покаже всі фірми поруч\n\n"
         "Маєте фірму? Додайте її безкоштовно. Кількість станом на {as_of}."),
     "stories": "🔧 Українські фірми в Данії — кафе, бʼюті, автосервіс. Найближчі зверху — у @ActiveUkrainians_bot",
     "facts": {"firms": {"value": "513", "as_of": "28.12.2026", "source": "app #/ukrbiz"},
               "as_of": {"value": "28.12.2026", "as_of": "28.12.2026", "source": "date of the count"}},
     "placement": {"topic": "general chat (1)", "when": "6.01 (calendar)", "channel": "yes, same text + video", "stories": "video + stories text"},
     "source": "au-ads ad-v4/ukrbiz text"},
]


def visible(s):
    return len(html.unescape(re.sub(r"<[^>]+>", "", s)))


def fill(s, facts):
    return s.format(**{k: v["value"] for k, v in facts.items()})


def main():
    out, md = [], ["# Пости до промо-відео «Активні Українці» (пара: відео + текст)\n",
                   "Telegram HTML. Живі цифри — станом на 21–22.12.2026 (11–12: правила на 22.12.2026, n8n-ops 4c70fb1; 13–14: au/product dff9e5c): у день публікації оновити (джерела в `posts.json` → `facts`). "
                   "Кнопки: inline keyboard (url). Публікує au-engagement; звідси нічого не надсилається.\n",
                   "**Ритм:** один ролик на день, ніколи кілька за раз (координатор 23.12: 22.12 шість роликів вийшли за 21 хвилину, і кожен зібрав 2–5 с перегляду).\n"]
    for p in POSTS:
        long_, stories = fill(p["long"], p["facts"]), fill(p["stories"], p["facts"])
        # Telegram's caption limit is 1 024; 600 is our guideline. Over it: shorten a bullet, never the closing
        # question or a condition (coordinator 24.12).
        assert visible(long_) <= 1024, (p["pilot"], visible(long_))
        if visible(long_) > 600:
            print(f"  note: {p['pilot']} is {visible(long_)} chars (guideline 600)")
        assert visible(stories) <= 200, (p["pilot"], visible(stories))
        assert "датськ" not in long_ + stories and "підтвердити номер" not in long_ + stories
        btn = p.get("button", "📱 Відкрити застосунок")
        kb = {"inline_keyboard": [[{"text": btn, "url": link(p)},
                                   {"text": "📤 Поділитися", "url": share(p["section"], p["share_text"], p.get("url"))}]]}
        out.append({**{k: p[k] for k in ("pilot", "video", "section", "facts", "placement")},
                    "parse_mode": "HTML", "long": long_, "long_template": p["long"], "long_chars": visible(long_),
                    "stories": stories, "stories_template": p["stories"], "stories_chars": visible(stories), "reply_markup": kb})
        md += [f"\n## {p['pilot']} — `{p['video']}`\n",
               f"**Куди:** топік {p['placement']['topic']}; коли: {p['placement']['when']}. Канал: {p['placement']['channel']}. "
               f"Сторіз: {p['placement']['stories']}.\n",
               f"**Довгий ({visible(long_)} симв.)**\n", "```html", long_, "```",
               f"**Кнопки:** [{btn}]({link(p)}) · [📤 Поділитися]({share(p['section'], p['share_text'], p.get('url'))})\n",
               f"**Сторіз ({visible(stories)} симв.)**\n", "```", stories, "```",
               "**Живі факти:** " + "; ".join(f"`{k}` = {v['value']} ({v['source']})" for k, v in p["facts"].items()) + "\n"]
    (OUT / "posts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (OUT / "POSTS.uk.md").write_text("\n".join(md))
    for o in out:
        print(o["pilot"], o["long_chars"], o["stories_chars"])


if __name__ == "__main__":
    main()
