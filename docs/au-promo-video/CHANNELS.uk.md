# YouTube + LinkedIn: channel texts, art and the owner's steps (prepared 1.01.2027, nothing published)

Art: `docs/au-promo-video/brand/` (built by `promo/publish/xpost_brand.py` from the app icon, the reels' colours and Manrope).
Texts for the videos: `docs/au-promo-video/XPOST.uk.md` (plan for the uploader: `xpost.json`).
Link marks: YouTube `__syt<NN>` per Short, `__sytapp` in the long-form, `__sytch` on the channel; LinkedIn `__sli<NN>`,
`__slich` on the page (the mini app counts opens per tag, like `__sfb`/`__sch`/`__sgr`).

## YouTube channel — refresh of the existing one (do not create a new channel)

Existing: **«Aktive Ukrainere dk»**, handle **@AktiveUkraineredk**, id `UCpTQzrZ-rUooAcwAAGy4bcw`, a brand account,
one public Short from about a year ago (interview announcement). **That old Short stays as it is.** The uploader is locked
to this channel id: if the sign-in picks any other channel it refuses before sending a byte (`YT_CHANNEL` in `xpost.py`).

- **Name:** Активні Українці, Данія — the app's own name, so the channel, the Shorts and the Telegram app read as one.
  (Default; to keep «Aktive Ukrainere dk» just skip the name field. YouTube allows 2 name changes per 14 days.)
- **Handle:** keep **@AktiveUkraineredk** — changing it breaks links already shared.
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
the Data API reference shows no field for that, so it is set in Studio (step Y8 below).

## LinkedIn page — refresh of the existing one, posts only as the page

Existing: **«Aktive Ukrainere»**, organization id `93636544`, 31 followers. Every post goes out as the page
(`urn:li:organization:93636544`), **never as a personal profile**. The uploader asks JaDel (GET /channels) which
LinkedIn author its channel posts as and refuses anything else: a personal profile, another page, or a channel that
is not `active` (`LI_AUTHOR` in `xpost.py`). The LinkedIn channel JaDel holds now (an account with no pages) is never used.

Note on JaDel: on connect it takes the *first* page the LinkedIn account administers. If that account administers
more than one page, JaDel may pick another one. The uploader's check then refuses, and JaDel needs a page picker
(that is a JaDel task, not done here).

- **Name:** keep **Aktive Ukrainere** (Danish employers recognise it; the 31 followers know it).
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
    A separate project: the old project's consent screen belongs to another test app, and mixing them would put that
    app's name on the sign-in and share its quota.
Y2. ☰ → **APIs & Services** → **Library** → search «YouTube Data API v3» → **Enable**.
Y3. ☰ → **APIs & Services** → **OAuth consent screen** → **Get started** → App name «Активні Українці uploader», your
e-mail → **Next** → Audience **External** → **Next** → your e-mail → **Create**.
Y4. **Audience** → **Publish app** → **Confirm** (status «In production»; in «Testing» the sign-in expires after 7 days —
developers.google.com/identity/protocols/oauth2). No verification needed for your own use: at sign-in Google shows
«Google hasn't verified this app» → **Advanced** → **Go to … (unsafe)**.
Y5. **Clients** → **Create client** → Application type **Desktop app** → name `hub uploader` → **Create** →
    **Download JSON** (file `client_secret_….json`). Put it on hub yourself, from the folder it downloaded to
    (the secret never goes through chat):

```bash
ssh hub 'mkdir -m 700 -p ~/.au-xpost' && scp ~/Downloads/client_secret_*.json hub:.au-xpost/youtube-client.json && ssh hub 'chmod 600 ~/.au-xpost/youtube-client.json'
```

Y6. Sign in once (from air; the tunnel carries Google's answer back to hub):

```bash
ssh -L 8765:127.0.0.1:8765 hub 'cd ~/Developer/FableCut && promo/.venv/bin/python promo/publish/xpost.py auth-youtube'
```

    Open the printed address in the browser of the Google account that manages the brand channel → when Google asks
    «Choose an account or a brand account» pick **Aktive Ukrainere dk** (not your personal channel) →
    **Advanced** → **Go to … (unsafe)** → tick both permissions (upload; see and edit videos and captions —
    captions and the read-back need the second) → **Continue** → page «Готово». The terminal says «saved … (0600)» and
    «channel: UCpTQzrZ-rUooAcwAAGy4bcw «…» — OK». If it names any other channel it deletes the token: sign in again.

Y7. Channel: https://studio.youtube.com → switch to **Aktive Ukrainere dk** (avatar → Switch account) →
**Customization** → **Profile**: picture, banner, name, description, links from above (handle unchanged) → **Publish**. Then https://www.youtube.com/verify (phone) — custom thumbnails need it.
Y8. After each Short is up: Studio → **Content** → **Shorts** → the Short → **Details** → **Related video** → pick
«Активні Українці: безкоштовний застосунок…» → **Save**.

### LinkedIn (once, about 5 minutes)

L1. https://www.linkedin.com/company/93636544/admin/ → **Edit page**: tagline, about, website, logo and cover from above
    → **Save**. Name stays.
L2. https://jadel.dk/app/channels → remove the current LinkedIn channel (the account with no pages) → **LinkedIn** →
    connect with a LinkedIn account that is an admin of «Aktive Ukrainere» → **Allow**. The channel should show the
    page name, not a person's name.
L3. https://jadel.dk/app/keys → new key with scopes `posts:write`, `posts:read`, `media:write`, `channels:read`
    (the last one lets the uploader check who it posts as) → copy `jd_sk_…`.
L4. On hub, yourself:

```bash
ssh hub 'touch ~/.au-xpost/.env && chmod 600 ~/.au-xpost/.env && nano ~/.au-xpost/.env'
```

    line: `JADEL_API_KEY=jd_sk_…`. The channel id is found by the page URN; no need to copy it.

### Then

Tell the coordinator «access is there». The video session runs `xpost.py status` and one `run --live --only youtube`
for the long-form first, shows you the result, and only then a daily schedule on hub is switched on.
