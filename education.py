"""The Education page: lessons you flip through, a hands-on activity, then a quiz.

Lessons live in lessons_basics.py, lessons_markets.py and lessons_more.py.
Quiz results are saved to the visitor's account (lesson history) when logged in,
and kept for the current visit otherwise.
"""

from __future__ import annotations

import datetime as dt
import html
import random

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import importlib

from db import AccountError
from edu_exam import EXAM_QUESTIONS
from lesson_types import make_question

TEAL, CORAL, MINT, GREY = "#316879", "#F47A60", "#7FE7DC", "#CED7D8"
PALETTE = [TEAL, CORAL, "#4FB3A9", "#F2B880", "#7A8B99", "#9C6ADE"]
QUIZ_SIZE = 6          # questions per quiz
GENERATED_PER_QUIZ = 2  # how many "fresh numbers" questions to mix in, when a lesson has them
MASTERY = 0.8           # 80%+ earns a star
EXAM_ID = "final-exam"
EXAM_HARD = 10          # questions from the exam's own hard pool
EXAM_PER_UNIT = 3       # plus this many from each unit  ->  40 questions
EXAM_PASS = 0.85        # 85%+ passes and earns the certificate

UNIT_MODULES = [f"edu_unit{n:02d}" for n in range(1, 11)]
UNITS = [importlib.import_module(_name).UNIT for _name in UNIT_MODULES]
LESSONS: list[dict] = []
UNIT_OF: dict[str, int] = {}
for _u, (_title, _desc, _lessons) in enumerate(UNITS):
    for _lesson in _lessons:
        UNIT_OF[_lesson["id"]] = _u
        LESSONS.append(_lesson)
LESSON_BY_ID = {lesson["id"]: lesson for lesson in LESSONS}
POSITION = {lesson["id"]: i for i, lesson in enumerate(LESSONS)}

EDU_CSS = f"""
<style>
.edu-flow {{display:flex; flex-wrap:wrap; align-items:stretch; gap:6px; margin:8px 0 14px;}}
.edu-step {{flex:1 1 120px; background:#fff; border:2px solid {MINT}; border-radius:12px; padding:10px; text-align:center;}}
.edu-step .emo {{font-size:1.8rem; line-height:1.2;}}
.edu-step .lab {{font-weight:700; color:{TEAL};}}
.edu-step .sub {{font-size:.82rem; color:#4a5a5e;}}
.edu-arrow {{align-self:center; font-size:1.4rem; color:{CORAL}; font-weight:700;}}
.edu-icons {{background:#fff; border:2px solid {MINT}; border-radius:12px; padding:10px 14px; margin:8px 0 14px;}}
.edu-icons .row {{display:flex; gap:12px; align-items:center; padding:4px 0;}}
.edu-icons .lab {{min-width:130px; font-weight:600; color:{TEAL};}}
.edu-icons .emo {{font-size:1.5rem; letter-spacing:2px;}}
.edu-diagram-title {{font-weight:700; color:{TEAL}; margin:6px 0 2px;}}
.edu-compare {{background:#fff; border:2px solid {MINT}; border-radius:12px; padding:10px 14px; height:100%;}}
.edu-compare h4 {{margin:0 0 6px; color:{TEAL};}}
.edu-compare.right {{border-color:{CORAL};}}
.edu-compare.right h4 {{color:{CORAL};}}
.edu-badge {{display:inline-block; background:#E3F6F3; color:{TEAL}; border-radius:999px; padding:2px 10px;
  font-size:.8rem; font-weight:600; margin-right:6px;}}
</style>
"""


def esc(text: str) -> str:
    """Stop dollar signs from being read as math formulas in Markdown."""
    return str(text).replace("$", "\\$")


def h(text) -> str:
    return html.escape(str(text))


# ---------- State ----------

def _state():
    ss = st.session_state
    ss.setdefault("edu_lesson", None)
    ss.setdefault("edu_step", 0)
    ss.setdefault("edu_stage", "learn")
    ss.setdefault("edu_attempt", 0)
    ss.setdefault("edu_seen", {})
    ss.setdefault("edu_progress", {})
    ss.setdefault("edu_history", [])
    return ss


def open_lesson(lesson_id: str) -> None:
    ss = _state()
    ss["edu_lesson"] = lesson_id
    ss["edu_step"] = 0
    ss["edu_stage"] = "learn"
    ss.pop("edu_quiz", None)
    ss.pop("edu_answers", None)


def close_lesson() -> None:
    ss = _state()
    ss["edu_lesson"] = None
    ss["edu_stage"] = "learn"


def current_lesson_path() -> str:
    lesson_id = st.session_state.get("edu_lesson")
    if lesson_id in LESSON_BY_ID or lesson_id == EXAM_ID:
        return f"/education/{lesson_id}"
    return "/education"


