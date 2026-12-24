#!/bin/bash
# Post-release batch: record the prod guide shots for reels 21 (frame 4), 22 (frame 5) and 19 (end card),
# swap in the prepared scenes (scenes.release.json), render, QA, contact sheets.
# Run from the FableCut root after the content release and the coordinator's walk:
#     bash promo/release_batch.sh            # all three
#     bash promo/release_batch.sh 22-lapse   # one (24-diploma: after guide_diploma is on prod)
# Not 03:30–07:05. Stops if release_check.py finds a missing block.
set -e
cd "$(dirname "$0")"
# hub has no system ffmpeg: use the static one in the venv (see README «Rendering on hub")
if [ -x .venv/bin/ffmpeg ]; then
  V=$PWD/.venv/bin; export PATH=$V:$PATH HYPERFRAMES_FFMPEG_PATH=$V/ffmpeg HYPERFRAMES_FFPROBE_PATH=$V/ffprobe
fi
PILOTS=${@:-"21-danish 22-lapse 19-jan2027"}
.venv/bin/python release_check.py $PILOTS
for p in $PILOTS; do
  echo "== $p"
  .venv/bin/python capture.py pilots/$p guide
  cp pilots/$p/scenes.release.json pilots/$p/scenes.json
  (.venv/bin/python finish.py pilots/$p || .venv/bin/python finish.py pilots/$p) > build/release-$p.log 2>&1
  .venv/bin/python sync_drift.py pilots/$p 2>&1 | grep -v Warn | tail -1 | cut -c1-120
  ffmpeg -loglevel error -y -i pilots/$p/out/au-$p.mp4 -vf "fps=1,scale=270:480,tile=8x4" -frames:v 1 pilots/$p/qa/contact-sheet.png
  python3 -c "import json;q=json.load(open('pilots/$p/qa/qa.json'));print('  qa', q['duration'], 's', q['size_mb'], 'MB, asr', q['asr_ratio'], q['loudness_lufs'], 'LUFS, tp', q['true_peak_db'])"
done
