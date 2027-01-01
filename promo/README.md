# promo/ — vertical promo videos for «Активні Українці» (template)

Each video is a 9:16 1080×1920 HyperFrames film plus a Telegram post. The real voiceover is the clock: every scene starts on a word of the
VO, and the captions highlight each word at its forced-aligned time.

## One pilot = one folder `pilots/<nn-name>/`

| File | What |
|---|---|
| `script.json` | `engine` (speech/realtime/gemini/piper), `voice` (default `coral`, `tts.DEFAULT_VOICE`), `vo` markup: `{caption|spoken}` for what is shown vs said |
| `images.json` | generated illustrations (gpt-image-2, fixed house style in `images.py`) |
| `scenes.json` | scene list: `illus` · `wall` · `chats` · `tabs` · `chips` · `phone` · `cta`; anchors `"0"`, `"w:N"` (word index), or a word |
| `capture.json` | optional: real mini-app screen recordings for `phone` scenes (see below) |

## Pipeline

```bash
promo/.venv/bin/python promo/vo.py promo/pilots/03-travel        # TTS take → assets/vo.wav, words.json, captions.srt
promo/.venv/bin/python promo/images.py promo/pilots/03-travel    # illustrations (budget guard $5)
promo/.venv/bin/python promo/capture.py promo/pilots/03-travel   # real UI recordings → assets/screens/*.mp4
promo/.venv/bin/python promo/finish.py promo/pilots/03-travel    # compose + mix + render + mux + QA → out/, qa/qa.json
promo/.venv/bin/python promo/posts.py                            # Telegram texts → docs/au-promo-video/posts.json
```

- `finish.py --draft` renders fast; `--skip-render` remixes the audio and remuxes only.
- QA on the final MP4 covers:
  - ASR vs the script;
  - VO gaps longer than 0.6 s;
  - LUFS and true peak;
  - 5 random words: a frame (`qa/sync-*.png`) plus a 1.6 s audio window transcribed.
  - Look at the frames: the highlighted word must be the spoken one.

## Rendering on hub (set up 2026-12-24)

hub has no system ffmpeg. The venv holds static `ffmpeg`/`ffprobe` 6.0 (eugeneware/ffmpeg-static b6.1.1, darwin-arm64, SHA-256 checked).
HyperFrames ignores binaries found inside the project by name, so point it at them:

```bash
V=$PWD/promo/.venv/bin; export PATH=$V:$PATH HYPERFRAMES_FFMPEG_PATH=$V/ffmpeg HYPERFRAMES_FFPROBE_PATH=$V/ffprobe
python promo/finish.py promo/pilots/19-jan2027      # about 1 min on hub
```

Venv packages: playwright, numpy, requests, num2words. `promo/media/` is gitignored: rsync it from air.

## Screen recordings without stand access

`capture.py` serves a copy of the au-miniapp `public/` folder (never its `.env`) with `php -S` and stubs `Telegram.WebApp`. It answers `/api/v1/*`
from `capture_data/*.json` (real dumps, 2026-12-21) in the same shapes the controllers return. It records with the CDP screencast at 30 fps.

- Taps are logged to `<shot>.json`; `compose.py` draws the tap ring and the click sound from it.
- To refresh the data, re-dump the content API into `capture_data/` with the same file names.

## Rules baked in

- Phone zoom in 16:9 films (feedback on 60-longform-app v2): zoom only as far as the card/column stays whole — text at the screen edges must not be cut. Pick the zoom per shot from the content width, not one range for all.
- Music for new reels (owner 1.01.2027): quiet modern rhythmic beds (lo-fi / soft electronic, no vocals), ducked under the voice — not the piano beds. Default: `media/music/lofi-cozy-commercial-music-465985.mp3` (Pixabay Content License; source and licence in `media/music/manifest.json`, copy in `pilots/60-longform-app/music.json`).

- Write «данської», never «датської».
- In copy for members, write «авторизуватися», never «підтвердити номер».
- Never show real members' names, photos or phones.
- Use only demo data or real public content (jobs, prices, афіша events).
- Never invent attendance counts.
- Use keys only from this project's `.env`; every paid call goes to `build/spend.jsonl`.
- Music: Pixabay Content License tracks in `media/music/manifest.json` (gitignored media, source URLs kept there).
- SFX are procedural (`sfx.py`), so no licence applies.
- Voice: **coral** (`gpt-4o-mini-tts-2025-12-15`), chosen by the owner after listening (2026-12-21); it is `DEFAULT_VOICE` in `tts.py`.
- `gpt-4o-mini-tts` shuts down on 2027-01-06. Pick the replacement (realtime `gpt-realtime-*` over WebSocket — engine `realtime`, Gemini TTS, ElevenLabs…) by an A/B listen against `docs/au-promo-video/voices/` coral samples: the closest-sounding voice to coral wins, not the best ASR score. Then set `DEFAULT_VOICE`/`engine` and re-voice with `vo.py --force`.
- Copy rule (owner, 2026-12-21): first line = the pain or the fix in ≤6 words; no intro, no explanation, no «moved to Denmark» angle; hook → app → CTA, 20–25 s.
