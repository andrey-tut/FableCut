"""Telegram post texts paired with each promo video → docs/au-promo-video/posts.json + POSTS.uk.md.

Telegram HTML (b, i, a). Live facts are marked in `facts` with the value seen on 2026-12-21 and where to re-read it:
refresh them on the publish day (au-engagement publishes; nothing is posted from here).
Limits: long ≤ 600 visible chars, stories ≤ 200. Money always with 2 decimals.
"""
import html, json, pathlib, re, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "au-promo-video"
BOT = "ActiveUkrainians_bot"


def deep(section):
    return f"https://t.me/{BOT}/app?startapp={section}"


def share(section, text):
    return "https://t.me/share/url?" + urllib.parse.urlencode({"url": deep(section), "text": text}, quote_via=urllib.parse.quote)


POSTS = [
    {"pilot": "01-jobs", "video": "au-01-jobs.mp4", "section": "jobs",
     "share_text": "Робота в Данії, де вистачить англійської — назви українською",
     "long": (
         "💼 <b>Шукаєте роботу без данської?</b>\n\n"
         "У застосунку є фільтр «🇬🇧 Без данської» — вакансії, де вистачить англійської.\n\n"
         "• зараз там <b>{jobs_no_danish} вакансії</b>\n"
         "• кожна назва перекладена українською, поруч — оригінал\n"
         "• вкажіть свою адресу — найближчі будуть зверху\n\n"
         "Склад, прибирання та інші сфери — по всій Данії."),
     "stories": "💼 {jobs_no_danish} вакансії в Данії, де вистачить англійської. Назви — українською, найближчі — зверху. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"jobs_no_danish": {"value": "83", "as_of": "2026-12-21",
                                  "source": "mini app #/jobs, chip «🇬🇧 Без данської (N)» = GET /api/v1/jobs english_total",
                                  "note": "Ukrainian plural: 2–4 → «вакансії», 5–20 → «вакансій», 21/31… → «вакансія»"}},
     "placement": {"topic": "9 «Робота, пошук»",
                   "when": "Tue or Wed 18:00 — not Monday, the scheduled «AU · post · jobs» already lands in this topic at 09:00",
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
     "facts": {"bus_cph_kyiv": {"value": "507,00 kr", "as_of": "2026-12-21",
                                "source": "GET /api/v1/travel?country=UA → route København→Kyiv min_price (FlixBus)"},
               "bus_cph_kyiv_meta": {"value": "FlixBus, 18.01, 1 пересадка", "as_of": "2026-12-21",
                                     "source": "same route: carriers, cheapest_date, legs-1"}},
     "placement": {"topic": "16367 «Туризм/подорожі»",
                   "when": "Sun or Mon 18:00 — not Thursday, the scheduled «AU · post · travel» already lands in this topic at 18:00",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "04-games", "video": "au-04-games.mp4", "section": "games",
     "share_text": "16 ігор українською просто в Telegram — без завантаження",
     "long": (
         "🎮 <b>Маєте пʼять вільних хвилин? Пограйте.</b>\n\n"
         "У застосунку Активних Українців — <b>{games_count} ігор</b> просто в Telegram, нічого не треба завантажувати.\n\n"
         "• 2048, сапер, анаграми, «Три в ряд»\n"
         "• вікторина про Данію: документи, свята, міста\n"
         "• у багатьох ігор є рейтинг тижня — позмагайтеся зі своїми\n\n"
         "Зібралися компанією — є гра-шоу з ведучим українською."),
     "stories": "🎮 {games_count} ігор просто в Telegram: 2048, сапер, вікторина про Данію. З рейтингом тижня. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"games_count": {"value": "16", "as_of": "2026-12-22", "source": "mini app #/games, cards in «Усі» (prod)"}},
     "placement": {"topic": "general chat (no games topic known) — coordinator picks",
                   "when": "Sat or Sun 11:00 — leisure time",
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
     "facts": {"fuel_min": {"value": "13,49 kr", "as_of": "2026-12-22",
                            "source": "mini app #/household «Найнижча ціна в Данії» (Бензин 95 E10; Q8 and F24 only)"}},
     "placement": {"topic": "general chat — coordinator picks", "when": "Mon or Tue 19:00 — evening chores",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
    {"pilot": "07-sim", "video": "au-07-sim.mp4", "section": "sim",
     "share_text": "Данські мобільні тарифи від дешевших — з дзвінками в Україну",
     "long": (
         "📱 <b>Переплачуєте за мобільний?</b>\n\n"
         "«Мобільні тарифи» — данські SIM-тарифи від дешевших: ціна на місяць, інтернет і дзвінки.\n\n"
         "• від <b>{sim_min}</b> на місяць, без контракту\n"
         "• фільтри «до 100 kr», «50+ ГБ», «📞 Дзвінки в Україну»\n"
         "• номер можна взяти за день, онлайн\n\n"
         "<i>Ціни з сайтів операторів; умови перевіряйте перед покупкою.</i>"),
     "stories": "📱 Переплачуєте за мобільний? Данські тарифи від дешевших, з дзвінками в Україну. "
                "Відкрийте застосунок у @ActiveUkrainians_bot",
     "facts": {"sim_min": {"value": "49,00 kr", "as_of": "2026-12-22",
                           "source": "mini app #/sim first card (Lycamobile, 49 kr/міс, перші 3 міс — 19 kr)"}},
     "placement": {"topic": "general chat — coordinator picks", "when": "Thu 18:00",
                   "channel": "yes, same text + video", "stories": "video + stories text"}},
]


def visible(s):
    return len(html.unescape(re.sub(r"<[^>]+>", "", s)))


def fill(s, facts):
    return s.format(**{k: v["value"] for k, v in facts.items()})


def main():
    out, md = [], ["# Пости до промо-відео «Активні Українці» (пара: відео + текст)\n",
                   "Telegram HTML. Живі цифри — станом на 21.12.2026: у день публікації оновити (джерела в `posts.json` → `facts`). "
                   "Кнопки: inline keyboard (url). Публікує au-engagement; звідси нічого не надсилається.\n"]
    for p in POSTS:
        long_, stories = fill(p["long"], p["facts"]), fill(p["stories"], p["facts"])
        assert visible(long_) <= 600, (p["pilot"], visible(long_))
        assert visible(stories) <= 200, (p["pilot"], visible(stories))
        assert "датськ" not in long_ + stories and "підтвердити номер" not in long_ + stories
        kb = {"inline_keyboard": [[{"text": "📱 Відкрити застосунок", "url": deep(p["section"])},
                                   {"text": "📤 Поділитися", "url": share(p["section"], p["share_text"])}]]}
        out.append({**{k: p[k] for k in ("pilot", "video", "section", "facts", "placement")},
                    "parse_mode": "HTML", "long": long_, "long_template": p["long"], "long_chars": visible(long_),
                    "stories": stories, "stories_template": p["stories"], "stories_chars": visible(stories), "reply_markup": kb})
        md += [f"\n## {p['pilot']} — `{p['video']}`\n",
               f"**Куди:** топік {p['placement']['topic']}; коли: {p['placement']['when']}. Канал: {p['placement']['channel']}. "
               f"Сторіз: {p['placement']['stories']}.\n",
               f"**Довгий ({visible(long_)} симв.)**\n", "```html", long_, "```",
               f"**Кнопки:** [📱 Відкрити застосунок]({deep(p['section'])}) · [📤 Поділитися]({share(p['section'], p['share_text'])})\n",
               f"**Сторіз ({visible(stories)} симв.)**\n", "```", stories, "```",
               "**Живі факти:** " + "; ".join(f"`{k}` = {v['value']} ({v['source']})" for k, v in p["facts"].items()) + "\n"]
    (OUT / "posts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (OUT / "POSTS.uk.md").write_text("\n".join(md))
    for o in out:
        print(o["pilot"], o["long_chars"], o["stories_chars"])


if __name__ == "__main__":
    main()
