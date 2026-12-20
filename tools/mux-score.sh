#!/usr/bin/env bash
# Attach a chosen score to the four promo videos.
# Usage: tools/mux-score.sh <option letter> <option name>   e.g. tools/mux-score.sh a ambient
# Needs the option's audio in promo/audio (see tools/music.py) and the silent videos in promo/.
set -euo pipefail
cd "$(dirname "$0")/../promo"
o="$1"; n="$2"
long="audio/option-$o-$n-75s.mp3"; short="audio/option-$o-$n-reveal-9s.mp3"
for t in ivory black; do
  # The MP3 is already loudness-normalized, so it is attached as is. Video is copied, not re-encoded.
  ffmpeg -y -loglevel error -i "youtube-$t-1920x1080.mp4" -i "$long" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "youtube-$t-1920x1080-with-score.mp4"
  ffmpeg -y -loglevel error -i "reveal-$t-1080x1920.mp4" -i "$short" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "reveal-$t-1080x1920-with-score.mp4"
done
echo "Wrote *-with-score.mp4 using option $o ($n)"
