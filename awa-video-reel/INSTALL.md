# awa-video-reel: a Claude Code skill that edits your short videos

Made by Awa K. Penn. Version 1.2, updated for Claude Opus 5.6.

Drop a video (up to 1 minute) into Claude Code and type `/awa-video-reel`. Claude listens to what you say and edits the video to match:

- 48 face-tracked effects (stamps, toggles, phone fans, checklists, a black hole behind you and more)
- bold captions with highlighted keywords, plus title, stat, list and call-to-action cards
- camera punch-ins, and an optional cinematic look
- background music that dips under your voice, and a sound effect on every visual change
- when your video talks about a website, it asks if you want b-roll, then records the site being used (real clicks and scrolls with a visible cursor) as a split screen
- when you tell people to paste a prompt into Claude Code, it can show that too: the prompt pasted into a real Claude Code window with your details typed in, then the result
- an optional "Follow for more" end card with your handle

It shows you the plan first and only renders after you say yes. You get two MP4s in Downloads: one with music, and one without, so you can add a trending sound inside Instagram or TikTok.

Works on vertical, 4:5, square and horizontal videos, with or without a person on camera.

## Install (the easy way)

1. Open the Claude desktop app and click the **Code** tab. You need a paid Claude plan.
2. Paste this and press Enter:

   ```
   Install the awa-video-reel skill for me from github.com/Awa67572/awa-video-reel. Follow its INSTALL.md and install anything I don't have.
   ```

3. Say yes when Claude asks to download or install something. When it's done, close the app, open it again, drag in a video and type `/awa-video-reel`.

## Install by hand

1. **Unzip** `awa-video-reel.zip`. You get a folder called `awa-video-reel`.
2. **Copy that folder** into `~/.claude/skills/`, so you have `~/.claude/skills/awa-video-reel/SKILL.md`.
   `~` is your home folder: `C:\Users\<you>` on Windows, `/Users/<you>` on a Mac. The `.claude` folder may be hidden.
3. **Restart Claude Code.** Then drag in a video and type `/awa-video-reel`.

**Updating from an older version?** Delete the old `awa-video-reel` folder first, then copy in the new one. If you added your own songs to its `music` folder, save them first. Your finished videos and work files are somewhere else, so they stay.

## What it needs

| Tool | Windows | Mac |
|---|---|---|
| Git for Windows (it runs the skill's scripts) | `winget install Git.Git` | not needed |
| Node.js 20 or newer | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| Python 3.11 or 3.12 | `winget install Python.Python.3.12` | `brew install python@3.12` |
| ffmpeg | `winget install Gyan.FFmpeg` | `brew install ffmpeg` |
| Google Chrome or Microsoft Edge | `winget install Google.Chrome` | `brew install --cask google-chrome` |

All free. On a Mac, `brew` is Homebrew, from brew.sh. Version 1.2 was tested on Windows. If something goes wrong on a Mac, tell Claude what you see and it will fix the step.

## For Claude: how to install this for someone

They may never have used a terminal, so do every step yourself and say in plain words what each download is for.

1. Check what's already there: `git --version` (Windows only), `node --version` (20+), `python --version` or `python3 --version` (3.11 or 3.12), `ffmpeg -version`, and Chrome or Edge. On Windows, a `python3` that only opens the Microsoft Store isn't Python.
2. List what's missing in one short message, ask once, then install it with the commands above.
3. If `~/.claude/skills/awa-video-reel` already exists, that's an older version. Tell them you'll replace it. Keep any songs they added to `music/` and their `jobs-folder.txt` if there is one.
4. Download `https://github.com/Awa67572/awa-video-reel/releases/latest/download/awa-video-reel.zip`, unzip it, and put the `awa-video-reel` folder at `~/.claude/skills/awa-video-reel`, so `SKILL.md` sits directly inside it (not one folder deeper).
5. Run `bash ~/.claude/skills/awa-video-reel/scripts/setup.sh` (3 to 5 minutes the first time). `READY` means it's done. `NEED_...` names what's still missing: fix it and run it again. A tool you just installed may not be found until the app restarts. If so, ask them to restart it and say "finish the install".
6. Tell them to close and reopen the app, drag in a video of up to 1 minute, and type `/awa-video-reel`.

## Good to know

- The first run sets itself up (about 3 to 5 minutes: the Python packages, the speech-to-text model, Remotion and the recorder). After that, a 40-second video takes about 10 to 15 minutes to make on an ordinary laptop. Leave the app open and the computer awake while it works.
- Your work files go to `Videos/awa-video-reel` in your home folder. Finished videos go to Downloads, and a new edit never replaces an older one.
- Best with Claude Opus 5.6. Pick it in the model menu under the chat box, or type `/model`. Other Claude models work too.
- Not speaking English in your video? Say which language when you start.
- The music in `music/` is free to use. Most tracks are CC0 (no credit needed). One (Got Funk by Kevin MacLeod) is CC BY, and the skill gives you the credit line to paste in your caption when it uses it. Add your own tracks by dropping MP3s in that folder with the mood in the file name, e.g. `chill - my track.mp3`.
- Trending songs from Instagram or TikTok are copyrighted. Add those in the app, on the copy without music.
- Website b-roll shows what a first-time, logged-out visitor sees. It never signs in or buys anything. For pages behind a login, give Claude your own screen recording instead.
- The Claude Code b-roll uses the `claude` command. It only types and presses Enter: it never approves anything, so nothing runs.
- The effects are starter versions. Watch every video before you post it.

## Credits

- Effects engine: MIT licence, see `effects/LICENSE`.
- Captions, cards and b-roll layout: HyperFrames by HeyGen.
- Intro and end cards: Remotion.
- Sound effects: Pixabay (Pixabay licence).
- Music: see `music/CREDITS.md` and `music/library.json`.

Learn AI for free in my newsletter: awa-newsletter.beehiiv.com/subscribe
