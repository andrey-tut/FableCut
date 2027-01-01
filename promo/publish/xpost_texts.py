"""YouTube + LinkedIn texts for the voiced AU reels → docs/au-promo-video/xpost.json (the uploader's plan) + XPOST.uk.md.

  python3 promo/publish/xpost_texts.py          # rebuild both files; fails on any rule below

Facts are copied from the owner-approved Facebook/Telegram texts in promo/publish/manifest.json (same dates); nothing new
is claimed. Links: https://t.me/ActiveUkrainians_bot?startapp=<target>__syt<NN> (YouTube) / __sli<NN> (LinkedIn): the
mini app counts «<target>__s<tag>» opens per tag (ukr_bot_tg_app src/Services/AppEvents.php, gap #3), like __sfb/__sch/__sgr.
Shorts: links in the description are not clickable (support.google.com/youtube/answer/13748639), so the address is written
out in full and the clickable link lives in the channel profile and the long-form «related video».
«＠» is the full-width at sign on purpose: a plain @name in a YouTube description becomes a link to a YouTube channel of
that name, which is not ours.

ready: false = the video itself shows a live number (price, count, listing) dated in `recheck`: somebody re-reads it on the
live app and sets ready true (or drops the reel) before the uploader may post it.
LinkedIn only for work topics (jobs, work permit, IGU, diploma, Ukrainian companies, statistics).
Rules: «ви»; never «не обов'язково» about permits; no claim without its date; YouTube title ≤ 100, no < >.
"""
import hashlib, json, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "au-promo-video"
BOT = "ActiveUkrainians_bot"
AT = "＠" + BOT


def tg(target, tag):
    return f"https://t.me/{BOT}?startapp={target}__s{tag}"


def yt_desc(body, link, asof, tags):
    parts = [body.strip(), f"Відкрийте в Telegram: {link}\n"
             f"У Shorts посилання не натискається: скопіюйте його або знайдіть у Telegram {AT}. "
             "Посилання, яке відкривається одним дотиком, — у профілі каналу."]
    if asof:
        parts.append(asof)
    parts.append(" ".join(tags))
    return "\n\n".join(parts)