# ---------- History and progress ----------

def _store(profile):
    if not profile:
        return None
    try:
        from auth import accounts_enabled, get_store
        return get_store() if accounts_enabled() else None
    except Exception:
        return None


def load_history(profile) -> list[dict]:
    """All quiz attempts, newest first. From the account if logged in, else this visit."""
    ss = _state()
    store = _store(profile)
    if store is None:
        return list(reversed(ss["edu_history"]))
    cache_key = f"edu_history_db_{profile['id']}"
    if cache_key not in ss:
        try:
            ss[cache_key] = store.lesson_history(profile["id"])
            ss.pop("edu_history_error", None)
        except Exception:
            ss["edu_history_error"] = True
            return list(reversed(ss["edu_history"]))
    return ss[cache_key]


def progress_from(history: list[dict]) -> dict:
    best: dict[str, dict] = {}
    for row in history:
        lid = row.get("lesson_id")
        if lid not in LESSON_BY_ID:
            continue
        total = max(int(row.get("total") or 1), 1)
        ratio = int(row.get("score") or 0) / total
        if lid not in best or ratio > best[lid]["ratio"]:
            best[lid] = {"ratio": ratio, "score": int(row.get("score") or 0), "total": total}
    return best


def save_attempt(profile, lesson_id: str, score: int, total: int) -> bool:
    """Record a finished quiz. Returns False if it couldn't be saved to the account."""
    ss = _state()
    ss["edu_history"].append({
        "lesson_id": lesson_id, "score": score, "total": total,
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
    })
    store = _store(profile)
    if store is None:
        return True
    try:
        store.record_lesson_attempt(profile["id"], lesson_id, score, total)
        ss.pop(f"edu_history_db_{profile['id']}", None)
        return True
    except Exception:
        return False


# ---------- Diagrams ----------

def _fig_layout(fig, title, height=300):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEAL)) if title else None,
        height=height, margin=dict(l=10, r=10, t=45 if title else 10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#1F2F33"), showlegend=False,
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E3EEEE")
    return fig


def _show_fig(fig, key):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False, "staticPlot": True}, key=key)


def _fmt_value(v, unit):
    if unit == "$":
        return f"${v:,.0f}" if abs(v) >= 100 else f"${v:,.2f}"
    if unit == "%":
        return f"{v:g}%"
    return f"{v:,g}{unit}"


