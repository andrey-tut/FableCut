"""Shared test texts for the open-source Ukrainian TTS comparison (Dec 2026).

KIDS is the spoken form of the finished reel 14-kids (numbers already verbalized,
exactly as the OpenAI pipeline reads them). EXTRA adds the words the coordinator
asked about that 14-kids lacks: «данська», «Орхус», kr amounts.
"""
KIDS = (
    "Садок у Данії може бути безкоштовним. "
    "Якщо дохід родини приблизно до двохсот двадцяти чотирьох тисяч крон на рік, за місце не платите. "
    "До шестисот дев'яноста семи тисяч — часткова знижка. "
    "Комуна зазвичай має дати місце протягом трьох місяців після заяви. "
    "Заяву на знижку подають онлайн у комуні. "
    "Як саме — відкрийте застосунок у Active Ukrainians bot."
)
EXTRA = (
    "Для багатьох безкоштовна данська може закінчитися вже навесні двадцять сьомого — попросіть комуну. "
    "Застосунок перевіряє рейси з Копенгагена, Біллунна, Орхуса й Мальме. "
    "Квиток — від ста дванадцяти крон, автобус — п'ятсот сім крон."
)
# Latin brand names: OSS front-ends have no English, so they get the Cyrillic reading.
LATIN = {"Active Ukrainians bot": "Актів Юкрейніанс бот"}

def sentences(text):
    import re
    for k, v in LATIN.items():
        text = text.replace(k, v)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

ALL = KIDS + " " + EXTRA