REELS = [
    {"reel": "21-danish", "target": "guide_danish", "ready": True, "recheck": "",
     "yt_title": "Приїхали в Данію навесні 2022? Безкоштовна данська може скоро закінчитися",
     "yt_body": "Вчитися данської безкоштовно можна до 5 років від дня, коли вам дозволили почати, а не від приїзду. "
                "Для багатьох це весна 2027 — свою дату запитайте в комуні.\n\n"
                "Хворіли, були в декреті або працювали щонайменше 30 годин на тиждень без løntilskud і через це не могли "
                "ходити на уроки? Комуна має дати стільки ж часу додатково: попросіть про це й додайте довідку. "
                "Не встигли — комуна може дозволити вчитися далі, але не мусить.\n\n"
                "Просіть відповідь письмово. Готові листи в комуну данською, з перекладом, — у застосунку «Активні Українці».",
     "asof": "", "tags": ["#українцівданії", "#данія", "#данськамова", "#комуна"], "li": None},

    {"reel": "12-workpermit", "video": "promo/pilots/12-workpermit/out/au-12-workpermit-v3.mp4",
     "target": "guide_workpermit", "ready": True, "recheck": "v3 only (571 000 kr); swap the path when v3 replaces au-12-workpermit.mp4",
     "yt_title": "Робоча віза в Данії: з 2027 року може вистачити 333 000 kr на рік",
     "yt_body": "З 1 січня 2027 року українцям може вистачити зарплати 333 000 kr на рік (за звичайною схемою у 2027 році — "
                "571 000 kr на рік). Але лише на повний робочий день, за колективною угодою (overenskomst) і в компанії з "
                "окремим сертифікатом SIRI.\n\n"
                "Маєте дозвіл за спецзаконом? Він тимчасовий, зараз до 17.03.2028, і роки за ним не рахуються для постійного "
                "проживання. За робочим дозволом рахуються. Подати можна, поки діє захист.\n\n"
                "333 000 kr на рік — рівень 2027 року за даними SIRI. З 1 січня 2027 року фірма подає на сертифікат SIRI, і лише "
                "після нього можна просити дозвіл для працівника.",
     "asof": "Станом на 01.01.2027.", "tags": ["#українцівданії", "#данія", "#роботавданії", "#робочавіза", "#siri"],
     "li": "З 1 січня 2027 року для робочої візи в Данії українцям може вистачити зарплати 333 000 kr на рік. "
           "За звичайною схемою у 2027 році — 571 000 kr на рік.\n\n"
           "Але не в кожній компанії:\n"
           "– робота на повний час і за колективною угодою (overenskomst)\n"
           "– компанія має окремий сертифікат SIRI: з 1 січня 2027 року фірма подає на нього, і лише після цього можна "
           "просити дозвіл для працівника\n"
           "– пенсійні внески в цю суму рахуються, житло й авто — ні\n\n"
           "Маєте дозвіл за спецзаконом? Він тимчасовий, зараз до 17.03.2028, і роки за ним не рахуються для постійного "
           "проживання. За робочим дозволом рахуються. Подати можна, поки діє захист.\n\n"
           "Умови й порівняння двох дозволів — українською, у застосунку «Активні Українці» в Telegram: {link}\n\n"
           "Станом на 01.01.2027, за даними SIRI.\n\n"
           "#робочавіза #Данія #SIRI #українцівданії"},

    {"reel": "51-ad-events", "target": "events_weekend", "ready": True,
     "recheck": "Live 01.01.2027 22:38 (QA 062, #/events): «Знайдено 527» (video: понад 400), «Безкоштовно» 201 (понад 200 — "
                "thin margin: re-read if it waits past 3.01), music/concerts, «Українською» and «Ці вихідні» present",
     "yt_title": "Куди піти на вихідних у Данії? Понад 400 заходів, понад 200 безкоштовних",
     "yt_body": "В Афіші застосунку «Активні Українці» — понад 400 заходів у Данії: для дітей, спорт, музика, свята. "
                "Понад 200 — безкоштовні, є й українською.\n\n"
                "Що поруч з вами — угорі.\n"
                "Фільтри: «Ці вихідні», «Безкоштовно», «Для дітей», «Українською».",
     "asof": "Кількість станом на 01.01.2027.", "tags": ["#українцівданії", "#данія", "#заходиданія"], "li": None},

    {"reel": "42-ad-flights", "target": "flights_from_CPH", "ready": True,
     "recheck": "Live 01.01.2027 22:40 (QA 062, #/flights from CPH): London STN 112,05, Bergamo 112,06, Edinburgh 112,06, "
                "Kaunas 112,06, Warsaw Modlin 112,06 kr — all five still «від 112 kr»; re-read if it waits past mid-January",
     "yt_title": "Лондон, Варшава, Мілан з Копенгагена — від 112 kr в один бік",
     "yt_body": "Лондон. Варшава. Каунас. Единбург. Мілан. Кожен — від 112,05 kr: квиток в один бік із Копенгагена, "
                "базовий тариф з однією маленькою сумкою.\n\n"
                "Застосунок регулярно перевіряє Ryanair і Wizz Air.\n"
                "Видно найдешевший день у кожному місяці.\n"
                "Квиток купуєте напряму в авіакомпанії.",
     "asof": "Ціни станом на 01.01.2027, можуть змінитися.", "tags": ["#українцівданії", "#данія", "#копенгаген", "#подорожі"],
     "li": None},

    {"reel": "19-jan2027", "target": "guide_jan2027", "ready": True, "recheck": "",
     "yt_title": "З 1 січня 2027: kontanthjælp — 37 годин на тиждень і нові суми на дітей",
     "yt_body": "З 1 січня 2027 українці на kontanthjælp мають бути зайняті 37 годин на тиждень:\n"
                "у 37 годин рахують уроки данської, заняття від комуни, звичайну оплачувану роботу й зустрічі в комуні;\n"
                "хто вже отримує kontanthjælp, почне не пізніше 1 травня 2027;\n"
                "пропустили заняття без поважної причини — допомогу зменшать за ці дні. Захворіли чи не можете прийти — "
                "одразу повідомте комуну.\n\n"
                "Податки: перевірте forskudsopgørelse 2027 на skat.dk, особливо якщо змінили роботу, дорогу на роботу чи "
                "садочок. Неоподатковувана сума (personfradrag) у 2027 році — 55 700 kr на рік.\n\n"
                "Допомога на дітей (børne- og ungeydelse), на кожну дитину: до 2 років — 21 912 kr на рік, 3–6 років — "
                "17 328 kr на рік, 7–17 років — 13 632 kr на рік. Робити нічого не треба.",
     "asof": "Перевірено за офіційними джерелами 23.12.2026. Це коротке пояснення, а не юридична порада.",
     "tags": ["#українцівданії", "#данія", "#kontanthjælp", "#skat", "#2027"], "li": None},

    {"reel": "49-ad-jan2027", "target": "laws_calendar", "ready": True, "recheck": "",
     "yt_title": "З 1 січня 2027 у Данії: ліки, kontanthjælp, садок, проїзд — головне",
     "yt_body": "Ліки: за рік платите не більше 4 975,00 kr.\n"
                "Kontanthjælp: 37 годин на тиждень; хто вже отримує — почне не пізніше 1 травня.\n"
                "Садок: батьки платять щонайбільше 21,3 % вартості (було 25 %).\n"
                "Громадський транспорт: нові ціни з 17 січня.\n\n"
                "Усі зміни по датах, українською, з офіційним джерелом — у застосунку «Активні Українці».",
     "asof": "Станом на 28.12.2026. Джерела: laegemiddelstyrelsen.dk, retsinformation.dk, dsb.dk.",
     "tags": ["#українцівданії", "#данія", "#закониданії"], "li": None},

    {"reel": "50-ad-dates", "target": "laws_calendar", "ready": True, "recheck": "",
     "yt_title": "Знову дізналися про зміни в Данії запізно? Календар змін українською",
     "yt_body": "У застосунку «Активні Українці» — календар змін українською: що діє з 1 січня 2027 і що буде далі, "
                "з офіційним джерелом.\n\n"
                "Усі зміни по датах.\n"
                "У законі — що це означає для вас.\n"
                "Кнопка «У календар»: дата — у календарі вашого телефону.",
     "asof": "", "tags": ["#українцівданії", "#данія", "#закониданії"], "li": None},

    {"reel": "22-lapse", "target": "guide_lapse", "ready": True, "recheck": "",
     "yt_title": "Їдете з Данії надовго? Дозвіл за спецзаконом може припинитися",
     "yt_body": "Коротка поїздка, наприклад на свята, — не проблема, якщо житло в Данії лишається за вами.\n"
                "Дозвіл може припинитися, якщо ви понад 6 місяців поспіль за кордоном або відмовилися від житла в Данії.\n"
                "Для багатьох є виняток, якщо поїздка в Україну має поважну причину; вирішує Udlændingestyrelsen.\n"
                "Плануєте поїхати понад 6 місяців? Подайте заяву ще до виїзду: форма BF1/US на nyidanmark.dk, потрібен MitID.\n"
                "Уже за кордоном довше? Подайте заяву BF2-3/US до повернення в Данію: онлайн або в посольстві чи візовому центрі Данії.\n\n"
                "Щоб повернутися, потрібна чинна картка проживання (opholdskort).",
     "asof": "Перевірено 23.12.2026 за сторінкою Udlændingestyrelsen (nyidanmark.dk). Це коротке пояснення, а не юридична порада.",
     "tags": ["#українцівданії", "#данія", "#дозвілнапроживання", "#спецзакон", "#nyidanmark"], "li": None},

    {"reel": "08-padel", "target": None, "url": f"https://t.me/{BOT}?start=rz_sport_padel_syt08", "ready": True, "recheck": "",
     "yt_title": "Шукаєте, з ким пограти в падел у Данії? Бот знайде партнера поруч",
     "yt_body": "Скажіть боту, що, коли й де. Щойно поруч хтось шукає те саме, він спитає обох. "
                "Імена відкриються, лише якщо обоє скажуть «Так». Є теніс, футбол, біг та інші види спорту.\n\n"
                "У що граєте й у якому місті? Пишіть у коментарях.",
     "asof": "", "tags": ["#падел", "#українцівданії", "#данія", "#спорт", "#padeldanmark"], "li": None},

    {"reel": "11-igu", "target": "guide_igu", "ready": True, "recheck": "",
     "yt_title": "Без данської не беруть на роботу? IGU: два роки роботи, а данську оплачує держава",
     "yt_body": "IGU — це два роки роботи в данській компанії, а данську мову й курси оплачує держава. "
                "У середньому 25–29 годин роботи на тиждень і ще 23 тижні навчання за два роки. "
                "Вік 18–49, дозвіл за спецзаконом підходить.\n\n"
                "За роботу компанія платить за ставкою учня: вона нижча за звичайну зарплату. За навчання платить комуна.\n\n"
                "Важливо: це не віза. Дозвіл на проживання вже має бути. Почати можна до 31.12.2027.",
     "asof": "", "tags": ["#українцівданії", "#данія", "#igu", "#роботавданії", "#данськамова"],
     "li": "Два роки роботи в данській компанії, а данську мову й курси оплачує держава. Це IGU, і українці з дозволом за "
           "спецзаконом можуть на нього піти.\n\n"
           "– у середньому 25–29 годин роботи на тиждень і ще 23 тижні навчання за два роки\n"
           "– вік 18–49\n"
           "– за роботу компанія платить за ставкою учня (вона нижча за звичайну зарплату), за навчання — комуна\n"
           "– приватний роботодавець отримує від держави до 40 000,00 kr\n\n"
           "Важливо: це не віза, дозвіл на проживання вже має бути. Почати можна до 31.12.2027.\n\n"
           "Як потрапити на IGU і що показати роботодавцю — українською, у застосунку «Активні Українці» в Telegram: {link}\n\n"
           "Знаєте роботодавця, який бере на IGU? Поділіться з тим, хто шукає роботу.\n\n"
           "#IGU #Данія #українцівданії #робота"},

    {"reel": "18-games", "target": "games", "ready": True, "recheck": "",
     "yt_title": "У поїзді нудно? Понад 100 ігор просто в Telegram, на весь екран",
     "yt_body": "У застосунку «Активні Українці» — понад 100 ігор, і на телефоні вони відкриваються на весь екран:\n"
                "«Косинка»: карти тягнете пальцем;\n"
                "«Захист городу»: не пустіть колорадських жуків до картоплі;\n"
                "«П’ять літер»: вгадайте слово за шість спроб;\n"
                "а ще рейтинг тижня.\n\n"
                "Нічого не треба завантажувати: ігри відкриваються просто в Telegram.",
     "asof": "", "tags": ["#українцівданії", "#данія", "#ігри", "#telegram"], "li": None},

    {"reel": "14-kids", "target": "guide_kids", "ready": True, "recheck": "",
     "yt_title": "Садок у Данії може бути безкоштовним: межі доходу 2027 року",
     "yt_body": "Якщо дохід родини до 224 400 kr на рік, за місце в садку не платять. До 697 099 kr на рік — часткова знижка. "
                "Виховуєте дитину самі? Межа вища.\n\n"
                "З 1 січня 2027 року батьки платять не більше 21,3 % вартості місця (було 25 %), а ціну визначає комуна.\n\n"
                "Комуна має дати місце дитині з 26 тижнів, зазвичай протягом 3 місяців після заяви. "
                "Заяву на знижку (friplads) подають онлайн у своїй комуні.",
     "asof": "Межі 2027 року.", "tags": ["#українцівданії", "#данія", "#садок", "#дітивданії", "#friplads"], "li": None},

    {"reel": "43-ad-jobs", "target": "jobs_nodanish", "ready": False,
     "recheck": "NOT TRUE NOW — live 01.01.2027 22:38 (QA 062): chip «Без данської» = 770, the video says «понад 800». "
                "Post only if the count is back ≥ 800 (then set ready, the new date in asof and the LinkedIn text), or re-voice "
                "with «понад 700»",
     "yt_title": "Робота в Данії без данської: понад 800 вакансій, назви українською",
     "yt_body": "У застосунку «Активні Українці» понад 800 вакансій у фільтрі «Без данської» — оголошення, де данську не "
                "вимагають або не згадують.\n\n"
                "Склад, кухня, прибирання, виробництво, офіс, IT.\n"
                "Назва кожної українською, поруч оригінал.\n"
                "Вкажіть своє місто — найближчі будуть зверху.",
     "asof": "Кількість станом на 27.12.2026.", "tags": ["#українцівданії", "#данія", "#роботавданії"],
     "li": "Робота в Данії без данської мови — реальна. У застосунку «Активні Українці» понад 800 вакансій у фільтрі "
           "«Без данської»: оголошення, де данську не вимагають або не згадують.\n\n"
           "– склад, кухня, прибирання, виробництво, офіс, IT\n"
           "– назва кожної вакансії українською, поруч оригінал\n"
           "– вкажіть своє місто — найближчі будуть зверху\n\n"
           "Не чекайте, поки вивчите мову. Вакансії — у Telegram: {link}\n\n"
           "Кількість станом на 27.12.2026.\n\n"
           "#роботавданії #Данія #українцівданії #вакансії"},

    {"reel": "44-ad-housing", "target": "housing_cheap", "ready": False,
     "recheck": "NOT TRUE NOW — live 01.01.2027 22:38 (QA 062, #/housing, 2-кімнатна, cheapest first): the three 27.12 "
                "listings shown (Horsens 57 m² 2 960 kr, Frederikshavn 3 100 kr, Randers 3 200 kr) are gone; cheapest 2-room "
                "is 3 275 kr, then Randers 3 365, Horsens 42 m² 3 672. Needs a new cut with current listings",
     "yt_title": "2 кімнати близько 3 000 kr на місяць. Де в Данії?",
     "yt_body": "Приклади з BoligPortal:\n"
                "Горсенс, 57 м²: 2 960,00 kr\n"
                "Фредеріксгавн, 55 м²: 3 100,00 kr\n"
                "Раннерс, 66 м²: 3 200,00 kr, на 6 місяців\n\n"
                "У застосунку одразу видно ціну, депозит і комунальні. Не платіть, поки не побачили житло й не підписали "
                "договір — кнопка «Як не втратити гроші» підкаже, на що дивитися.",
     "asof": "Оренда без комунальних (+600–885 kr), станом на 27.12.2026.",
     "tags": ["#українцівданії", "#данія", "#житловданії"], "li": None},

    {"reel": "53-ad-ukrbiz", "target": "ukrbiz", "ready": True,
     "recheck": "Live 01.01.2027 22:38 (QA 062, #/ukrbiz): «Знайдено 516» ≥ the 513 the video shows (dated 28.12); our text "
                "now says «понад 500» so it stays true",
     "yt_title": "Українське кафе, манікюр чи автосервіс у Данії: понад 500 фірм поруч",
     "yt_body": "У застосунку «Активні Українці» — понад 500 українських фірм. Напишіть, що треба, і своє місто — найближчі будуть "
                "зверху.\n\n"
                "Кафе, бʼюті, автосервіс та інші послуги.\n"
                "Після авторизації дзвоніть або пишіть просто з картки.\n"
                "Немає української фірми поруч — застосунок покаже всі фірми поруч.\n\n"
                "Маєте фірму? Додайте її безкоштовно.",
     "asof": "Станом на 01.01.2027.", "tags": ["#українцівданії", "#данія", "#українськийбізнес"],
     "li": "Українських фірм у Данії більше, ніж здається. У застосунку «Активні Українці» — понад 500 українських фірм: кафе, "
           "бʼюті, автосервіс та інші послуги.\n\n"
           "– напишіть, що треба, і своє місто — найближчі будуть зверху\n"
           "– після авторизації дзвоніть або пишіть просто з картки\n"
           "– немає української фірми поруч — застосунок покаже всі фірми поруч\n\n"
           "Маєте фірму в Данії? Додайте її безкоштовно, щоб вас знаходили українці поруч: {link}\n\n"
           "Станом на 28.12.2026.\n\n"
           "#українськийбізнес #Данія #українцівданії #малийбізнес"},
]

