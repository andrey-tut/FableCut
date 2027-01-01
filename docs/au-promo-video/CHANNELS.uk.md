# YouTube + LinkedIn: channel texts, art and the owner's steps (prepared 1.01.2027, nothing published)

Art: `docs/au-promo-video/brand/` (built by `promo/publish/xpost_brand.py` from the app icon, the reels' colours and Manrope).
Texts for the videos: `docs/au-promo-video/XPOST.uk.md` (plan for the uploader: `xpost.json`).
Link marks: YouTube `__syt<NN>` per Short, `__sytapp` in the long-form, `__sytch` on the channel; LinkedIn `__sli<NN>`,
`__slich` on the page (the mini app counts opens per tag, like `__sfb`/`__sch`/`__sgr`).

## YouTube channel

- **Name:** Активні Українці, Данія
- **Handle:** @ActiveUkrainiansDK (suggestion; YouTube says whether it is free)
- **Avatar:** `docs/au-promo-video/brand/yt-avatar-800.png` · **Banner:** `docs/au-promo-video/brand/yt-banner-2560x1440.png`
  (everything sits inside the 1546×423 area shown on phones; check: `_banner-safe-area-check.png`)
- **Description:**

```
Короткі відео українською для українців у Данії: робота й вакансії без данської, дозволи й робоча віза, IGU, садок, зміни в законах, заходи поруч і українські фірми.

Кожен факт — з офіційного джерела і з датою перевірки. Це короткі пояснення, а не юридична порада.

Безкоштовний застосунок «Активні Українці» відкривається просто в Telegram: https://t.me/ActiveUkrainians_bot?startapp=home__sytch
```

- **Links** (Customization → Profile → Links; the first one shows next to the channel name and opens with one tap):
  1. Застосунок у Telegram — `https://t.me/ActiveUkrainians_bot?startapp=home__sytch`
  2. Telegram-канал — `https://t.me/activeukrainians`
  3. Група в Telegram — `https://t.me/ukrainians_cph_dk`
  4. Facebook — `https://www.facebook.com/102738646119471`
- **Upload defaults** (Studio → Settings → Upload defaults): language Ukrainian, category People & Blogs,
  audience «No, it's not made for kids». The uploader sets these per video anyway.

Shorts links are not clickable (YouTube Help 13748639). Clickable: the channel links above, and the long-form
`60-longform-app` (16:9, 45 s, no voice), whose description carries the link. Each Short points to it as «Related video»;
the Data API reference shows no field for that, so it is set in Studio (step Y6 below).

## LinkedIn (through JaDel)

JaDel posts either as the owner's personal profile or as a LinkedIn page (its app has the Community Management API).
For a page:

- **Name:** Активні Українці, Данія
- **Tagline** (≤ 120): Застосунок українською для українців у Данії: робота, дозволи, IGU, українські фірми
- **Logo:** `docs/au-promo-video/brand/li-logo-400.png` · **Cover:** `docs/au-promo-video/brand/li-cover-1128x191.png`
- **Website:** `https://t.me/ActiveUkrainians_bot?startapp=home__slich`
- **About:**

```
«Активні Українці» — безкоштовний застосунок українською для українців у Данії, просто в Telegram.

Робота: вакансії без данської, назви українською, найближчі — зверху.
Дозволи: робоча віза, IGU, дозвіл за спецзаконом — коротко, з офіційним джерелом і датою перевірки.
Українські фірми в Данії: кафе, бʼюті, автосервіс та інші — і безкоштовне додавання своєї фірми.
Статистика: скільки українців живе у вашій комуні.

Це короткі пояснення, а не юридична порада.
```

Posts here: work topics only (jobs, work permit, IGU, diploma, Ukrainian companies, statistics) — now 4 of the 15
reels: 11-igu, 12-workpermit (v3), 43-ad-jobs and 53-ad-ukrbiz (the last two after their numbers are re-read).

## What the owner does (exact clicks)

### YouTube (once, about 15 minutes)

Y1. https://console.cloud.google.com → project picker (top bar) → **New project** → name `au-youtube` → **Create**.
Y2. ☰ → **APIs & Services** → **Library** → search «YouTube Data API v3» → **Enable**.
Y3. ☰ → **APIs & Services** → **OAuth consent screen** → **Get started** → App name «Активні Українці uploader», your
e-mail → **Next** → Audience **External** → **Next** → your e-mail → **Create**.
Y4. **Audience** → **Publish app** → **Confirm** (status «In production»; in «Testing» the sign-in expires after 7 days —
developers.google.com/identity/protocols/oauth2). No verification needed for your own use: at sign-in Google shows
«Google hasn't verified this app» → **Advanced** → **Go to … (unsafe)**.
Y5. **Clients** → **Create client** → Application type **Desktop app** → name `hub uploader` → **Create** → copy
**Client ID** and **Client secret**. Put them on hub yourself (the secret never goes through chat):

```bash
ssh hub 'mkdir -m 700 -p ~/.au-xpost && touch ~/.au-xpost/.env && chmod 600 ~/.au-xpost/.env && nano ~/.au-xpost/.env'
```

    lines: `YT_CLIENT_ID=…` and `YT_CLIENT_SECRET=…`

Y6. Sign in once (from air; the tunnel carries Google's answer back to hub):

```bash
ssh -L 8765:127.0.0.1:8765 hub 'cd ~/Developer/FableCut && promo/.venv/bin/python promo/publish/xpost.py auth-youtube'
```

    Open the printed address in the browser of the Google account that owns the channel → pick the channel →
    **Advanced** → **Go to … (unsafe)** → tick both permissions (upload; see and edit videos and captions —
    captions and the read-back need the second) → **Continue** → page «Готово». The terminal says «saved … (0600)».

Y7. Channel: https://studio.youtube.com → **Customization** → **Profile**: picture, banner, name, handle, description,
links from above → **Publish**. Then https://www.youtube.com/verify (phone) — custom thumbnails need it.
Y8. After each Short is up: Studio → **Content** → **Shorts** → the Short → **Details** → **Related video** → pick
«Активні Українці: безкоштовний застосунок…» → **Save**.

### LinkedIn (once, about 5 minutes)

L1. (Page only) linkedin.com → **For Business** → **Create a Company Page** → texts and images from above.
L2. https://jadel.dk/app/channels → **LinkedIn** → connect → choose the page (or your profile) → **Allow**.
L3. https://jadel.dk/app/keys → new key with scopes `posts:write`, `posts:read`, `media:write` → copy `jd_sk_…`.
L4. Add to `~/.au-xpost/.env` on hub (same `nano` command as Y5): `JADEL_API_KEY=jd_sk_…` and
`JADEL_LINKEDIN_CHANNEL_ID=…` (the id of the LinkedIn channel on jadel.dk/app/channels; or tell the video session
«key is in», and it reads the id with the key).

### Then

Tell the coordinator «access is there». The video session runs `xpost.py status` and one `run --live --only youtube`
for the long-form first, shows you the result, and only then a daily schedule on hub is switched on.
