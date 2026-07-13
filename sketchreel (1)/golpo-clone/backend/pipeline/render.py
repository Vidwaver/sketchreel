import os
import math
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont

from .icons import get_icon_strokes

W, H = 1280, 720
FPS = 20

INK = (31, 36, 33)
MARKER_BLUE = (29, 95, 214)
MARKER_RED = (214, 60, 60)
PAPER = (250, 250, 246)
GRID_DOT = (223, 221, 210)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/humor-sans/Humor-Sans.ttf",
    "/usr/share/fonts/opentype/comic-neue/ComicNeue-Bold.otf",
]

def _load_font(size: int):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()

FONT_TEXT = None
FONT_TITLE = None

def _fonts():
    global FONT_TEXT, FONT_TITLE
    if FONT_TEXT is None:
        FONT_TEXT = _load_font(40)
        FONT_TITLE = _load_font(64)
    return FONT_TEXT, FONT_TITLE


def _make_background():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    step = 34
    for x in range(step, W, step):
        for y in range(step, H, step):
            draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=GRID_DOT)
    return img

_BACKGROUND = None

def background():
    global _BACKGROUND
    if _BACKGROUND is None:
        _BACKGROUND = _make_background()
    return _BACKGROUND


def _wrap_words(words, font, max_width, draw):
    lines, current = [], []
    for w in words:
        trial = (" ".join(current + [w])).strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] > max_width and current:
            lines.append(current)
            current = [w]
        else:
            current.append(w)
    if current:
        lines.append(current)
    return lines


def _icon_segments(box):
    """Return list of ((x1,y1),(x2,y2)) segments in pixel space plus total length."""
    strokes = box["strokes"]
    bx, by, bw, bh = box["rect"]
    segs = []
    total = 0.0
    for stroke in strokes:
        pts = [(bx + p[0] * bw, by + p[1] * bh) for p in stroke]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            segs.append((a, b, length))
            total += length
    return segs, total


def _draw_icon_progress(draw, icon_name, rect, progress, color=MARKER_BLUE, width=6):
    strokes = get_icon_strokes(icon_name)
    segs, total = _icon_segments({"strokes": strokes, "rect": rect})
    if total <= 0:
        return None
    target = progress * total
    covered = 0.0
    cursor = None
    for a, b, length in segs:
        if covered + length <= target:
            draw.line([a, b], fill=color, width=width, joint="curve")
            cursor = b
        else:
            remain = target - covered
            if remain > 0 and length > 0:
                t = remain / length
                mid = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                draw.line([a, mid], fill=color, width=width, joint="curve")
                cursor = mid
            break
        covered += length
    return cursor


def _draw_text_progress(draw, text, top_y, progress, font, max_width, color=INK):
    words = text.split()
    lines = _wrap_words(words, font, max_width, draw)
    flat = [(li, w) for li, line in enumerate(lines) for w in line]
    n_show = max(0, round(progress * len(flat)))
    line_height = font.size + 14
    shown_per_line = {}
    for i in range(n_show):
        li, _ = flat[i]
        shown_per_line[li] = shown_per_line.get(li, 0) + 1

    cursor_pos = None
    for li, line_words in enumerate(lines):
        count = shown_per_line.get(li, 0)
        if count == 0:
            continue
        partial = " ".join(line_words[:count])
        bbox = draw.textbbox((0, 0), partial, font=font)
        text_w = bbox[2] - bbox[0]
        x = (W - max_width) // 2
        y = top_y + li * line_height
        draw.text((x, y), partial, font=font, fill=color)
        cursor_pos = (x + text_w + 4, y + font.size // 2)
    return cursor_pos, len(lines) * line_height


def render_scene(scene, audio_path, audio_duration, out_path, tmp_dir):
    os.makedirs(tmp_dir, exist_ok=True)
    font_text, font_title = _fonts()

    tail_hold = 0.45
    scene_duration = max(audio_duration + tail_hold, 2.2)

    is_title = scene.get("is_title", False)
    text = scene["text"]

    if is_title:
        icon_draw_time = 0.0
        text_start = 0.15
    else:
        icon_draw_time = min(1.1, scene_duration * 0.3)
        text_start = icon_draw_time

    text_end = max(text_start + 0.4, scene_duration - 0.35)

    frame_count = max(1, round(scene_duration * FPS))
    icon_rect = (W // 2 - 110, 70, 220, 220)
    max_text_width = int(W * 0.72)

    for i in range(frame_count):
        t = i / FPS
        img = background().copy()
        draw = ImageDraw.Draw(img)

        if is_title:
            font = font_title
            top_y = H // 2 - 60
            progress = min(1.0, max(0.0, (t - text_start) / max(0.1, text_end - text_start)))
            cursor, _ = _draw_text_progress(draw, text, top_y, progress, font, int(W * 0.82), color=MARKER_BLUE)
            if cursor and progress < 1.0:
                draw.ellipse([cursor[0] - 5, cursor[1] - 5, cursor[0] + 5, cursor[1] + 5], fill=MARKER_RED)
        else:
            icon_progress = min(1.0, t / icon_draw_time) if icon_draw_time > 0 else 1.0
            icon_cursor = _draw_icon_progress(draw, scene["icon"], icon_rect, icon_progress)
            if icon_cursor and icon_progress < 1.0:
                draw.ellipse(
                    [icon_cursor[0] - 6, icon_cursor[1] - 6, icon_cursor[0] + 6, icon_cursor[1] + 6],
                    fill=MARKER_RED,
                )

            text_progress = 0.0
            if t > text_start:
                text_progress = min(1.0, (t - text_start) / max(0.1, text_end - text_start))
            top_y = 330
            cursor, _ = _draw_text_progress(draw, text, top_y, text_progress, font_text, max_text_width)
            if cursor and text_progress < 1.0:
                draw.ellipse([cursor[0] - 5, cursor[1] - 5, cursor[0] + 5, cursor[1] + 5], fill=MARKER_RED)

        img.save(os.path.join(tmp_dir, f"f_{i:05d}.png"))

    frames_pattern = os.path.join(tmp_dir, "f_%05d.png")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(FPS), "-i", frames_pattern,
        "-i", audio_path,
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        out_path,
    ]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)


def concat_videos(video_paths, out_path, work_dir):
    list_file = os.path.join(work_dir, "concat.txt")
    with open(list_file, "w") as f:
        for p in video_paths:
            f.write(f"file '{os.path.abspath(p)}'\n")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", list_file,
        "-c", "copy", out_path,
    ]
    subprocess.run(cmd, check=True)