LONGFORM = {   # goes first: the Shorts point to it as «related video»; its description link is clickable
    "reel": "60-longform-app", "longform": True, "target": "home", "tag": "ytapp", "ready": True,
    "recheck": "published 1.01.2027: v2 (voiced, coral + lo-fi bed) approved by the owner after watching it; uploaded 22:36 "
               "as https://www.youtube.com/watch?v=7uUF9UpNgAY (also the channel trailer), ledger done on hub. Cover refused "
               "(403) until the channel is phone-verified. Music: Pixabay «LoFi Cozy Commercial Music» 465985 (Content License)",
    "video": "promo/pilots/60-longform-app/out/au-60-longform-app.mp4",
    "cover": "promo/pilots/60-longform-app/out/au-60-longform-app-cover.jpg", "srt": None,
    "yt_title": "Активні Українці: безкоштовний застосунок українською для українців у Данії",
    "yt_body": "Українська кав’ярня, манікюр чи автомайстер поруч із вами в Данії — і ще багато корисного. "
               "Безкоштовний застосунок українською, просто в Telegram, нічого не треба встановлювати:\n"
               "– українські фірми поруч: подзвонити чи написати просто з картки;\n"
               "– вакансії без данської, з назвами українською;\n"
               "– афіша: спорт, заходи для дітей, музеї, є й безкоштовні;\n"
               "– календар змін у законах: що саме і з якої дати;\n"
               "– довідники: робоча віза, IGU, садок — просто й з офіційним джерелом.",
    "asof": "", "tags": ["#українцівданії", "#данія", "#telegram"], "li": None,
}

