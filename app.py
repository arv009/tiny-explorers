"""Tiny Explorers - a simple learning game for toddlers.

Games: Animals, Colors, Shapes, Objects, Letters, Numbers and Tracing.
Each game has its own level (1-5). Collect 5 stars to level up.

Run locally:  streamlit run app.py
"""

import json
import time
from pathlib import Path
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Tiny Explorers", page_icon=":material/school:", layout="centered",
                   initial_sidebar_state="collapsed")

from content import (
    BUILDERS, CATEGORIES, CHAMPION, GAMES, GOOD_JOB, LEVEL_INFO, MAX_LEVEL, STARS_TO_LEVEL_UP,
    TRACE_SETS, TRY_AGAIN, clip_name, level_up_phrase,
)

HERE = Path(__file__).parent

# Seconds to keep a right answer on screen before the next question
PAUSE_AFTER_RIGHT = 3.0
PAUSE_AFTER_LEVEL_UP = 4.5

# Finger-tracing pad (components/tracer/index.html). It reports back when done.
tracer = components.declare_component("tracer", path=str(HERE / "components" / "tracer"))

# Drawn shapes for the Shapes game (no emojis)
SHAPE_SVG = {
    "circle": '<circle cx="50" cy="50" r="40" fill="#e63946"/>',
    "square": '<rect x="12" y="12" width="76" height="76" rx="5" fill="#1d6fe0"/>',
    "triangle": '<polygon points="50,8 94,88 6,88" fill="#2bb24c" stroke-linejoin="round"/>',
    "star": '<polygon points="50,5 62,37 96,38 69,59 79,93 50,73 21,93 31,59 4,38 38,37" fill="#ffc300"/>',
    "heart": ('<path d="M50 90 C18 67 5 51 5 32 C5 17 17 7 30 7 C39 7 46 12 50 20 '
              'C54 12 61 7 70 7 C83 7 95 17 95 32 C95 51 82 67 50 90Z" fill="#ff5d8f"/>'),
    "diamond": '<polygon points="50,4 92,50 50,96 8,50" fill="#8e44ad"/>',
    "moon": '<path d="M64 6 A44 44 0 1 0 94 70 A36 36 0 1 1 64 6Z" fill="#ff8c1a"/>',
}


def svg_url(name):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{SHAPE_SVG[name]}</svg>'
    return "data:image/svg+xml;utf8," + quote(svg)


def folder_stamp(*parts):
    """Changes whenever files are added/removed, so cached lists refresh after updates."""
    folder = HERE.joinpath(*parts)
    return tuple(sorted((d.name, d.stat().st_mtime) for d in [folder, *folder.iterdir()] if d.is_dir()))


@st.cache_resource
def recorded_clips(stamp=None):
    """Names of the voice clips made by make_voice.py."""
    return {f.name for f in (HERE / "static" / "voice").glob("*.mp3")}


@st.cache_resource
def photo_files(stamp=None):
    """Photos available under static/ (e.g. 'animals/dog.jpg')."""
    folder = HERE / "static"
    return {f.relative_to(folder).as_posix() for f in folder.glob("*/*.jpg")}


def photo_url(path):
    """Browser URL for a photo in static/, or None if it's missing."""
    if path and path in photo_files(folder_stamp("static")):
        return f"app/static/{path}"
    return None


def player_js():
    """The sound player, stamped with a version so open pages pick up changes."""
    import hashlib
    js = (HERE / "assets" / "voice_player.js").read_text()
    version = hashlib.sha1(js.encode()).hexdigest()[:10]
    return js.replace("__VERSION__", version), version


# ---------------------------------------------------------------------------
# Game state
# ---------------------------------------------------------------------------

ss = st.session_state
ss.setdefault("category", "animals")
ss.setdefault("trace_set", "trace_lines")
ss.setdefault("levels", {})
ss.setdefault("stars", {})
for g in GAMES:
    ss.levels.setdefault(g, 1)
    ss.stars.setdefault(g, 0)
ss.setdefault("wrong", set())
ss.setdefault("message", None)      # (kind, text) shown under the buttons
ss.setdefault("say_lines", [])      # sounds/sentences to play next, in order
ss.setdefault("say_id", 0)
ss.setdefault("sound_on", True)
ss.setdefault("solved", None)       # set while we pause to celebrate a right answer
ss.setdefault("done_ids", set())    # tracing questions already counted


def game():
    """The game being played (each tracing set counts as its own game)."""
    return ss.trace_set if ss.category == "tracing" else ss.category


def say(*lines):
    ss.say_lines = list(lines)
    ss.say_id += 1


def new_question(announce=True):
    level = ss.levels[game()]
    q = BUILDERS[game()](level)
    # avoid asking the exact same thing twice in a row
    if "q" in ss and q["prompt"] == ss.q.get("prompt"):
        q = BUILDERS[game()](level)
    ss.q = q
    ss.wrong = set()
    ss.solved = None
    if announce:
        say(q["speak"])
    return q


