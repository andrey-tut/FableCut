# YouTube + LinkedIn: channel texts, art and the owner's steps (prepared 1.01.2027, nothing published)

Art: `docs/au-promo-video/brand/` (built by `promo/publish/xpost_brand.py` from the Telegram channel's emblem
`brand/src/tg-activeukrainians-320.jpg`, the reels' colours and Manrope). The app icon is NOT used for channel or page art:
the owner rejected it as the channel picture (1.01.2027).
**Community first (owner, 1.01.2027):** «це в першу чергу спільнота, а вже для спільноти застосунок». Channel and page texts, art
and link order name the community first; the app is one thing it made for its members.
Texts for the videos: `docs/au-promo-video/XPOST.uk.md` (plan for the uploader: `xpost.json`).
Link marks: YouTube `__syt<NN>` per Short, `__sytapp` in the long-form, `__sytch` on the channel; LinkedIn `__sli<NN>`,
`__slich` on the page (the mini app counts opens per tag, like `__sfb`/`__sch`/`__sgr`).

## YouTube channel — DONE 1.01.2027 (refresh of the existing one)

Done by the coordinator and checked on youtube.com: picture (the Telegram emblem), banner, description and the 4 links
below. Name «Aktive Ukrainere dk» and handle @AktiveUkraineredk unchanged (no rename: the owner did not ask for one).

Existing: **«Aktive Ukrainere dk»**, handle **@AktiveUkraineredk**, id `UCpTQzrZ-rUooAcwAAGy4bcw`, a brand account,
one public Short from about a year ago (interview announcement). **That old Short stays as it is.** The uploader is locked
to this channel id: if the sign-in picks any other channel it refuses before sending a byte (`YT_CHANNEL` in `xpost.py`).

- **Name / handle:** unchanged — «Aktive Ukrainere dk», @AktiveUkraineredk.
- **Avatar (live):** `docs/au-promo-video/brand/yt-avatar-800.png` · **Banner (live):** `docs/au-promo-video/brand/yt-banner-2560x1440.png`
  (everything sits inside the 1546×423 area shown on phones; check: `_banner-safe-area-check.png`)
- **Description:**

```
«Активні Українці» — волонтерська спільнота українців у Данії. Почалося в лютому 2023 з щотижневої гри в «Мафію», а сьогодні нас понад 3 000 у Telegram.

Спілкуємось українською, підтримуємо одне одного, зустрічаємось: прогулянки, настільні ігри, концерти, заняття для дітей. Усе безкоштовно, працюють волонтери. У групі пишуть ті, хто підтвердив данський номер, а спам прибираємо.

Долучайтеся до групи: https://t.me/ukrainians_cph_dk

На каналі — короткі відео українською про життя в Данії: робота, дозволи, IGU, садок, зміни в законах, заходи. Факти — з офіційних джерел. Це пояснення, а не юридична порада.

Для спільноти ми зробили й безкоштовний застосунок у Telegram: https://t.me/ActiveUkrainians_bot?startapp=home__sytch

Сайт: https://aktive-ukrainere.dk
```

- **Links** (Customization → Profile → Links; the first one shows next to the channel name and opens with one tap):
  1. Група в Telegram — `https://t.me/ukrainians_cph_dk`
  2. Telegram-канал — `https://t.me/activeukrainians`
  3. Застосунок спільноти — `https://t.me/ActiveUkrainians_bot?startapp=home__sytch`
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
- **Tagline** (≤ 120): Волонтерська спільнота українців у Данії: спілкування, підтримка, зустрічі, корисне українською
- **Logo:** keep the one the page already has · **Cover:** `docs/au-promo-video/brand/li-cover-1128x191.png` (Telegram emblem)
- **Website:** `https://t.me/ActiveUkrainians_bot?startapp=home__slich`
- **About:**

```
«Активні Українці» — волонтерська спільнота українців у Данії. Почалося в лютому 2023 з щотижневої гри в «Мафію», з березня 2023 ми зареєстрована громадська організація (CVR 43922939), а в групі в Telegram нас понад 3 000.

Що ми робимо:
• Спілкуємось і підтримуємо одне одного: робота, документи, лікарі, школа.
• Зустрічаємось: прогулянки, настільні ігри, концерти, заняття для дітей.
• Пояснюємо данські правила українською, з офіційних джерел. Це пояснення, а не юридична порада.
• Для спільноти зробили безкоштовний застосунок у Telegram: робота, житло, заходи, українські фірми.

Усе безкоштовно, працюють волонтери.
Група: https://t.me/ukrainians_cph_dk
Застосунок: https://t.me/ActiveUkrainians_bot?startapp=home__slich

Dansk: Aktive Ukrainere er en frivillig forening for ukrainere i Danmark, startet i 2023. Vi mødes, hjælper hinanden og forklarer danske regler på ukrainsk. Foreninger, kommuner og virksomheder er velkomne til at kontakte os: info@aktive-ukrainere.dk
```

Posts here: work topics only (jobs, work permit, IGU, diploma, Ukrainian companies, statistics) — now 4 of the 15
reels: 11-igu, 12-workpermit (v3), 43-ad-jobs and 53-ad-ukrbiz (the last two after their numbers are re-read).

## What the owner does (exact clicks)

### YouTube (set up 1.01.2027)

Done with the owner: Google Cloud project «Aktive Ukrainere» (`shaped-pride-473217-p9`), YouTube Data API v3 on,
consent screen in production, OAuth client «YouTube uploader (hub)» (Desktop app). Scopes, exactly:
`youtube.upload` + `youtube.readonly` — no `youtube.force-ssl`, so no captions upload and no comments through the API
(the reels have burned-in subtitles). Files on hub, 0600, outside git: `~/.config/au-youtube/client.json` (the
Cloud Console download, placed by the coordinator) and `~/.config/au-youtube/token.json` (written by the helper).

Y6. Sign in once, on air (the owner's browser is there):

```bash
cd ~/Developer/FableCut && python3 promo/publish/yt_signin.py
```

    It reads the client (air `~/.config/au-youtube/client.json` if present, else hub's, over ssh, into memory) and
    prints one URL. In the owner's browser: choose the brand account **Aktive Ukrainere dk** → if Google shows
    «hasn't verified this app»: **Advanced** → **Go to … (unsafe)** → allow both permissions → **Continue** → page
    «Готово». The helper then checks the channel: anything but `UCpTQzrZ-rUooAcwAAGy4bcw` → token revoked, nothing
    saved. On success it writes the token (0600), copies it to hub (0600, sha256 checked), deletes it on air, and hub's
    `xpost.py check-youtube` prints «OK: token refreshes, channel UCpTQzrZ… «…»».

Y7. Channel profile: done 1.01.2027 (see above). Phone verification for custom thumbnails: https://www.youtube.com/verify
    (skip if Studio already allows custom thumbnails).
Y8. After each Short is up: Studio → **Content** → **Shorts** → the Short → **Details** → **Related video** → pick
«Активні Українці: безкоштовний застосунок…» → **Save**.

### LinkedIn (once, about 5 minutes)

L1. https://www.linkedin.com/company/93636544/admin/ → **Edit page**: tagline, about, website and cover from above
    → **Save**. Name and logo stay.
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
