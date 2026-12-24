# Календар публікацій (генерує promo/manifest.py; не редагувати вручну)

Один ролик на день, той самий у Facebook, каналі й групі. Facebook — au-ads, Telegram — au-engagement. Мітки: FB `__sfbNN`, канал `__schNN`, група `__sgrNN`.

| Дата | Ролик | Куди | Умова | Перевірити в день публікації |
|---|---|---|---|---|
| 2026-12-24 | 21-danish | telegram_channel, telegram_group | — | Facebook skipped: the owner posted it on 24.12 morning. No live numbers. |
| 2026-12-25 | 22-lapse | facebook, telegram_channel, telegram_group | — | No live numbers. Rules checked 23.12.2026 on nyidanmark.dk. |
| 2026-12-26 | 08-padel | facebook, telegram_channel, telegram_group | — | Telegram text: number of sports in «Разом» (sport_kinds, 48 on 22.12). The link is a bot deep link (?start=rz_sport_padel_…), not the mini app. |
| 2026-12-27 | 11-igu | facebook, telegram_channel, telegram_group | — | IGU from 1.01.2027: guide_igu unchanged on prod (open it once). |
| 2026-12-28 | 16-igu-pay | facebook, telegram_channel, telegram_group | — | Must go before 31.12.2026: the guide screen in the reel shows the 2026 allowance rates. |
| 2026-12-29 | 12-workpermit | facebook, telegram_channel, telegram_group | only after the coordinator's SIRI re-check at 09:41 confirms 333 000 kr (2027 level) and applications from 1.01.2027 via SIRI-certified companies | SIRI: 333 000 kr (2027 level, SIRI news 14.12.2026), application pages from 1.01.2027; the description says «станом на 24.12.2026» — update the date if re-checked. |
| 2026-12-30 | 18-games | facebook, telegram_channel, telegram_group | — | Telegram text: number of games (games_total, 120 on 23.12) — re-read prod /api/v1/games. |
| 2026-12-31 | 14-kids | facebook, telegram_channel, telegram_group | — | Daycare limits: the description says 2027 limits apply from 1.01 and 2026 limits until 31.12 — still right on 31.12, must not slip to 1.01. |
| 2027-01-01 | 24-diploma | facebook, telegram_channel, telegram_group | — | No live numbers. Doctors' stop «до кінця 2027» unchanged on stps.dk. |
| 2027-01-02 | 19-jan2027 | facebook, telegram_channel, telegram_group | only if L 64 (dental) passed — the coordinator says by 1.01; otherwise the phone frame is re-recorded first and this day moves | Telegram: no separate post — au-engagement posts its own January-changes text at 10:30 with this video (agreed 23.12). Child benefit amounts 2027. |
| 2027-01-03 | 23-phone | facebook, telegram_channel, telegram_group | — | The operators' arrangement runs to 4.03.2027 — must be out by the end of January; take it down after the 1.03.2027 re-check. |
| 2027-01-04 | 13-bank | facebook, telegram_channel, telegram_group | — | No live numbers. guide_bank unchanged on prod. |
| 2027-01-05 | 06-household | facebook, telegram_channel, telegram_group | re-record the guide frame on hub on 4.01 (no paid calls): the frame shows fuel prices dated «вт, 22 груд.» | Telegram text: lowest petrol price in Denmark (fuel_min, 13,49 kr on 24.12). |
| 2027-01-06 | 01-jobs | facebook, telegram_channel, telegram_group | check on prod by 5.01 20:00 that «Без данської» still shows at least 200 and the nearest-first list looks like the frame (Aarhus, 1 km cards); under 200 → tell the coordinator, no post | Telegram: channel 13:30 on 6.01; the group post moved to 12.01 14:30, topic 9 (coordinator via au-engagement, 24.12), gated automatically (au-engagement 24.12): on 12.01 before 14:10 au-video writes the fresh count (mini app #/jobs chip «Без данської», GET /api/v1/jobs english_total), digits only, to au_engagement_config reel:jobs_count:2027-01-12 on hub (tools/au_engagement/db.py, db.rw inside db.session(), INSERT ... ON DUPLICATE KEY UPDATE, then read back); hub oneshots.py reel0112 sets reel:ok:2027-01-12 = yes if >=200, else nothing and reel_daily skips the group post. Also update jobs_no_danish in posts.py (642 on 24.12); never within 90 minutes of another post (6.01 also has the library post). |

Далі: Weekly from Wed 13.01: W4 (bus home) or W3 (cheap flights), whichever is stronger in the 7.01 topic list; then #15 (deals, re-record first), #17 (events, not finished), and for Telegram also 02, 03, 05, 07, 09 (Facebook had them on 22.12) with numbers refreshed.