def choose_category(cat):
    ss.category = cat
    ss.message = None
    new_question()


def choose_trace_set(name):
    ss.trace_set = name
    ss.message = None
    new_question()


def set_level():
    ss.levels[game()] = ss.level_picker
    ss.stars[game()] = 0
    ss.message = None
    new_question()


def reset_all():
    for g in GAMES:
        ss.levels[g] = 1
        ss.stars[g] = 0
    ss.message = None
    new_question()


def skip_question():
    ss.message = None
    new_question()


def right_answer():
    """Star, celebration and level-up. The next question comes after a short pause."""
    g = game()
    q = ss.q
    ss.stars[g] += 1
    ss.solved = q["answer"] or "traced"
    ss.message = None
    if ss.stars[g] >= STARS_TO_LEVEL_UP:
        ss.stars[g] = 0
        if ss.levels[g] < MAX_LEVEL:
            ss.levels[g] += 1
            ss.message = ("level", f"LEVEL UP! You reached level {ss.levels[g]}!")
            say(GOOD_JOB, level_up_phrase(ss.levels[g]))
            return
        ss.message = ("level", "You're a champion! Keep playing!")
        say(GOOD_JOB, CHAMPION)
        return
    say(GOOD_JOB)  # just "Good job!" - no pop-up, no balloons


def answer(label):
    if ss.solved:  # already celebrating - ignore extra taps
        return
    q = ss.q
    if label != q["answer"]:
        ss.wrong.add(label)
        ss.message = ("try", "Oops! Try again!")
        say(TRY_AGAIN, q["speak"])
        return
    right_answer()


if "q" not in ss or "id" not in ss.q:
    new_question()

# The tracing pad reports {"qid": ..., "done": True} when the child finishes
traced = ss.get("tracer_pad")
if (ss.category == "tracing" and isinstance(traced, dict) and traced.get("done")
        and traced.get("qid") == ss.q.get("id") and traced["qid"] not in ss.done_ids
        and not ss.solved):
    ss.done_ids.add(traced["qid"])
    right_answer()

# ---------------------------------------------------------------------------
# Styling - big, bright, finger-friendly buttons
# ---------------------------------------------------------------------------

