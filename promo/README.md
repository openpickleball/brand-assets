# Promo content

Social images, short videos and a longer YouTube video for OPEN, with the scripts and rules used to make them. Everything here is built from the files in this repository, so it can be re-rendered or changed without any design tool.

## Before you publish

- The OPEN name and logo need permission until brand guidelines are published (see the [root README](../README.md)). These files carry no "draft" marking, so confirm clearance first.
- Only say what is true today. No OPEN rating is live. The app is open to players, but every rating in it is a demonstration rating. Promises about the future use "will". Add nothing about the rating method, accuracy, player numbers or a roadmap with dates.
- Never name or compare against another rating system.
- Copy style (from the frontend's `site/PRODUCT.md`): short plain sentences, no emojis, no em dashes, "open-source" with a hyphen, and "player", "match" and "organizer" instead of "user".

The copy comes from the public site (openpb.org). If the site's copy changes, check these files again.

## What is here

| Folder | Contents |
| ------ | -------- |
| `promo/*.png` | 8 images at 1080 x 1350: a post and a 3-slide carousel, each in black and ivory |
| `promo/reveal-*-with-score.mp4` | 9 s vertical reveal video with music, 1080 x 1920, black and ivory. For Reels, Shorts and TikTok |
| `promo/youtube-*-with-score.mp4` | 75 s explainer with music, 1920 x 1080, black and ivory |
| `promo/reveal-*.mp4`, `promo/youtube-*.mp4` | The same videos without sound (masters) |
| `promo/youtube-channel/` | YouTube channel logo (the white OPEN mark on black, 800 x 800 and 1600 x 1600 PNG; YouTube crops it to a circle, and the mark stays well inside) and the channel banner (2560 x 1440, black and ivory). All the banner text sits in the 1546 x 423 center area that every device shows. The ball is for TV screens |
| `promo/audio/` | Six score options as MP3, each in a 75 s and a 9 s length, with the music [license](audio/LICENSE.md) (CC BY 4.0) |
| `promo/music-previews/` | Ivory videos with each score option attached, for comparing |
| `drafts/` | The editable sources (HTML) and `build.py` |
| `tools/` | Render and music scripts, and `mux-score.sh` |

The `*-with-score.mp4` files are the finished videos, with the chosen score (option F, Bounce) attached. The other `.mp4` files in `promo/` are the silent masters. See [Music](#music).

## Design rules used

- **Layout:** logo mark and OPEN wordmark top-left, the full name "Open Pickleball Evaluation Network" in small spaced capitals in the opposite (bottom-right) corner.
- **Type** (as on the frontend): Krona One for the wordmark only. Instrument Sans for everything else, headlines at weight 500 with -0.025em tracking, labels in small spaced capitals.
- **Themes:** black (`#000000`) and ivory (`#f7f3e8`), both complete, used as light and dark pairs. Colors are in `colors.json`.
- **Ball:** black theme uses the grey horizon artwork. Ivory theme uses the frontend's gradient map (`#ball-green` in the frontend's `site/public/index.html`) so the ball is pickleball green, masked to the ball's outline and faded into the page.
- **Motion:** slow and eased, with fades only. No bounces.
- **Text:** one idea per piece. Headline: "Your pickleball rating, always free."

## How the content is made

```
drafts/index.html, drafts/youtube.html     editable sources (relative asset paths)
        |  python3 drafts/build.py
        v
drafts/open-promo-drafts.html, drafts/open-promo-youtube.html     standalone, assets embedded
        |  node tools/render.mjs <images|story|ivory|black>
        v
promo/*.png, promo/*.mp4     frame-by-frame captures, encoded with ffmpeg
        |  python3 tools/music.py  +  tools/mux-score.sh
        v
promo/*-with-score.mp4
```

1. **Edit the sources.** `drafts/index.html` holds the posts, carousels and 9:16 videos. `drafts/youtube.html` is a timed scene player for the YouTube video (scenes, durations and delays are in the file). Open either one in a browser to preview. The standalone builds also work when opened from a file.
2. **Build the standalone pages:** `python3 drafts/build.py`. This embeds the fonts, logo and images so the files work anywhere.
3. **Render.** The renderer opens the standalone page in headless Chromium, pauses the animations and steps them one frame at a time, so the result does not depend on machine speed. ffmpeg then encodes H.264 at 30 fps.

### Setup

```bash
brew install ffmpeg
cd tools && npm install
```

A Chromium browser is needed (Chrome, Edge or Chromium is found automatically, or set `CHROME_PATH`). For the music: `python3 -m venv .venv && .venv/bin/pip install numpy scipy`.

### Render commands

```bash
node tools/render.mjs images   # the 8 PNGs
node tools/render.mjs story    # the two 9:16 videos (about 2 minutes)
node tools/render.mjs ivory    # the YouTube video, light (about 10 minutes)
node tools/render.mjs black    # the YouTube video, dark
node tools/render.mjs channel  # the YouTube channel logo and banners (needs the standalone build first)
```

Frames go to a temporary folder (`FRAMES_DIR` to change). The YouTube render is 2,250 frames per theme, so run `ivory` and `black` in parallel if you like.

## The YouTube video script (75 s, no voiceover)

| # | Scene | Time | On screen |
|---|-------|------|-----------|
| 1 | Hook | 7 s | The ball rises, then "Your pickleball rating, always free." |
| 2 | What it is | 8 s | "A free, open-source pickleball rating system." "Built by volunteers. No paywall, no subscriptions, no ads." |
| 3 | How it works | 11 s | 1. You play. 2. Open code rates it. 3. You see your rating. |
| 4 | Promises | 12 s | Free, forever. Open. No one controls it. Your data goes with you. One standard. |
| 5 | Nothing to give up | 7 s | "Keep your current rating." Send matches to OPEN and every other rating you use. |
| 6 | Where we are | 10 s | "The app is open to players. No OPEN rating is live yet." Ratings in the app are demonstrations. Done and Next lists. |
| 7 | Get involved | 12 s | Players, organizers and apps, developers, everyone else |
| 8 | Call to action | 8 s | "Want to know more? openpb.org (arrow). Get updates. Join in. Help build it." |

The status ("not live yet", "demonstration ratings") appears only in scene 6, on purpose, so it is said once and clearly.

## Music

**Chosen: option F, Bounce** (warm version). It is attached to the finished videos.

The scores are original, synthesized by `tools/music.py` (D and E add synthesized drums and bass) (no samples or third-party music, so no licensing). A, B and C proved too calm for a sports audience (feedback: "feels like meditation"), so D and E were added with real drums and tempo. All six use the same chords and are timed to the YouTube scenes: notes land as each step, promise and involvement row appears, and the track resolves on the call to action.

| Option | Feel |
| ------ | ---- |
| A · Ambient | A slow pad with sparse bells. The most restrained |
| B · Pulse | Soft plucked arpeggios and a gentle low pulse that builds. More drive |
| C · Keys | Warm electric-piano chords, soft bass and a light shaker. Relaxed and polished |
| D · Drive | 120 bpm. Four-on-the-floor kick, claps, bass and bright plucks, with risers and hits on the scene changes. The most energetic |
| E · Groove | 90 bpm. A swung, laid-back beat with syncopated bass and warm keys stabs. Rhythmic but relaxed |
| F · Bounce | 120 bpm. Playful but polished: warm marimba, bouncy bass, soft finger snaps, shaker and bongos, with a little marimba run into each later scene change. A brighter earlier take is kept as `option-f-bounce-bright`. Inspired by the light, friendly feel of casual sports-game music, with an original tune |

```bash
# regenerate one option (a to e) at both lengths
.venv/bin/python tools/music.py youtube /tmp/a-75s.wav a
.venv/bin/python tools/music.py short   /tmp/a-reveal-9s.wav a
# normalize to MP3 (about -18 LUFS for the long video, -16 for the short one)
ffmpeg -i /tmp/a-75s.wav -af loudnorm=I=-18:TP=-2:LRA=7 -b:a 192k promo/audio/option-a-ambient-75s.mp3
ffmpeg -i /tmp/a-reveal-9s.wav -af loudnorm=I=-16:TP=-2:LRA=9 -b:a 192k promo/audio/option-a-ambient-reveal-9s.mp3
# once chosen, attach it to all four videos
tools/mux-score.sh a ambient
```

These were checked by loudness and level measurements only. Listen before choosing, and consider a licensed or commissioned track for a final version.

## Rights and licensing of the music

- The scores are generated from code (`tools/music.py`). They use no samples, no recordings and no third-party music, and they copy no existing melody. "Inspired by" a style (for example a game's light, bouncy feel) means the instruments and mood, never a tune, a sound effect or a name. Do not describe the music as being from or like a specific game or brand when posting.
- The tracks were not composed by a human, so copyright protection for them is uncertain in some countries (in the US, purely machine-generated work may not qualify). In practice this means nobody else holds rights in them, and OPEN may find it hard to stop others reusing them. To give them a clear license anyway, the music is offered under CC BY 4.0. See [audio/LICENSE.md](audio/LICENSE.md) for what it covers and how to credit. The OPEN name and logo are not part of that license.
- Platforms' automatic copyright systems can wrongly flag any audio. If a video is flagged, dispute it and point to this repository, where the code that generated the track is public.
- This is practical guidance, not legal advice. For a final brand track, use a licensed or commissioned piece with a written license.

## Still open

- Confirm logo and name permission.
- Optional: a voiceover or captions file made from the scene script above.
- The 9:16 reveal and the carousel do not include a call to action. Add the openpb.org line in the caption or description when posting.