def render_diagram(d: dict, key: str) -> None:
    if not d:
        return
    kind = d["kind"]
    if kind == "bars":
        colors = d.get("colors") or [TEAL if v >= 0 else CORAL for v in d["values"]]
        fig = go.Figure(go.Bar(
            x=d["labels"], y=d["values"], marker_color=colors,
            text=[_fmt_value(v, d["unit"]) for v in d["values"]], textposition="outside", cliponaxis=False,
        ))
        _show_fig(_fig_layout(fig, d["title"]), key)
    elif kind == "line":
        fig = go.Figure()
        for i, (name, values) in enumerate(d["series"].items()):
            fig.add_trace(go.Scatter(x=d["x"], y=values, mode="lines+markers", name=name,
                                     line=dict(color=PALETTE[i % len(PALETTE)], width=3)))
        fig = _fig_layout(fig, d["title"])
        if len(d["series"]) > 1:
            fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.15))
        if d["unit"] == "$":
            fig.update_yaxes(tickprefix="$")
        elif d["unit"] == "%":
            fig.update_yaxes(ticksuffix="%")
        _show_fig(fig, key)
    elif kind == "pie":
        fig = go.Figure(go.Pie(labels=d["labels"], values=d["values"], hole=0.45,
                               marker=dict(colors=PALETTE), textinfo="label+percent", sort=False))
        _show_fig(_fig_layout(fig, d["title"]), key)
    elif kind == "waterfall":
        n = len(d["values"])
        measures = ["absolute"] + ["relative"] * (n - 2) + ["total"]
        fig = go.Figure(go.Waterfall(
            x=d["labels"], y=d["values"], measure=measures,
            increasing=dict(marker=dict(color=TEAL)), decreasing=dict(marker=dict(color=CORAL)),
            totals=dict(marker=dict(color="#4FB3A9")), connector=dict(line=dict(color=GREY)),
            text=[f"${abs(v):,.0f}" if m != "total" else "" for v, m in zip(d["values"], measures)],
            textposition="outside",
        ))
        _show_fig(_fig_layout(fig, d["title"]), key)
    elif kind == "scale":
        pts = d["points"]
        fig = go.Figure()
        fig.add_shape(type="line", x0=0, x1=100, y0=0, y1=0, line=dict(color=GREY, width=6))
        fig.add_trace(go.Scatter(
            x=[p[1] for p in pts], y=[0] * len(pts), mode="markers",
            marker=dict(size=18, color=[PALETTE[i % len(PALETTE)] for i in range(len(pts))],
                        line=dict(color="white", width=2)),
        ))
        for i, (label, x) in enumerate(pts):
            fig.add_annotation(x=x, y=0, text=h(label), showarrow=True, arrowhead=0, ax=0,
                               ay=-38 if i % 2 == 0 else 38, font=dict(size=12, color="#1F2F33"))
        fig.add_annotation(x=0, y=-0.9, text=f"<b>{h(d['left'])}</b>", showarrow=False, xanchor="left",
                           font=dict(color=TEAL))
        fig.add_annotation(x=100, y=-0.9, text=f"<b>{h(d['right'])}</b>", showarrow=False, xanchor="right",
                           font=dict(color=CORAL))
        fig = _fig_layout(fig, d["title"], height=230)
        fig.update_xaxes(visible=False, range=[-5, 105])
        fig.update_yaxes(visible=False, range=[-1.2, 1.2])
        _show_fig(fig, key)
    elif kind == "flow":
        parts = []
        for i, step in enumerate(d["steps"]):
            emoji, label = step[0], step[1]
            sub = step[2] if len(step) > 2 else ""
            if i:
                parts.append('<div class="edu-arrow">→</div>')
            parts.append(f'<div class="edu-step"><div class="emo">{h(emoji)}</div>'
                         f'<div class="lab">{h(label)}</div><div class="sub">{h(sub)}</div></div>')
        title = f'<div class="edu-diagram-title">{h(d["title"])}</div>' if d.get("title") else ""
        st.markdown(title + '<div class="edu-flow">' + "".join(parts) + "</div>", unsafe_allow_html=True)
    elif kind == "icons":
        rows = "".join(f'<div class="row"><div class="lab">{h(label)}</div><div class="emo">{h(emo)}</div></div>'
                       for label, emo in d["rows"])
        title = f'<div class="edu-diagram-title">{h(d["title"])}</div>' if d.get("title") else ""
        st.markdown(title + f'<div class="edu-icons">{rows}</div>', unsafe_allow_html=True)
    elif kind == "compare":
        if d.get("title"):
            st.markdown(f'<div class="edu-diagram-title">{h(d["title"])}</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for col, side, cls in ((cols[0], d["left"], "left"), (cols[1], d["right"], "right")):
            items = "".join(f"<li>{h(x)}</li>" for x in side[1])
            col.markdown(f'<div class="edu-compare {cls}"><h4>{h(side[0])}</h4><ul>{items}</ul></div>',
                         unsafe_allow_html=True)
        st.write("")
    elif kind == "table":
        if d.get("title"):
            st.markdown(f'<div class="edu-diagram-title">{h(d["title"])}</div>', unsafe_allow_html=True)
        header, seen = [], set()
        for col in d["header"]:
            while col in seen:          # column names must be unique
                col += " "
            seen.add(col)
            header.append(col)
        st.dataframe(pd.DataFrame(d["rows"], columns=header), hide_index=True, width="stretch")
    if d.get("note"):
        st.caption(esc(d["note"]))


# ---------- Activities ----------

def render_activity(a: dict, lesson_id: str) -> None:
    key = f"act_{lesson_id}"
    st.markdown(f"### 🧩 Try it: {esc(a['title'])}")
    st.markdown(esc(a["intro"]))
    kind = a["kind"]
    if kind == "calc":
        values = {}
        cols = st.columns(min(len(a["inputs"]), 3))
        for i, (name, label, default, lo, hi, step) in enumerate(a["inputs"]):
            with cols[i % len(cols)]:
                is_int = all(isinstance(x, int) for x in (default, lo, hi, step))
                values[name] = st.number_input(label, min_value=lo, max_value=hi, value=default, step=step,
                                               key=f"{key}_{name}", format=None if is_int else "%.2f")
        try:
            result = a["fn"](values)
        except ZeroDivisionError:
            result = "Pick numbers above zero to see the answer."
        diagram = None
        if isinstance(result, tuple):
            result, diagram = result
        st.info(esc(result))
        if diagram:
            render_diagram(diagram, key=f"{key}_chart")
    elif kind == "sort":
        choices = {}
        rng = random.Random(lesson_id)
        items = list(a["items"])
        rng.shuffle(items)
        for i, (text, _bucket) in enumerate(items):
            choices[text] = st.selectbox(esc(text), ["Choose…"] + a["buckets"], key=f"{key}_s{i}")
        if st.button("Check my answers", key=f"{key}_check"):
            right = 0
            for text, bucket in items:
                if choices[text] == bucket:
                    right += 1
                    st.markdown(f"✅ **{esc(text)}** → {esc(bucket)}")
                else:
                    st.markdown(f"❌ **{esc(text)}** → it's **{esc(bucket)}**")
            (st.success if right == len(items) else st.info)(f"You got {right} of {len(items)} right.")
    elif kind == "scenario":
        labels = [c[0] for c in a["choices"]]
        pick = st.radio(esc(a["question"]), labels, index=None, key=f"{key}_pick",
                        format_func=esc)
        if pick is not None:
            _, feedback, best = a["choices"][labels.index(pick)]
            (st.success if best else st.info)(esc(feedback))
    elif kind == "order":
        steps = a["steps"]
        shuffled = list(steps)
        random.Random(lesson_id).shuffle(shuffled)
        picks = []
        for i in range(len(steps)):
            picks.append(st.selectbox(f"Step {i + 1}", ["Choose…"] + shuffled, key=f"{key}_o{i}",
                                      format_func=esc))
        if st.button("Check my order", key=f"{key}_check"):
            if picks == steps:
                st.success("Perfect order! 🎉")
            else:
                right = sum(p == s for p, s in zip(picks, steps))
                st.info(f"{right} of {len(steps)} are in the right spot. The correct order is:\n\n"
                        + "\n".join(f"{i + 1}. {esc(s)}" for i, s in enumerate(steps)))


# ---------- Quiz ----------

def build_quiz(lesson: dict, rng: random.Random | None = None) -> list[dict]:
    """Pick questions, preferring ones this visitor hasn't seen yet, and shuffle the answers."""
    ss = _state()
    rng = rng or random.Random()
    bank = lesson["quiz"]
    fixed = [i for i, q in enumerate(bank) if q["kind"] == "fixed"]
    gens = [i for i, q in enumerate(bank) if q["kind"] == "gen"]
    n_gen = min(GENERATED_PER_QUIZ, len(gens)) if gens else 0
    n_fixed = min(QUIZ_SIZE - n_gen, len(fixed))
    seen = set(ss["edu_seen"].get(lesson["id"], []))
    unseen = [i for i in fixed if i not in seen]
    rng.shuffle(unseen)
    if len(unseen) < n_fixed:          # used them all up: start a fresh cycle
        last = set(ss.setdefault("edu_last", {}).get(lesson["id"], []))
        rest = [i for i in fixed if i not in unseen]
        rng.shuffle(rest)
        rest.sort(key=lambda i: i in last)   # avoid the questions from the quiz just taken
        chosen = unseen + rest[: n_fixed - len(unseen)]
        seen = set(chosen)
    else:
        chosen = unseen[:n_fixed]
        seen |= set(chosen)
    ss["edu_seen"][lesson["id"]] = sorted(seen)
    ss.setdefault("edu_last", {})[lesson["id"]] = list(chosen)
    picks = [bank[i] for i in chosen] + [bank[i] for i in rng.sample(gens, n_gen)]
    rng.shuffle(picks)
    return [_shuffled(item, rng) for item in picks]


def _shuffled(item, rng: random.Random) -> dict:
    """Make a concrete question and shuffle its answer order."""
    q = make_question(item, rng)
    order_ = list(range(len(q["options"])))
    rng.shuffle(order_)
    return {
        "prompt": q["prompt"],
        "options": [q["options"][i] for i in order_],
        "correct": order_.index(q["correct"]),
        "explain": q["explain"],
    }


# ---------- Final exam ----------

def build_exam(rng: random.Random | None = None) -> list[dict]:
    """40 questions: hard mixed-topic questions plus some from every unit."""
    rng = rng or random.Random()
    picks = rng.sample(EXAM_QUESTIONS, min(EXAM_HARD, len(EXAM_QUESTIONS)))
    for _title, _desc, lessons in UNITS:
        pool = [item for lesson in lessons for item in lesson["quiz"]]
        picks += rng.sample(pool, min(EXAM_PER_UNIT, len(pool)))
    rng.shuffle(picks)
    return [_shuffled(item, rng) for item in picks]


def exam_status(history: list[dict]) -> dict:
    attempts = [r for r in history if r.get("lesson_id") == EXAM_ID]
    passed = [r for r in attempts if int(r.get("score") or 0) / max(int(r.get("total") or 1), 1) >= EXAM_PASS]
    ratio = lambda r: int(r["score"]) / max(int(r["total"]), 1)
    best = max(attempts, key=ratio, default=None)
    first_pass = min(passed, key=lambda r: str(r.get("created_at") or ""), default=None)
    best_pass = max(passed, key=ratio, default=None)
    return {"attempts": len(attempts), "best": best, "passed": first_pass, "best_pass": best_pass}


def open_exam() -> None:
    ss = _state()
    ss["edu_lesson"] = EXAM_ID
    ss["edu_stage"] = "exam"
    ss["edu_attempt"] += 1
    ss["edu_exam"] = build_exam()
    ss.pop("edu_exam_answers", None)


def _when(value) -> str:
    try:
        stamp = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return stamp.strftime("%B %d, %Y")
    except ValueError:
        return ""


@st.cache_data(show_spinner=False, max_entries=64)
def _certificate_files(name: str, pct: int, issued_iso: str, cert_id: str | None):
    import certificate
    img = certificate.render_certificate(name, pct, dt.date.fromisoformat(issued_iso), cert_id)
    return certificate.preview(img), certificate.to_png(img), certificate.to_pdf(img)


def _issued_date(value) -> dt.date:
    try:
        return dt.datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()
    except ValueError:
        return dt.date.today()


def certificate_section(profile, history, where: str) -> None:
    """Certificate badge, name form, preview and downloads for someone who passed the final exam."""
    import certificate
    ss = _state()
    exam = exam_status(history)
    best, first = exam["best_pass"], exam["passed"]
    if not best:
        return
    store = _store(profile)
    cert = None
    if store is not None:
        key = f"edu_cert_{profile['id']}"
        if key not in ss:
            try:
                ss[key] = store.get_certificate(profile["id"])
            except Exception:
                ss[key] = None
                st.caption("Couldn't load your saved certificate right now.")
        cert = ss[key]
    name = cert["full_name"] if cert else ss.get("edu_cert_name")
    st.markdown(f"#### 🏅 Certificate earned: {certificate.ORG}")

    def name_form(label, button, initial=""):
        with st.form(f"cert_name_{where}"):
            typed = st.text_input(label, value=initial, max_chars=certificate.MAX_NAME,
                                  placeholder="e.g. Jordan Lee")
            go = st.form_submit_button(button, type="primary")
        if not go:
            return
        try:
            clean = certificate.clean_name(typed)
        except ValueError as error:
            st.error(str(error))
            return
        if store is None:
            ss["edu_cert_name"] = clean
            st.rerun()
        from auth import blocked, record
        wait = blocked("account_change", profile["id"])
        if wait:
            st.error(wait)
            return
        record("account_change", profile["id"])
        try:
            ss[f"edu_cert_{profile['id']}"] = store.save_certificate(profile["id"], clean, best["score"], best["total"])
            st.rerun()
        except Exception as error:
            st.error(str(error) if isinstance(error, AccountError)
                     else "Couldn't save your certificate right now. Please try again in a minute.")

    if not name:
        st.markdown("Type your **full name** exactly as you want it printed on your certificate.")
        name_form("Your full name", "Create my certificate")
        if store is None:
            st.caption("Tip: log in before taking the exam to get a certificate ID saved to your account.")
        return

    if cert:
        pct = round(int(cert["score"]) / max(int(cert["total"]), 1) * 100)
        issued = _issued_date(cert.get("issued_at"))
        cert_id = cert["cert_id"]
    else:
        pct = round(int(best["score"]) / max(int(best["total"]), 1) * 100)
        issued = _issued_date(first.get("created_at"))
        cert_id = None
    try:
        small, png, pdf = _certificate_files(name, pct, issued.isoformat(), cert_id)
    except Exception:
        st.error("Couldn't draw the certificate right now. Please try again.")
        return
    st.image(small, width="stretch")
    c1, c2 = st.columns(2)
    slug = "-".join(name.lower().split())
    c1.download_button("⬇️ Download PDF", pdf, file_name=f"junior-wealth-lab-certificate-{slug}.pdf",
                       mime="application/pdf", key=f"cert_pdf_{where}", type="primary", width="stretch")
    c2.download_button("⬇️ Download image (PNG)", png, file_name=f"junior-wealth-lab-certificate-{slug}.png",
                       mime="image/png", key=f"cert_png_{where}", width="stretch")
    if cert_id:
        st.caption(f"Certificate ID: {cert_id}")
    with st.expander("Fix the name on your certificate"):
        name_form("Your full name", "Update name", initial=name)

def view_exam(profile, history) -> None:
    ss = _state()
    best = progress_from(history)
    if st.button("← All lessons", key="edu_exam_home"):
        close_lesson()
        st.rerun()
    st.markdown("## 🎓 Final Exam")
    if len(best) < len(LESSONS):
        st.warning(f"Finish all {len(LESSONS)} lessons to unlock the final exam. You've finished {len(best)}.")
        return
    exam = ss.get("edu_exam") or build_exam()
    ss["edu_exam"] = exam
    attempt = ss["edu_attempt"]
    if ss["edu_stage"] == "exam":
        st.markdown(f"**{len(exam)} questions** from every unit, including tricky ones that mix ideas together. "
                    f"Score **{EXAM_PASS:.0%} or higher** to pass and earn your certificate. Take your time!")
        with st.form(f"exam_{attempt}"):
            answers = []
            for i, q in enumerate(exam):
                answers.append(st.radio(f"**{i + 1}. {esc(q['prompt'])}**", list(range(len(q["options"]))),
                                        format_func=lambda j, q=q: esc(q["options"][j]), index=None,
                                        key=f"exam_{attempt}_{i}"))
            submitted = st.form_submit_button("Submit exam", type="primary")
        if submitted:
            missing = [str(i + 1) for i, a in enumerate(answers) if a is None]
            if missing:
                st.warning("Answer every question first. Still blank: " + ", ".join(missing[:15])
                           + ("…" if len(missing) > 15 else ""))
            else:
                score = sum(a == q["correct"] for a, q in zip(answers, exam))
                ss["edu_exam_answers"] = answers
                ss["edu_saved"] = save_attempt(profile, EXAM_ID, score, len(exam))
                ss["edu_stage"] = "exam_result"
                st.rerun()
    else:
        answers = ss.get("edu_exam_answers") or []
        score = sum(a == q["correct"] for a, q in zip(answers, exam))
        total = max(len(exam), 1)
        if score / total >= EXAM_PASS:
            st.success(f"You passed with **{score} / {total}** ({score / total:.0%})! 🎉")
            st.balloons()
            certificate_section(profile, load_history(profile), "result")
        else:
            need = int(-(-EXAM_PASS * total // 1))
            st.warning(f"You scored **{score} / {total}** ({score / total:.0%}). You need {need} to pass. "
                       "Review the lessons you missed and try again. You'll get a new set of questions.")
        if not ss.get("edu_saved", True):
            st.caption("Couldn't save this to your account right now, so it's kept for this visit only.")
        with st.expander("Review your answers"):
            for i, (q, a) in enumerate(zip(exam, answers)):
                right = a == q["correct"]
                st.markdown(f"{'✅' if right else '❌'} **{i + 1}. {esc(q['prompt'])}**")
                if not right:
                    st.markdown(f"Your answer: {esc(q['options'][a])}  \nCorrect: **{esc(q['options'][q['correct']])}**")
                st.caption(esc(q["explain"]))
        c1, c2 = st.columns(2)
        if c1.button("🔁 Retake the exam", key="edu_exam_retake", width="stretch"):
            open_exam()
            st.rerun()
        if c2.button("All lessons", key="edu_exam_done", width="stretch"):
            close_lesson()
            st.rerun()


# ---------- Views ----------

def _lesson_label(lesson, number, best):
    if lesson["id"] in best:
        mark = "⭐" if best[lesson["id"]]["ratio"] >= MASTERY else "✅"
    else:
        mark = "📘"
    return f"{mark} {number}. {lesson['title']} · {lesson['minutes']} min"


def view_home(profile, history) -> None:
    best = progress_from(history)
    done = len(best)
    st.markdown("## 🎓 Education")
    st.markdown(
        "Short lessons that explain how investing works, from zero. Flip through each lesson, try the activity, "
        "then take a quick quiz. **These lessons teach ideas. They aren't advice on what to buy or sell.**"
    )
    c1, c2 = st.columns([3, 1.2], vertical_alignment="center")
    with c1:
        st.progress(done / len(LESSONS), text=f"{done} of {len(LESSONS)} lessons finished")
    with c2:
        nxt = next((l for l in LESSONS if l["id"] not in best), None)
        if nxt and st.button("▶ Continue learning" if done else "▶ Start lesson 1", type="primary",
                             width="stretch", key="edu_continue"):
            open_lesson(nxt["id"])
            st.rerun()
    if not profile:
        st.caption("Log in on the Account page to save your lesson history. Without an account, progress lasts for this visit.")

    tab_lessons, tab_history = st.tabs(["📚 Lessons", "🕘 My lesson history"])
    with tab_lessons:
        st.caption("📘 not started · ✅ finished · ⭐ scored 80% or more")
        number = 0
        for u, (title, desc, lessons) in enumerate(UNITS):
            unit_done = sum(1 for l in lessons if l["id"] in best)
            with st.container(key=f"card_unit_{u}"):
                st.markdown(f"#### Unit {u + 1}: {esc(title)}")
                st.caption(f"{esc(desc)} · {unit_done}/{len(lessons)} done")
                cols = st.columns(2)
                for i, lesson in enumerate(lessons):
                    number += 1
                    if cols[i % 2].button(_lesson_label(lesson, number, best), key=f"edu_open_{lesson['id']}",
                                          width="stretch"):
                        open_lesson(lesson["id"])
                        st.rerun()
        exam = exam_status(history)
        with st.container(key="card_final_exam"):
            st.markdown("#### 🎓 Final Exam")
            if exam["passed"]:
                certificate_section(profile, history, "home")
            st.caption(f"{EXAM_HARD + EXAM_PER_UNIT * len(UNITS)} hard questions from every unit. "
                       f"Score {EXAM_PASS:.0%} or higher to earn your certificate.")
            if done < len(LESSONS):
                st.markdown(f"🔒 Finish all {len(LESSONS)} lessons to unlock it ({done}/{len(LESSONS)} done).")
            elif st.button("Retake the final exam" if exam["attempts"] else "Start the final exam",
                           key="edu_open_exam", type="secondary" if exam["passed"] else "primary"):
                open_exam()
                st.rerun()
    with tab_history:
        view_history(profile, history, best)


def view_history(profile, history, best) -> None:
    if st.session_state.get("edu_history_error"):
        st.warning("Couldn't load your saved history right now. Showing this visit only.")
    if not history:
        st.info("No lessons finished yet. Finish a lesson's quiz and it will show up here.")
        return
    history = [r for r in history if r.get("lesson_id") in LESSON_BY_ID or r.get("lesson_id") == EXAM_ID]
    attempts = len(history)
    avg = sum(r["score"] / max(r["total"], 1) for r in history) / attempts
    stars = sum(1 for b in best.values() if b["ratio"] >= MASTERY)
    c1, c2, c3 = st.columns(3)
    c1.metric("Lessons finished", f"{len(best)} / {len(LESSONS)}")
    c2.metric("Quizzes taken", attempts)
    c3.metric("Average score", f"{avg:.0%}")
    st.caption(f"⭐ {stars} lessons mastered (80%+)")
    exam = exam_status(history)
    if exam["passed"]:
        st.success(f"🏅 Final exam passed on {_when(exam['passed'].get('created_at'))} "
                   f"with {exam['passed']['score']}/{exam['passed']['total']}. Certificate earned!")
    elif exam["attempts"]:
        b = exam["best"]
        st.info(f"Final exam: best score so far {b['score']}/{b['total']} "
                f"over {exam['attempts']} attempt{'s' if exam['attempts'] != 1 else ''}. You need {EXAM_PASS:.0%} to pass.")

    def when(value):
        try:
            stamp = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            return stamp.strftime("%b %d, %Y")
        except ValueError:
            return ""

    last_taken = {}
    for row in history:          # newest first, so the first one we see is the latest
        last_taken.setdefault(row["lesson_id"], row.get("created_at"))
    st.markdown("**Your lessons**")
    rows = []
    for lid, b in sorted(best.items(), key=lambda kv: POSITION[kv[0]]):
        rows.append({
            "#": POSITION[lid] + 1,
            "Lesson": LESSON_BY_ID[lid]["title"],
            "Unit": UNITS[UNIT_OF[lid]][0],
            "Best score": f"{b['score']}/{b['total']}" + (" ⭐" if b["ratio"] >= MASTERY else ""),
            "Last taken": when(last_taken.get(lid)),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    with st.expander(f"Every quiz attempt ({attempts})"):
        st.dataframe(pd.DataFrame([{
            "Date": when(r.get("created_at")),
            "Lesson": (LESSON_BY_ID[r["lesson_id"]]["title"] if r["lesson_id"] in LESSON_BY_ID
                       else "🎓 Final exam" if r["lesson_id"] == EXAM_ID else r["lesson_id"]),
            "Score": f"{r['score']}/{r['total']}",
        } for r in history]), hide_index=True, width="stretch")
    pick = st.selectbox("Review a lesson", [l["title"] for l in LESSONS if l["id"] in best], index=None,
                        placeholder="Pick a finished lesson to open it again", key="edu_review")
    if pick and st.button("Open lesson", key="edu_review_go"):
        open_lesson(next(l["id"] for l in LESSONS if l["title"] == pick))
        st.rerun()


def view_lesson(profile, lesson) -> None:
    ss = _state()
    u = UNIT_OF[lesson["id"]]
    number = POSITION[lesson["id"]] + 1
    steps = list(lesson["slides"]) + ([{"activity": lesson["activity"]}] if lesson["activity"] else [])
    top = st.columns([1, 4], vertical_alignment="center")
    if top[0].button("← All lessons", key="edu_back_home"):
        close_lesson()
        st.rerun()
    top[1].markdown(
        f'<span class="edu-badge">Unit {u + 1}: {h(UNITS[u][0])}</span>'
        f'<span class="edu-badge">Lesson {number} of {len(LESSONS)}</span>'
        f'<span class="edu-badge">⏱ {lesson["minutes"]} min</span>', unsafe_allow_html=True)
    st.markdown(f"## {esc(lesson['title'])}")

    if ss["edu_stage"] == "learn":
        step = max(0, min(ss["edu_step"], len(steps) - 1))
        st.progress((step + 1) / (len(steps) + 1), text=f"Page {step + 1} of {len(steps)}, then the quiz")
        current = steps[step]
        with st.container(key=f"card_lesson_{lesson['id']}"):
            if "activity" in current:
                render_activity(current["activity"], lesson["id"])
            else:
                st.markdown(esc(current["text"]))
                render_diagram(current["diagram"], key=f"dg_{lesson['id']}_{step}")
        back, _, nxt = st.columns([1, 1, 1.4])
        if step > 0 and back.button("← Back", key="edu_prev", width="stretch"):
            ss["edu_step"] = step - 1
            st.rerun()
        if step < len(steps) - 1:
            if nxt.button("Next →", key="edu_next", type="primary", width="stretch"):
                ss["edu_step"] = step + 1
                st.rerun()
        elif nxt.button("📝 Take the quiz", key="edu_start_quiz", type="primary", width="stretch"):
            ss["edu_attempt"] += 1
            ss["edu_quiz"] = build_quiz(lesson)
            ss["edu_stage"] = "quiz"
            st.rerun()

    elif ss["edu_stage"] == "quiz":
        quiz = ss.get("edu_quiz") or build_quiz(lesson)
        ss["edu_quiz"] = quiz
        attempt = ss["edu_attempt"]
        st.markdown(f"### 📝 Quiz: {len(quiz)} questions")
        st.caption("Pick one answer for each question, then press Check my answers.")
        with st.form(f"quiz_{lesson['id']}_{attempt}"):
            answers = []
            for i, q in enumerate(quiz):
                answers.append(st.radio(f"**{i + 1}. {esc(q['prompt'])}**", list(range(len(q["options"]))),
                                        format_func=lambda j, q=q: esc(q["options"][j]), index=None,
                                        key=f"q_{lesson['id']}_{attempt}_{i}"))
            submitted = st.form_submit_button("Check my answers", type="primary")
        if submitted:
            if any(a is None for a in answers):
                st.warning("Answer every question first.")
            else:
                score = sum(a == q["correct"] for a, q in zip(answers, quiz))
                ss["edu_answers"] = answers
                ss["edu_saved"] = save_attempt(profile, lesson["id"], score, len(quiz))
                ss["edu_stage"] = "result"
                st.rerun()
        if st.button("← Back to the lesson", key="edu_quiz_back"):
            ss["edu_stage"] = "learn"
            st.rerun()

    else:  # result
        quiz, answers = ss.get("edu_quiz") or [], ss.get("edu_answers") or []
        score = sum(a == q["correct"] for a, q in zip(answers, quiz))
        total = max(len(quiz), 1)
        ratio = score / total
        if ratio >= MASTERY:
            st.success(f"⭐ You scored **{score} / {total}**. Great job, you've mastered this lesson!")
            st.balloons()
        elif ratio >= 0.5:
            st.info(f"✅ You scored **{score} / {total}**. Nice work! Retake it to try for 80% and a star.")
        else:
            st.warning(f"You scored **{score} / {total}**. Flip back through the lesson and try again. "
                       "You'll get different questions.")
        if not ss.get("edu_saved", True):
            st.caption("Couldn't save this to your account right now, so it's kept for this visit only.")
        for i, (q, a) in enumerate(zip(quiz, answers)):
            right = a == q["correct"]
            with st.container(border=True):
                st.markdown(f"{'✅' if right else '❌'} **{i + 1}. {esc(q['prompt'])}**")
                if not right:
                    st.markdown(f"Your answer: {esc(q['options'][a])}")
                st.markdown(f"Correct answer: **{esc(q['options'][q['correct']])}**")
                st.caption(esc(q["explain"]))
        c1, c2, c3 = st.columns(3)
        if c1.button("🔁 Retake (new questions)", key="edu_retake", width="stretch"):
            ss["edu_attempt"] += 1
            ss["edu_quiz"] = build_quiz(lesson)
            ss["edu_stage"] = "quiz"
            st.rerun()
        idx = POSITION[lesson["id"]]
        if idx + 1 < len(LESSONS) and c2.button("Next lesson →", key="edu_next_lesson", type="primary",
                                                width="stretch"):
            open_lesson(LESSONS[idx + 1]["id"])
            st.rerun()
        if c3.button("All lessons", key="edu_done", width="stretch"):
            close_lesson()
            st.rerun()


def page_education(profile) -> None:
    ss = _state()
    st.markdown(EDU_CSS, unsafe_allow_html=True)
    history = load_history(profile)
    lesson = LESSON_BY_ID.get(ss["edu_lesson"])
    if ss["edu_lesson"] == EXAM_ID:
        view_exam(profile, history)
    elif lesson:
        view_lesson(profile, lesson)
    else:
        view_home(profile, history)
