# Sketchreel

A self-hosted web app that turns a plain-text script into a whiteboard-style
explainer video: it splits your text into scenes, picks a hand-drawn icon for
each one, narrates it with a synced voiceover, and renders it all into an
MP4 you can download — the same basic idea as tools like Golpo AI's
video maker, built from scratch as its own independent implementation.

Everything runs **locally and offline** — no API keys, no cloud calls:

- **Scene splitting** — simple rule-based text segmentation (Python)
- **Icons** — a small hand-drawn-style line-icon library, matched to each
  scene by keyword, drawn stroke-by-stroke like a marker (Pillow)
- **Voiceover** — [espeak-ng](https://github.com/espeak-ng/espeak-ng),
  an offline speech synthesizer
- **Video rendering** — frame-by-frame PNGs assembled with `ffmpeg`
- **Backend** — Flask, with background threads for rendering jobs
- **Frontend** — a single static HTML/CSS/JS page (no build step)

## What it does well vs. its limits

This is a real, working pipeline end to end, not a mockup — but it's a
from-scratch clone built for demonstration, so a few things are intentionally
simple:
- The voice is robotic (espeak-ng), not a natural neural voice. Swapping in
  a cloud TTS API (ElevenLabs, OpenAI, Google) is the natural next step —
  see `pipeline/tts.py`, which has one function to replace.
- Icons are a fixed, hand-built library matched by keyword rather than
  AI-generated illustrations per scene.
- No accounts, billing, or gallery — it's a single tool, not a SaaS.

## Put it online for free (Render.com)

This repo includes a `Dockerfile` and `render.yaml`, so you can deploy a real,
public URL for free on [Render](https://render.com) — no card required for
their free web service tier.

1. **Push this folder to a GitHub repo** (make it public or private, either
   works).
2. On Render: **New +** → **Blueprint** → connect that repo. Render will
   read `render.yaml` and configure everything automatically (it builds the
   `Dockerfile`, which installs ffmpeg/espeak-ng and starts the app).
3. Click **Apply** / **Deploy**. First build takes a few minutes (installing
   system packages). After that you'll have a live URL like
   `https://sketchreel.onrender.com`.

**Free-tier things to know:**
- The service spins down after ~15 minutes of no traffic, and the next visit
  takes ~30–60s to wake back up (cold start) — normal for free hosting, not
  a bug.
- Free-tier CPU is shared and slower than a local machine, so a video that
  renders in ~30s locally may take 1–2 minutes online.
- Render's free plan gives 750 instance-hours/month, which is enough for a
  personal or demo tool running continuously.
- If you outgrow the free tier, the same Dockerfile works unmodified on
  Render's paid plans, Railway, Fly.io, or any Docker host.

## Run it locally instead

### Requirements

- Python 3.10+
- `ffmpeg` and `espeak-ng` installed on your system

macOS:
```
brew install ffmpeg espeak-ng
```

Ubuntu/Debian:
```
sudo apt-get install ffmpeg espeak-ng fonts-humor-sans fonts-comic-neue
```
(The font packages give the whiteboard text a marker/handwritten look —
the app falls back to a default font if they're missing.)

### Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

Then open **http://localhost:5000** in your browser.

## Project layout

```
backend/
  app.py                  # Flask server + job API
  pipeline/
    scenes.py              # splits script text into scenes
    icons.py                # hand-drawn icon library + keyword matching
    tts.py                   # espeak-ng voiceover generation
    render.py                 # frame rendering + ffmpeg video assembly
    generate.py                # orchestrates the full pipeline
  static/
    index.html               # the entire frontend (tool + landing page)
  jobs/                       # per-request working directories (gitignored)
requirements.txt
```

## API

- `POST /api/generate` — `{ "script": "...", "title": "..." }` → `{ "job_id": "..." }`
- `GET /api/status/<job_id>` — polling endpoint, returns progress/status
- `GET /api/video/<job_id>` — streams the finished MP4
- `DELETE /api/jobs/<job_id>` — deletes a job's files

## Ideas for extending it

- Swap `pipeline/tts.py` for a neural TTS API for a more natural voice
- Replace the fixed icon set with AI-generated per-scene illustrations
- Add a scene editor so people can tweak text/icon/timing before rendering
- Add background music and simple scene transitions
- Persist jobs to disk/DB instead of an in-memory dict, for multi-worker deployment
