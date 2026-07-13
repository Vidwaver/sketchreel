import subprocess
import json

def synthesize(text: str, out_wav: str, voice: str = "en", speed_wpm: int = 165):
    """Generate speech audio for `text` into `out_wav` using espeak-ng (offline)."""
    subprocess.run(
        [
            "espeak-ng",
            "-v", voice,
            "-s", str(speed_wpm),
            "-p", "45",
            "-a", "180",
            "-w", out_wav,
            text,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

def get_duration(path: str) -> float:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "json", path,
        ],
        check=True, capture_output=True, text=True,
    )
    data = json.loads(out.stdout)
    return float(data["format"]["duration"])
