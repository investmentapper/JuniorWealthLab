"""Building blocks for the Education lessons.

A lesson is a plain dict made with L(...). Lessons hold:
  - slides: Markdown text, optionally paired with a diagram  ->  "text"  or  ("text", diagram)
  - activity: one hands-on activity (calculator, sorting game, scenario, or put-in-order)
  - quiz: a bank of questions. Q(...) is a fixed question; G(fn) makes a fresh
    question with new numbers every time, so the bank never runs out.

Nothing here imports Streamlit, so the lesson files can be tested on their own.
"""

from __future__ import annotations

import random

# ---------- Lessons and questions ----------


def L(id, title, minutes, slides, quiz, activity=None, terms=None):
    return {
        "id": id,
        "title": title,
        "minutes": minutes,
        "slides": [_slide(s) for s in slides],
        "quiz": list(quiz),
        "activity": activity,
        "terms": list(terms or []),
    }


def _slide(s):
    if isinstance(s, str):
        return {"text": s, "diagram": None}
    text, diagram = s
    return {"text": text, "diagram": diagram}


def Q(prompt, options, correct, explain):
    """A multiple-choice question. `correct` is the index of the right option."""
    return {"kind": "fixed", "prompt": prompt, "options": list(options), "correct": correct, "explain": explain}


def G(fn):
    """A question generator: fn(rng) returns a Q(...) with fresh numbers each time."""
    return {"kind": "gen", "fn": fn}


def money(x, decimals=2):
    sign = "-" if x < 0 else ""
    x = abs(x)
    if decimals == 0:
        return f"{sign}${x:,.0f}"
    return f"{sign}${x:,.{decimals}f}"


def pct(x, decimals=0):
    return f"{x:.{decimals}f}%"


def num_q(prompt, answer, wrongs, explain, fmt=str):
    """A numeric question: the right answer plus distinct wrong answers (formatted)."""
    shown = [fmt(answer)]
    for w in wrongs:
        text = fmt(w)
        if text not in shown:
            shown.append(text)
        if len(shown) == 4:
            break
    return Q(prompt, shown, 0, explain)


def make_question(item, rng: random.Random):
    """Turn a bank item (fixed or generator) into a concrete question dict."""
    if item["kind"] == "gen":
        return item["fn"](rng)
    return item


# ---------- Diagrams (drawn by education.py) ----------


def bars(title, labels, values, unit="", colors=None, note=None):
    return {"kind": "bars", "title": title, "labels": list(labels), "values": list(values),
            "unit": unit, "colors": colors, "note": note}


def line(title, x, series, unit="", note=None):
    """series: {"name": [values...]}"""
    return {"kind": "line", "title": title, "x": list(x), "series": dict(series), "unit": unit, "note": note}


def pie(title, labels, values, note=None):
    return {"kind": "pie", "title": title, "labels": list(labels), "values": list(values), "note": note}


def flow(steps, title=None):
    """Boxes joined by arrows: [(emoji, label, small text), ...]"""
    return {"kind": "flow", "title": title, "steps": [tuple(s) for s in steps]}


def compare(left_title, left_items, right_title, right_items, title=None):
    return {"kind": "compare", "title": title, "left": (left_title, list(left_items)),
            "right": (right_title, list(right_items))}


def waterfall(title, labels, values, note=None):
    """First value is a starting total; the rest are + or - steps; the last bar is the result."""
    return {"kind": "waterfall", "title": title, "labels": list(labels), "values": list(values), "note": note}


def scale(title, left_label, right_label, points):
    """A line from left to right with labeled dots: points = [(label, 0..100), ...]"""
    return {"kind": "scale", "title": title, "left": left_label, "right": right_label, "points": list(points)}


def icons(rows, title=None):
    """Picture rows: [(label, emoji string), ...]"""
    return {"kind": "icons", "title": title, "rows": list(rows)}


def table(title, header, rows):
    return {"kind": "table", "title": title, "header": list(header), "rows": [list(r) for r in rows]}


# ---------- Activities (drawn by education.py) ----------


def calc(title, intro, inputs, fn):
    """A mini calculator. inputs: [(key, label, default, min, max, step), ...]
    fn(values) returns Markdown, or (Markdown, diagram)."""
    return {"kind": "calc", "title": title, "intro": intro, "inputs": [tuple(i) for i in inputs], "fn": fn}


def sort(title, intro, buckets, items):
    """Sort each item into the right bucket. items: [(text, bucket), ...]"""
    return {"kind": "sort", "title": title, "intro": intro, "buckets": list(buckets), "items": [tuple(i) for i in items]}


def scenario(title, intro, question, choices):
    """A situation to think through. choices: [(choice, feedback, is_best), ...]"""
    return {"kind": "scenario", "title": title, "intro": intro, "question": question,
            "choices": [tuple(c) for c in choices]}


def order(title, intro, steps):
    """Put the steps in the right order. `steps` is given in the correct order."""
    return {"kind": "order", "title": title, "intro": intro, "steps": list(steps)}
