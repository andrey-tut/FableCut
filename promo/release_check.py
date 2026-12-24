"""Pre-flight for the post-release batch (reels 21, 22, 19): checks on prod, as QA user 9000000061,
that each guide route exists and shows the blocks the recording scrolls to. Prints each guide's title
(the end-card button should match it). Exit code 1 if anything is missing — then do not record.

    promo/.venv/bin/python promo/release_check.py [pilot ...]     # no pilots = all
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from prod_shots import signed_url
from playwright.sync_api import sync_playwright

NEED = {
    "21-danish": ("/guide/danish", ["Готові листи в комуну", "Скопіювати", "§ 2 e"], "🗣 Уроки данської"),
    "22-lapse": ("/guide/protection", ["Поїхали з Данії надовго", "BF1/US", "BF2-3/US", "до повернення в Данію", "opholdskort"], "✈️ Довго за кордоном"),
    "19-jan2027": ("/guide/jan2027", ["37 годин", "1 травня 2027", "forskudsopgørelse", "55 700"], "📅 Що змінюється з 1 січня"),
    "23-phone": ("/guide/phone", ["роумінговій зоні ЄС", "4 березня 2027", "Якщо ви живете в Данії постійно", "Український номер"], "📱 Телефон і SIM"),
    "24-diploma": ("/guide/diploma", ["Uddannelses- og Forskningsstyrelsen", "1–2 місяці", "Як отримати оцінку", "без MitID", "31 грудня 2027"], "🎓 Визнання дипломів"),
}

def main():
    url = signed_url(9000000061, "prod"); base = url.split("#")[0].split("?")[0].rstrip("/")
    bad = 0
    with sync_playwright() as p:
        br = p.chromium.launch()
        page = br.new_context(viewport={"width": 390, "height": 844}, locale="uk-UA").new_page()
        page.goto(base + "/robots.txt"); page.goto(url, wait_until="commit"); page.wait_for_timeout(5000)
        want = sys.argv[1:] or list(NEED)
        for pilot, (route, keys, button) in ((k, NEED[k]) for k in want):
            page.evaluate("location.hash='#/'"); page.wait_for_timeout(800)
            page.evaluate(f"location.hash='#{route}'"); page.wait_for_timeout(3000)
            page.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); page.wait_for_timeout(400)
            h = page.evaluate("location.hash"); title = page.evaluate("(document.querySelector('h1,h2')||{}).textContent||''").strip()
            body = page.evaluate("document.body.innerText").replace("\u00a0", " ").replace("\u202f", " ")
            miss = [k for k in keys if k.lower() not in body.lower()]
            ok = h == "#" + route and not miss
            bad += not ok
            print(f"{'OK ' if ok else 'NO '} {pilot:11} {h:20} title «{title}»  end-card button «{button}»" + (f"  MISSING: {miss}" if miss else ""))
        br.close()
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