SKIPPED = {
    "16-igu-pay": "out of date: its guide screen shows the 2026 allowance rates (the manifest: must go before 31.12.2026)",
}

NO_LI = "not a work topic (LinkedIn: jobs, work permit, IGU, diploma, Ukrainian companies, statistics)"


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); s = [x for x in j["streams"] if "width" in x][0]
    return round(float(j["format"]["duration"]), 2), s["width"], s["height"]


def main():
    plan, md, errors = [], ["# AU reels → YouTube Shorts + LinkedIn (texts, not published)\n",
                            "Built by `promo/publish/xpost_texts.py`; the uploader reads `xpost.json`. "
                            "`ready: no` = re-read the live number first.\n"], []
    for i, r in enumerate([LONGFORM] + REELS):
        nn, lf = r["reel"].split("-")[0], r.get("longform", False)
        video = ROOT / (r.get("video") or f"promo/pilots/{r['reel']}/out/au-{r['reel']}.mp4")
        stem = str(video)[:-4]
        cover = ROOT / r["cover"] if r.get("cover") else pathlib.Path(stem + "-cover.png")
        srt = None if lf else pathlib.Path(stem + ".srt")
        dur, w, h = probe(video)
        yt_link = r.get("url") or tg(r["target"], r.get("tag") or "yt" + nn)
        li_link = (r.get("url") or "").replace("_syt", "_sli") or (tg(r["target"], "li" + nn) if r["target"] else "")
        desc = yt_desc(r["yt_body"], yt_link, r["asof"], r["tags"]) if not lf else "\n\n".join(
            [r["yt_body"], f"Відкрийте в Telegram: {yt_link}", f"Або знайдіть у Telegram {AT}.", " ".join(r["tags"])])
        li = r["li"].replace("{link}", li_link) if r["li"] else None
        e = {"order": i, "reel": r["reel"], "longform": lf, "ready": r["ready"], "recheck": r["recheck"],
             "video": str(video.relative_to(ROOT)), "sha256": hashlib.sha256(video.read_bytes()).hexdigest(),
             "duration_s": dur, "size": [w, h], "cover": str(cover.relative_to(ROOT)), "srt": str(srt.relative_to(ROOT)) if srt else None,
             "youtube": {"title": r["yt_title"], "description": desc, "tags": [t.lstrip("#") for t in r["tags"]],
                         "link": yt_link, "category_id": "22", "language": "uk", "made_for_kids": False,
                         "privacy": "public"},
             "linkedin": ({"text": li, "link": li_link} if li else {"skip": NO_LI})}
        t = r["yt_title"]
        checks = [(len(t) <= 100, f"title {len(t)} > 100"), (not re.search(r"[<>]", t + desc), "angle bracket"),
                  (len(desc) <= 5000, "description > 5000"), (3 <= len(r["tags"]) <= 5, "3-5 hashtags"),
                  ((dur <= 180 and h > w) if not lf else (w > h and 30 <= dur <= 60), "format (Short ≤ 180 s vertical / 16:9 30-60 s)"),
                  (cover.exists() and (lf or srt.exists()), "cover/srt"),
                  (("__s" + (r.get("tag") or f"yt{nn}")) in yt_link or f"_syt{nn}" in yt_link, "yt tag")]
        blob = t + desc + (li or "")
        checks += [(not re.search(r"не\s+обов.язков", blob, re.I), "«не обов'язково»"),
                   (not re.search(r"\bти\b|\bтобі\b|\bтвій\b", blob, re.I), "«ти» form"),
                   (not re.search(r"датськ|переїхав", blob, re.I), "forbidden word")]
        if li:
            checks += [(len(li) <= 3000, "LinkedIn > 3000"), (li_link.startswith("https://") and li_link in li, "LinkedIn link"),
                       (f"__sli{nn}" in li_link, "li tag")]
        errors += [f"{r['reel']}: {msg}" for ok, msg in checks if not ok]
        plan.append(e)
        md += [f"\n## {i}. {r['reel']} — ready: {'yes' if r['ready'] else 'no'}\n",
               f"`{e['video']}` · {dur} s · sha256 {e['sha256'][:12]}\n"]
        if r["recheck"]:
            md.append(f"\n> Recheck: {r['recheck']}\n")
        md += [f"\n**YouTube title** ({len(t)}): {t}\n", "\n**YouTube description**\n\n```\n" + desc + "\n```\n"]
        md.append("\n**LinkedIn**\n\n```\n" + li + "\n```\n" if li else f"\n**LinkedIn**: skip — {NO_LI}\n")
    md.append("\n## Skipped\n\n" + "\n".join(f"- {k}: {v}" for k, v in SKIPPED.items()) + "\n")
    if errors:
        raise SystemExit("xpost texts fail:\n  " + "\n  ".join(errors))
    (OUT / "xpost.json").write_text(json.dumps({"generated_by": "promo/publish/xpost_texts.py", "bot": BOT,
                                                "skipped": SKIPPED, "reels": plan}, ensure_ascii=False, indent=1) + "\n")
    (OUT / "XPOST.uk.md").write_text("".join(md))
    print(f"{len(plan)} reels, {sum(p['ready'] for p in plan)} ready, "
          f"{sum('text' in p['linkedin'] for p in plan)} LinkedIn → {OUT / 'xpost.json'}")


if __name__ == "__main__":
    main()
