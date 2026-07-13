"""
Hand-drawn-style icon library.

Each icon is a list of "strokes". Each stroke is a list of (x, y) points
normalized to a 0..1 box. Rendering walks along the concatenated stroke
length so icons can be revealed progressively, like a marker drawing them.
"""
import math

def _circle(cx, cy, r, steps=28, start=0.0, end=2 * math.pi):
    pts = []
    for i in range(steps + 1):
        t = start + (end - start) * (i / steps)
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts

def _arc(cx, cy, r, a0, a1, steps=16):
    return _circle(cx, cy, r, steps=steps, start=a0, end=a1)

ICONS = {
    "lightbulb": [
        _circle(0.5, 0.4, 0.22, start=math.radians(200), end=math.radians(-20)),
        [(0.32, 0.42), (0.68, 0.42)],
        [(0.42, 0.62), (0.42, 0.7), (0.58, 0.7), (0.58, 0.62)],
        [(0.44, 0.74), (0.56, 0.74)],
        [(0.46, 0.8), (0.54, 0.8)],
        [(0.5, 0.08), (0.5, 0.16)],
        [(0.18, 0.28), (0.24, 0.33)],
        [(0.82, 0.28), (0.76, 0.33)],
    ],
    "chart_up": [
        [(0.1, 0.85), (0.1, 0.15)],
        [(0.1, 0.85), (0.9, 0.85)],
        [(0.18, 0.68), (0.36, 0.5), (0.5, 0.6), (0.7, 0.3), (0.9, 0.15)],
        [(0.9, 0.15), (0.74, 0.15)],
        [(0.9, 0.15), (0.9, 0.31)],
    ],
    "people": [
        _circle(0.32, 0.28, 0.12),
        [(0.14, 0.78), (0.16, 0.5), (0.32, 0.42), (0.48, 0.5), (0.5, 0.78)],
        _circle(0.68, 0.32, 0.1),
        [(0.54, 0.8), (0.56, 0.56), (0.68, 0.5), (0.8, 0.56), (0.82, 0.8)],
    ],
    "target": [
        _circle(0.5, 0.5, 0.4),
        _circle(0.5, 0.5, 0.24),
        _circle(0.5, 0.5, 0.08),
    ],
    "question": [
        _arc(0.5, 0.35, 0.24, math.radians(-160), math.radians(70)),
        [(0.68, 0.5), (0.5, 0.58), (0.5, 0.7)],
        _circle(0.5, 0.85, 0.035),
    ],
    "money": [
        [(0.5, 0.1), (0.5, 0.9)],
        [(0.68, 0.26), (0.4, 0.26), (0.34, 0.34), (0.4, 0.42), (0.6, 0.42),
         (0.66, 0.5), (0.6, 0.58), (0.32, 0.58)],
        [(0.5, 0.6), (0.5, 0.74)],
    ],
    "clock": [
        _circle(0.5, 0.5, 0.38),
        [(0.5, 0.5), (0.5, 0.26)],
        [(0.5, 0.5), (0.68, 0.58)],
    ],
    "rocket": [
        [(0.5, 0.1), (0.66, 0.4), (0.66, 0.66), (0.5, 0.82), (0.34, 0.66), (0.34, 0.4), (0.5, 0.1)],
        _circle(0.5, 0.42, 0.08),
        [(0.34, 0.6), (0.18, 0.78)],
        [(0.66, 0.6), (0.82, 0.78)],
        [(0.44, 0.82), (0.4, 0.94)],
        [(0.56, 0.82), (0.6, 0.94)],
    ],
    "handshake": [
        [(0.06, 0.42), (0.24, 0.42), (0.4, 0.54)],
        [(0.94, 0.42), (0.76, 0.42), (0.6, 0.54)],
        [(0.4, 0.54), (0.46, 0.6), (0.5, 0.56), (0.56, 0.6), (0.6, 0.54)],
        [(0.06, 0.34), (0.06, 0.5), (0.24, 0.5), (0.24, 0.34)],
        [(0.94, 0.34), (0.94, 0.5), (0.76, 0.5), (0.76, 0.34)],
    ],
    "book": [
        [(0.14, 0.2), (0.5, 0.28), (0.86, 0.2)],
        [(0.14, 0.2), (0.14, 0.76), (0.5, 0.84), (0.86, 0.76), (0.86, 0.2)],
        [(0.5, 0.28), (0.5, 0.84)],
        [(0.22, 0.36), (0.42, 0.4)],
        [(0.22, 0.5), (0.42, 0.54)],
    ],
    "phone": [
        [(0.36, 0.1), (0.64, 0.1), (0.68, 0.14), (0.68, 0.86), (0.64, 0.9), (0.36, 0.9), (0.32, 0.86), (0.32, 0.14), (0.36, 0.1)],
        [(0.46, 0.8), (0.54, 0.8)],
    ],
    "laptop": [
        [(0.2, 0.24), (0.8, 0.24), (0.8, 0.64), (0.2, 0.64), (0.2, 0.24)],
        [(0.08, 0.8), (0.92, 0.8), (0.84, 0.64), (0.16, 0.64), (0.08, 0.8)],
        [(0.34, 0.34), (0.66, 0.34), (0.66, 0.54), (0.34, 0.54), (0.34, 0.34)],
    ],
    "exclamation": [
        [(0.5, 0.12), (0.5, 0.6)],
        _circle(0.5, 0.78, 0.04),
    ],
    "checkmark": [
        [(0.18, 0.52), (0.42, 0.76), (0.84, 0.24)],
    ],
    "heart": [
        [(0.5, 0.86), (0.14, 0.5), (0.14, 0.28), (0.3, 0.14), (0.5, 0.3),
         (0.7, 0.14), (0.86, 0.28), (0.86, 0.5), (0.5, 0.86)],
    ],
    "star": [
        [(0.5, 0.06), (0.62, 0.38), (0.96, 0.4), (0.68, 0.6), (0.78, 0.94),
         (0.5, 0.74), (0.22, 0.94), (0.32, 0.6), (0.04, 0.4), (0.38, 0.38), (0.5, 0.06)],
    ],
    "cloud": [
        [(0.24, 0.66), (0.14, 0.66), (0.08, 0.56), (0.14, 0.44), (0.24, 0.42),
         (0.28, 0.3), (0.42, 0.24), (0.56, 0.3), (0.6, 0.42), (0.74, 0.42),
         (0.86, 0.52), (0.8, 0.66), (0.24, 0.66)],
    ],
    "gear": [
        _circle(0.5, 0.5, 0.16),
        _circle(0.5, 0.5, 0.34, steps=40),
        [(0.5, 0.16), (0.5, 0.06)], [(0.5, 0.84), (0.5, 0.94)],
        [(0.16, 0.5), (0.06, 0.5)], [(0.84, 0.5), (0.94, 0.5)],
        [(0.24, 0.24), (0.17, 0.17)], [(0.76, 0.76), (0.83, 0.83)],
        [(0.76, 0.24), (0.83, 0.17)], [(0.24, 0.76), (0.17, 0.83)],
    ],
    "puzzle": [
        [(0.15, 0.15), (0.45, 0.15), (0.45, 0.25), (0.5, 0.2), (0.55, 0.25), (0.55, 0.15), (0.85, 0.15),
         (0.85, 0.45), (0.75, 0.45), (0.8, 0.5), (0.75, 0.55), (0.85, 0.55), (0.85, 0.85),
         (0.55, 0.85), (0.55, 0.75), (0.5, 0.8), (0.45, 0.75), (0.45, 0.85), (0.15, 0.85),
         (0.15, 0.55), (0.25, 0.55), (0.2, 0.5), (0.25, 0.45), (0.15, 0.45), (0.15, 0.15)],
    ],
    "arrow_right": [
        [(0.1, 0.5), (0.82, 0.5)],
        [(0.6, 0.28), (0.9, 0.5), (0.6, 0.72)],
    ],
}

