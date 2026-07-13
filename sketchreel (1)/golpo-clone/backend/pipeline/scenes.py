import re
from .icons import pick_icon

MAX_SCENES = 10
TARGET_WORDS_PER_SCENE = 22

def _sentences(text: str):
    text = re.sub(r"\s+", " ", text.strip())
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]

def split_into_scenes(script: str, title: str | None = None):
    """
    Turn raw text into a list of scene dicts: {text, icon}.
    Paragraphs (blank-line separated) are respected as natural scene
    boundaries; long paragraphs are further split by sentence count so
    no single scene runs too long.
    """
    script = script.strip()
    if not script:
        raise ValueError("Script is empty")

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", script) if p.strip()]
    if len(paragraphs) <= 1:
        paragraphs = _sentences(script)
        # regroup sentences into paragraph-ish chunks
        grouped, current, count = [], [], 0
        for s in paragraphs:
            current.append(s)
            count += len(s.split())
            if count >= TARGET_WORDS_PER_SCENE:
                grouped.append(" ".join(current))
                current, count = [], 0
        if current:
            grouped.append(" ".join(current))
        paragraphs = grouped or [script]

    scenes = []
    for para in paragraphs:
        sents = _sentences(para)
        chunk, words = [], 0
        for s in sents:
            chunk.append(s)
            words += len(s.split())
            if words >= TARGET_WORDS_PER_SCENE:
                scenes.append(" ".join(chunk))
                chunk, words = [], 0
        if chunk:
            scenes.append(" ".join(chunk))

    if not scenes:
        scenes = [script]

    # cap scene count by merging the smallest neighbors down to MAX_SCENES
    while len(scenes) > MAX_SCENES:
        lengths = [len(s) for s in scenes]
        i = lengths.index(min(lengths[:-1])) if len(lengths) > 1 else 0
        scenes[i] = scenes[i] + " " + scenes[i + 1]
        del scenes[i + 1]

    result = []
    if title:
        result.append({"text": title, "icon": pick_icon(title), "is_title": True})
    for s in scenes:
        result.append({"text": s, "icon": pick_icon(s), "is_title": False})
    return result
