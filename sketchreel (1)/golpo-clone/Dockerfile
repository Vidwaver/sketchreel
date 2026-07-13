FROM python:3.11-slim

# System dependencies: ffmpeg for video encoding, espeak-ng for offline TTS,
# and two fonts that give the whiteboard text a marker/handwritten look.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    espeak-ng \
    fonts-humor-sans \
    fonts-comic-neue \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

RUN mkdir -p jobs

ENV PORT=10000
EXPOSE 10000

# --timeout is generous because video rendering happens in a background
# thread started by a fast-returning request, but the worker process must
# stay alive while it finishes.
CMD gunicorn -w 2 --threads 4 --timeout 300 -b 0.0.0.0:$PORT app:app