KEYWORD_MAP = [
    (("idea", "innovat", "insight", "creativ"), "lightbulb"),
    (("grow", "increas", "sales", "revenue", "profit", "trend"), "chart_up"),
    (("team", "people", "customer", "user", "audience", "staff", "employee"), "people"),
    (("goal", "target", "objective", "focus", "aim"), "target"),
    (("why", "how", "what", "question", "wonder", "curious"), "question"),
    (("money", "cost", "price", "budget", "pay", "fund", "invest"), "money"),
    (("time", "schedule", "deadline", "quick", "fast", "minute", "hour"), "clock"),
    (("launch", "start", "begin", "kickoff", "new"), "rocket"),
    (("agree", "partner", "deal", "collab", "together", "trust"), "handshake"),
    (("learn", "study", "guide", "book", "read", "knowledge", "course"), "book"),
    (("call", "contact", "phone", "reach"), "phone"),
    (("software", "app", "tech", "computer", "digital", "code", "platform"), "laptop"),
    (("warning", "important", "note", "caution", "risk"), "exclamation"),
    (("done", "complete", "success", "finish", "achieve", "ready"), "checkmark"),
    (("love", "care", "passion", "health", "wellbeing"), "heart"),
    (("best", "top", "quality", "great", "excellen", "premium"), "star"),
    (("cloud", "data", "storage", "online", "internet", "server"), "cloud"),
    (("process", "system", "work", "operat", "mechanism", "automat"), "gear"),
    (("solve", "solution", "problem", "challenge", "fix", "puzzle"), "puzzle"),
    (("next", "then", "step", "move", "forward", "continue"), "arrow_right"),
]

def pick_icon(text: str) -> str:
    t = text.lower()
    for keywords, icon in KEYWORD_MAP:
        if any(k in t for k in keywords):
            return icon
    return "lightbulb"

def get_icon_strokes(name: str):
    return ICONS.get(name, ICONS["lightbulb"])
