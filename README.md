# awa-video-reel

A free, open-source Claude Code skill by Awa K. Penn that edits your short videos so every visual and sound lands on the words you say. **Now updated for Claude Opus 5.6.** MIT licence.

**[Download awa-video-reel.zip](https://github.com/Awa67572/awa-video-reel/releases/latest/download/awa-video-reel.zip)**

## Install: paste one line

1. Open the Claude desktop app ([claude.com/download](https://claude.com/download)) and click the **Code** tab. You need a paid Claude plan.
2. Paste this and press Enter:

```
Install the awa-video-reel skill for me from github.com/Awa67572/awa-video-reel. Follow its INSTALL.md and install anything I don't have.
```

3. Say yes when it asks. Then restart the app, drag in a video and type `/awa-video-reel`.

Prefer to do it by hand? The steps are in [`INSTALL.md`](awa-video-reel/INSTALL.md).

The full source code is in the [`awa-video-reel`](awa-video-reel) folder on this page, so you can read every file before you install anything. The zip is that same folder.

<p align="center"><img src="preview.gif" width="320" alt="awa-video-reel at work: face-tracked effects, captions, website b-roll, then the prompt pasted into Claude Code"></p>

## What it does

Drop in a video (up to 1 minute) and type `/awa-video-reel`. It adds:

- 48 face-tracked effects (stamps, toggles, phone fans, checklists and more)
- captions with your keywords highlighted, plus title, stat, list and call-to-action cards
- punch-ins, a slow push and an optional cinematic look
- music that dips under your voice, and a sound on every change
- website b-roll: mention a site and it asks if you want it recorded, then opens it in Chrome and scrolls and clicks with a visible cursor
- the follow-through: copy a prompt on the site, paste it into a real Claude Code window with your details typed in, then the result playing
- an optional "Follow for more" card with your handle

It shows you the plan first and renders only after you say yes. You get two MP4s: one with music, one without.

## New in 1.2 (Claude Opus 5.6)

- **3 big new effects.** `black-hole`: the room falls into a burning black hole behind you. `clone-tunnel`: a neon tunnel full of moving copies of you. `glass-break`: the room cracks and bursts like glass on the word you choose.
- **It checks its own work.** After every render, Claude looks at three moments of each effect, card, b-roll and camera move, and fixes what it finds before you see the video.
- **It looks before it plans.** Claude studies 12 pictures from your video first, so the edit fits how you're framed.
- **Steadier effects.** They stay on your face when your hands come up. On our test clip the biggest jump between two pictures went from 7.7% of the picture's width to 0.4%.
- **Captions that read better.** Fewer single words flashing by, and lines that break where you'd pause.
- **Smoother website recordings.** Every picture is taken at the exact speed it plays. Cookie banners are declined and pop-ups are moved out of the way.
- **Easier to install.** One line to paste, on Windows and Mac.
- **Other languages.** Tell Claude which language you speak in the video.
- **It never replaces an older edit** in your Downloads folder.

## What's in the code

| Folder | What it is |
|---|---|
| [`SKILL.md`](awa-video-reel/SKILL.md) | The instructions Claude follows, step by step |
| [`scripts/`](awa-video-reel/scripts) | The editing pipeline: `setup.sh` (first-run install), `prepare.sh` (checks and transcribes your video), `broll.py` (b-roll), `hf_build.py` (captions, cards and layout), `mix.py` (music and sound), `render.sh` (puts it all together), `look.py` (the check at the end) |
| [`recorder/`](awa-video-reel/recorder) | `record.mjs` records a website in your Chrome. `claude_session.mjs` and `render_cast.mjs` record and replay the Claude Code window |
| [`remotion/`](awa-video-reel/remotion) | The intro and "Follow for more" cards |
| [`effects/`](awa-video-reel/effects) | The face-tracked effects engine (MIT licence in [`effects/LICENSE`](awa-video-reel/effects/LICENSE)) |
| [`music/`](awa-video-reel/music) and [`sfx/`](awa-video-reel/sfx) | Free music and sound effects, with their credits |

**What it does on your computer:**
- Your video is transcribed and edited on your own machine, with ffmpeg, Python, HyperFrames and Remotion.
- The first run installs its tools from PyPI and npm: numpy, OpenCV, Pillow, MediaPipe, faster-whisper and ModernGL (optional, for the three new effects); Puppeteer, xterm.js and Remotion. You can see the lists in [`effects/requirements.txt`](awa-video-reel/effects/requirements.txt), [`recorder/package.json`](awa-video-reel/recorder/package.json) and [`remotion/package.json`](awa-video-reel/remotion/package.json).
- Website b-roll opens sites as a logged-out visitor. It never signs in, buys or submits anything.
- The Claude Code b-roll only pastes, types and presses Enter. It never approves anything, so nothing runs.

## What you need

A paid Claude plan with Claude Code, Google Chrome (or Edge), Node.js 20+, Python 3.11 or 3.12, ffmpeg and, on Windows, Git. If you paste the line above, Claude installs the missing ones for you. The full list is in [`INSTALL.md`](awa-video-reel/INSTALL.md).

## Licence

awa-video-reel is open source under the [MIT licence](LICENSE): use it, change it and share it, free, including for commercial work. Keep the licence notice with any copy.

The bundled parts keep their own licences: the effects engine is MIT too ([`effects/LICENSE`](awa-video-reel/effects/LICENSE)), the music and sound effects are listed with their licences in their `CREDITS.md` files, and each font has its licence file next to it.

## Credits

Effects engine: MIT licence ([`effects/LICENSE`](awa-video-reel/effects/LICENSE)). Captions, cards and b-roll layout: HyperFrames by HeyGen. Cards: Remotion. Sound effects: Pixabay ([`sfx/CREDITS.md`](awa-video-reel/sfx/CREDITS.md)). Music: CC0 and one CC BY track ([`music/CREDITS.md`](awa-video-reel/music/CREDITS.md)). Fonts: each with its own licence file next to it.

Learn AI for free in my newsletter: [awa-newsletter.beehiiv.com/subscribe](https://awa-newsletter.beehiiv.com/subscribe)
