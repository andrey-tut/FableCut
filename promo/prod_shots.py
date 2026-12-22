"""Screenshots of the live mini app as a prod QA user (au-miniapp's signing helper; the bot token never leaves hostbc).

  promo/.venv/bin/python promo/prod_shots.py <qa_id> <route> <out.png> [--wait 2.5] [--click "css"] [--dump-events out.json]

The signed URL is fetched over ssh, used once in a throwaway Playwright context, and never printed or stored.
QA ids 9000000060 (L0 guest), 61 (L1), 62 (L2, Aarhus 8000), 63 (admin) — hidden from people search and analytics.
"""
import argparse, json, subprocess

from playwright.sync_api import sync_playwright

HOST = "https://app.aktive-ukrainere.dk"


def signed_url(qa_id, env="prod", sp=None):
    assert env in ("prod", "stand")
    cmd = f"python3 /root/au_qa_url.py {env} {int(qa_id)} light"
    if sp:
        cmd = f"SP={sp} " + cmd
    out = subprocess.run(["ssh", "hostbc", cmd], capture_output=True, text=True, timeout=60, check=True).stdout.strip()
    url = out.splitlines()[-1].strip()
    assert url.startswith("https://"), "helper did not return a URL"
    return url


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("qa_id"); ap.add_argument("route"); ap.add_argument("out")
    ap.add_argument("--wait", type=float, default=2.5)
    ap.add_argument("--click", action="append", default=[])
    ap.add_argument("--css", default=".ai-assist__bubble{display:none!important}")
    ap.add_argument("--dump-events")
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    url = signed_url(a.qa_id)
    base = url.split("#")[0].split("?")[0].rstrip("/")
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="uk-UA",
                             timezone_id="Europe/Copenhagen", is_mobile=True)
        page = ctx.new_page()
        page.goto(base + "/robots.txt")
        page.goto(url)
        page.wait_for_timeout(3000)
        page.evaluate(f"location.hash = {json.dumps('#' + a.route)}")
        page.wait_for_timeout(a.wait * 1000)
        page.add_style_tag(content=a.css)
        for sel in a.click:
            page.locator(sel).first.click()
            page.wait_for_timeout(1500)
        page.screenshot(path=a.out, full_page=a.full)
        if a.dump_events:
            cards = page.evaluate("""() => [...document.querySelectorAll('article, .ev-card')].slice(0, 40).map(e => e.innerText)""")
            open(a.dump_events, "w").write(json.dumps(cards, ensure_ascii=False, indent=1))
        br.close()


if __name__ == "__main__":
    main()