st.markdown(
    """
    <style>
    .block-container { padding-top: 3.5rem; max-width: 760px; }
    /* phone friendly: no double-tap zoom delay, no grey tap flash, no text selection */
    button { touch-action: manipulation; -webkit-tap-highlight-color: transparent;
             -webkit-user-select: none; user-select: none; }
    .stAppDeployButton, [data-testid="stMainMenu"], [data-testid="stStatusWidget"] { display: none; }
    header[data-testid="stHeader"] { background: transparent; }
    /* hide the invisible voice iframe so it takes no space */
    .stElementContainer:has(iframe[height="0"]) { display: none; }
    .title { text-align:center; font-size: 2.6rem; font-weight: 800; margin: 0; letter-spacing: .02em; }
    .title span:nth-child(1) { color: #ef476f; } .title span:nth-child(2) { color: #118ab2; }
    .level-row { text-align:center; font-size: 1.3rem; margin: .25rem 0 0; }
    .stars { text-align:center; font-size: 2.3rem; letter-spacing: .25rem; margin: 0; line-height: 1.2; }
    .stars .on { color: #ffb703; } .stars .off { color: #e3d9c3; }
    .prompt { text-align:center; font-size: 2.4rem; font-weight: 800; margin: .5rem 0; }
    .picture-photo { text-align: center; margin: 0 0 .75rem; }
    .picture-photo img { max-width: 100%; height: 220px; object-fit: cover; border-radius: 24px;
                         border: 4px solid #ffd166; }
    .count-grid { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px;
                  max-width: 460px; margin: 0 auto .9rem; }
    .count-grid img { width: 72px; height: 72px; object-fit: cover; border-radius: 50%;
                      border: 3px solid #ffd166; background: #fff; }
    .msg { text-align:center; font-size: 1.6rem; font-weight: 700; padding: .6rem;
           border-radius: 18px; margin-top: .75rem; }
    .msg.good  { background:#d8f5d0; color:#1d6b12; }
    .msg.try   { background:#ffe8cc; color:#9a4b00; }
    .msg.level { background:#fff3b0; color:#7a5a00; font-size: 2rem; }

    /* answer buttons */
    [class*="st-key-choices"] button {
        min-height: 170px; border-radius: 28px; border: 4px solid #ffd166;
        background: #ffffff; transition: transform .1s ease;
    }
    [class*="st-key-choices"] button:hover { transform: scale(1.04); border-color: #ef476f; }
    [class*="st-key-choices"] button p { font-size: 84px !important; line-height: 1; font-weight: 800; }
    [class*="st-key-choices"] button:disabled { opacity: .25; filter: grayscale(1); }

    /* picture buttons: all exactly the same size (the hidden name never changes it) */
    .st-key-choices_pics button { height: 170px; min-height: 170px; padding: 0; overflow: hidden; }
    .st-key-choices_pics button p { font-size: 0 !important; opacity: 0; }

    /* game menu */
    .st-key-cats button, .st-key-tracesets button { border-radius: 18px; min-height: 52px; }
    .st-key-cats button p, .st-key-tracesets button p { font-size: 1.05rem; font-weight: 700; }
    .st-key-tracesets { margin-top: .25rem; }
    /* keep buttons side by side on phones instead of stacking */
    [class*="st-key-choices"] [data-testid="stHorizontalBlock"],
    .st-key-cats [data-testid="stHorizontalBlock"],
    .st-key-tracesets [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: .5rem; }
    [class*="st-key-choices"] [data-testid="stColumn"],
    .st-key-cats [data-testid="stColumn"],
    .st-key-tracesets [data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; width: auto !important; }
    @media (max-width: 640px) {
        .block-container { padding: 2.75rem .75rem 2rem; }
        .title { font-size: 1.9rem; }
        .stars { font-size: 1.9rem; }
        .prompt { font-size: 1.9rem; }
        .picture-photo img { height: 160px; }
        .count-grid { gap: 8px; max-width: 350px; }
        .count-grid img { width: 62px; height: 62px; }
        .msg { font-size: 1.25rem; }
        .msg.level { font-size: 1.5rem; }
        .st-key-cats [data-testid="stHorizontalBlock"],
        .st-key-tracesets [data-testid="stHorizontalBlock"] { gap: .3rem; }
        .st-key-cats button, .st-key-tracesets button { min-height: 48px; padding: .25rem; }
        .st-key-cats button p, .st-key-tracesets button p { font-size: .85rem; }
        [class*="st-key-choices"] button { min-height: 135px; }
        [class*="st-key-choices"] button p { font-size: 60px !important; }
        /* picture options: one per row on phones, all the same size */
        .st-key-choices_pics [data-testid="stHorizontalBlock"] { flex-direction: column; gap: .7rem; }
        .st-key-choices_pics [data-testid="stColumn"] { width: 100% !important; flex: 1 1 auto !important; }
        .st-key-choices_pics button { height: 150px; min-height: 150px; }
        .st-key-choices_pics button p { font-size: 0 !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar - grown-up controls
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("Grown-ups")
    st.toggle("Read questions out loud", key="sound_on")
    ss.level_picker = ss.levels[game()]  # keep picker in sync with the game
    st.selectbox(
        "Level for this game",
        options=list(range(1, MAX_LEVEL + 1)),
        format_func=lambda n: f"Level {n} - {LEVEL_INFO[game()][n]}",
        key="level_picker",
        on_change=set_level,
    )
    st.button("Skip this question", on_click=skip_question, width="stretch")
    st.button("Start over (all games)", on_click=reset_all, width="stretch")
    st.caption(f"Get {STARS_TO_LEVEL_UP} stars to level up. Each game has its own level.")
    st.caption("Photos: Wikimedia Commons - credits for "
               "[animals](app/static/animals/CREDITS.md), [colors](app/static/colors/CREDITS.md), "
               "[objects](app/static/objects/CREDITS.md), [letters](app/static/letters/CREDITS.md). "
               "Voice: Microsoft neural TTS.")

# ---------------------------------------------------------------------------
# Main screen
# ---------------------------------------------------------------------------

st.markdown('<div class="title"><span>Tiny</span> <span>Explorers</span></div>',
            unsafe_allow_html=True)

with st.container(key="cats"):
    menu = list(CATEGORIES.items())
    for row in (menu[:4], menu[4:]):
        for col, (cat, label) in zip(st.columns(len(row)), row):
            col.button(label, key=f"cat_{cat}", width="stretch",
                       type="primary" if cat == ss.category else "secondary",
                       on_click=choose_category, args=(cat,))

if ss.category == "tracing":
    with st.container(key="tracesets"):
        for col, (name, label) in zip(st.columns(len(TRACE_SETS)), TRACE_SETS.items()):
            col.button(label, key=f"set_{name}", width="stretch",
                       type="primary" if name == ss.trace_set else "secondary",
                       on_click=choose_trace_set, args=(name,))

g = game()
level = ss.levels[g]
stars = ss.stars[g]
st.markdown(
    f'<div class="level-row">Level <b>{level}</b> of {MAX_LEVEL} · {LEVEL_INFO[g][level]}</div>'
    f'<div class="stars"><span class="on">{"★" * stars}</span>'
    f'<span class="off">{"★" * (STARS_TO_LEVEL_UP - stars)}</span></div>',
    unsafe_allow_html=True,
)

q = ss.q
st.markdown(f'<div class="prompt">{q["prompt"]}</div>', unsafe_allow_html=True)

big_photo = photo_url(q.get("picture_photo"))
if big_photo:
    st.markdown(f'<div class="picture-photo"><img src="{big_photo}" alt=""></div>',
                unsafe_allow_html=True)

if q.get("count"):
    url = photo_url(q["count"]["photo"])
    imgs = "".join(f'<img src="{url}" alt="">' for _ in range(q["count"]["n"]))
    st.markdown(f'<div class="count-grid">{imgs}</div>', unsafe_allow_html=True)

if q.get("trace"):
    # Finger tracing pad
    tracer(qid=q["id"], key="tracer_pad", default=None, **q["trace"])
else:
    # Answer buttons: 2 or 3 per row
    choices = q["choices"]
    per_row = 2 if len(choices) in (2, 4) else 3

    # Pictures on the buttons: photos, drawn shapes or paint dots.
    # The text label stays (hidden) for screen readers and as a fallback.
    css = []
    for i, label in enumerate(choices):
        art = q["art"].get(label, {})
        if "photo" in art and (url := photo_url(art["photo"])):
            bg = f'#fff url("{url}") center 30% / cover no-repeat'  # fills the whole frame
        elif "shape" in art:
            bg = f'#fff url("{svg_url(art["shape"])}") center / auto 70% no-repeat'
        elif "dot" in art:
            bg = (f'#fff radial-gradient(circle closest-side, {art["dot"]} 0 70%, '
                  f'rgba(0,0,0,.18) 71% 75%, transparent 76%) center / 100% 100% no-repeat')
        else:
            continue
        css.append(f".st-key-choice_{i} button {{ background: {bg}; }}")
    # Highlight the right answer while celebrating
    if ss.solved and ss.solved in choices:
        i = choices.index(ss.solved)
        css.append(f".st-key-choice_{i} button:disabled {{ opacity: 1; filter: none; "
                   f"border: 6px solid #06d6a0; transform: scale(1.06); box-shadow: 0 0 0 6px #c8f7e6; }}")
    # Stacked on phones: taller frames when there are only a few, so photos crop less
    if q["art"] and len(choices) <= 3:
        css.append("@media (max-width: 640px) { .st-key-choices_pics button "
                   "{ height: 200px !important; min-height: 200px !important; } }")
    if css:
        st.markdown(f"<style>{''.join(css)}</style>", unsafe_allow_html=True)

    # picture options get their own layout (equal sizes, stacked on phones)
    with st.container(key="choices_pics" if q["art"] else "choices"):
        for start in range(0, len(choices), per_row):
            row = st.columns(per_row)
            for i, (col, label) in enumerate(zip(row, choices[start:start + per_row]), start):
                col.button(label, key=f"choice_{i}", width="stretch",
                           disabled=label in ss.wrong or bool(ss.solved),
                           on_click=answer, args=(label,))

if ss.message:
    kind, text = ss.message
    st.markdown(f'<div class="msg {kind}">{text}</div>', unsafe_allow_html=True)

st.button("Say it again", icon=":material/volume_up:", width="stretch",
          on_click=say, args=(q["speak"],))

# ---------------------------------------------------------------------------
# Voice - plays the natural recorded clips (static/voice, made by make_voice.py).
# A tiny component installs the player into the main page once, then hands it
# the sentences to say. say_id changes each time so the snippet re-runs.
# ---------------------------------------------------------------------------

if ss.sound_on and ss.say_lines:
    clips = recorded_clips(folder_stamp("static", "voice"))
    js, version = player_js()
    items = [{"text": t, "file": f"voice/{clip_name(t)}" if clip_name(t) in clips else None}
             for t in ss.say_lines]
    components.html(
        f"""
        <script>
        // line #{ss.say_id}
        (function() {{
          const P = window.parent;
          if (!P.__teVoice || P.__teVoice.v !== {json.dumps(version)}) {{
            const s = P.document.createElement("script");
            s.textContent = {json.dumps(js)};
            P.document.head.appendChild(s);
          }}
          P.__teVoice.play({json.dumps(json.dumps(items))});
        }})();
        </script>
        """,
        height=0,
    )

# ---------------------------------------------------------------------------
# After a right answer: keep the celebration on screen, then the next question
# ---------------------------------------------------------------------------

if ss.solved:
    level_up = ss.message and ss.message[0] == "level"
    time.sleep(PAUSE_AFTER_LEVEL_UP if level_up else PAUSE_AFTER_RIGHT)
    ss.message = None
    new_question()  # also reads the new question out loud
    st.rerun()
