"""Tiny Explorers - a simple learning game for toddlers.

Categories: Animals, Colors, Shapes, Letters, Numbers.
Each category has its own level (1-5). Collect 5 stars to level up.

Run locally:  streamlit run app.py
"""

import json
import random
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Tiny Explorers", page_icon="🦁", layout="centered",
                   initial_sidebar_state="collapsed")

from content import (
    BUILDERS, CATEGORIES, CHAMPION, LEVEL_INFO, MAX_LEVEL, PRAISE, STARS_TO_LEVEL_UP,
    TRY_AGAIN, clip_name, level_up_phrase,
)

HERE = Path(__file__).parent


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
    """Browser URL for a photo, or None if it's missing or photos are off."""
    if path and ss.photos_on and path in photo_files(folder_stamp("static")):
        return f"app/static/{path}"
    return None


@st.cache_resource
def player_js():
    return (HERE / "assets" / "voice_player.js").read_text()

# ---------------------------------------------------------------------------
# Game state
# ---------------------------------------------------------------------------

ss = st.session_state
if "category" not in ss:
    ss.category = "animals"
    ss.levels = {c: 1 for c in CATEGORIES}
    ss.stars = {c: 0 for c in CATEGORIES}
    ss.wrong = set()
    ss.message = None       # (kind, text) shown under the buttons
    ss.celebrate = False    # show balloons on the next render
    ss.say_lines = []       # sentences to speak next, in order
    ss.say_id = 0
    ss.sound_on = True
    ss.photos_on = True


ss.setdefault("say_lines", [])
ss.setdefault("photos_on", True)
ss.setdefault("solved", None)  # the right answer, while we pause to celebrate it

# Seconds to keep a right answer on screen before the next question
PAUSE_AFTER_RIGHT = 3.0
PAUSE_AFTER_LEVEL_UP = 4.5


def say(*lines):
    ss.say_lines = list(lines)
    ss.say_id += 1


def new_question(announce=True):
    level = ss.levels[ss.category]
    q = BUILDERS[ss.category](level)
    # avoid asking the exact same thing twice in a row
    if "q" in ss and q["answer"] == ss.q["answer"] and q["prompt"] == ss.q["prompt"]:
        q = BUILDERS[ss.category](level)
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


def set_level():
    ss.levels[ss.category] = ss.level_picker
    ss.stars[ss.category] = 0
    ss.message = None
    new_question()


def reset_all():
    for c in CATEGORIES:
        ss.levels[c] = 1
        ss.stars[c] = 0
    ss.message = None
    new_question()


def answer(label):
    q = ss.q
    cat = ss.category
    if ss.solved:  # already celebrating - ignore extra taps
        return
    if label != q["answer"]:
        ss.wrong.add(label)
        ss.message = ("try", "Oops! Try again 💪")
        say(TRY_AGAIN, q["speak"])
        return

    # Right answer: celebrate for a few seconds; the next question comes after
    # the pause at the bottom of the page.
    praise = random.choice(PRAISE)
    ss.stars[cat] += 1
    ss.celebrate = True
    ss.solved = label
    if ss.stars[cat] >= STARS_TO_LEVEL_UP:
        ss.stars[cat] = 0
        if ss.levels[cat] < MAX_LEVEL:
            ss.levels[cat] += 1
            lvl = ss.levels[cat]
            ss.message = ("level", f"🏆 LEVEL UP! You reached level {lvl}!")
            say(level_up_phrase(lvl))
            return
        ss.message = ("level", "👑 You're a champion! Keep playing!")
        say(CHAMPION)
        return
    ss.message = ("good", f"🎉 {praise} {q['reveal']}")
    ss.say_lines = []  # no spoken praise


if "q" not in ss:
    new_question()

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
    .title { text-align:center; font-size: 2.6rem; font-weight: 800; margin: 0; }
    .level-row { text-align:center; font-size: 1.3rem; margin: .25rem 0 0; }
    .stars { text-align:center; font-size: 2.2rem; letter-spacing: .3rem; margin: 0; }
    .prompt { text-align:center; font-size: 2.4rem; font-weight: 800; margin: .5rem 0; }
    .picture { text-align:center; font-size: 5rem; line-height: 1.2; margin: 0 0 .5rem;
               word-break: break-word; }
    .picture.count { font-size: 3.2rem; letter-spacing: .4rem; }
    .picture-photo { text-align: center; margin: 0 0 .75rem; }
    .picture-photo img { max-width: 100%; height: 220px; object-fit: cover; border-radius: 24px;
                         border: 4px solid #ffd166; }
    .msg { text-align:center; font-size: 1.6rem; font-weight: 700; padding: .6rem;
           border-radius: 18px; margin-top: .75rem; }
    .msg.good  { background:#d8f5d0; color:#1d6b12; }
    .msg.try   { background:#ffe8cc; color:#9a4b00; }
    .msg.level { background:#fff3b0; color:#7a5a00; font-size: 2rem; }

    /* answer buttons */
    .st-key-choices button {
        min-height: 150px; border-radius: 28px; border: 4px solid #ffd166;
        background: #ffffff; transition: transform .1s ease;
    }
    .st-key-choices button:hover { transform: scale(1.04); border-color: #ef476f; }
    .st-key-choices button p { font-size: 84px !important; line-height: 1; font-weight: 800; }
    .st-key-choices button:disabled { opacity: .25; filter: grayscale(1); }
    .st-key-choices button { min-height: 170px; }

    /* category buttons */
    .st-key-cats button { border-radius: 18px; min-height: 56px; }
    .st-key-cats button p { font-size: 1.05rem; font-weight: 700; }
    /* keep buttons side by side on phones instead of stacking */
    .st-key-choices [data-testid="stHorizontalBlock"],
    .st-key-cats [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: .5rem; }
    .st-key-choices [data-testid="stColumn"],
    .st-key-cats [data-testid="stColumn"] { min-width: 0 !important; flex: 1 1 0 !important; width: auto !important; }
    @media (max-width: 640px) {
        .block-container { padding: 2.75rem .75rem 2rem; }
        .stars { font-size: 1.8rem; }
        .picture { font-size: 4rem; }
        .picture.count { font-size: 2.4rem; letter-spacing: .2rem; }
        .picture-photo img { height: 160px; }
        .msg { font-size: 1.25rem; }
        .msg.level { font-size: 1.5rem; }
        .st-key-cats [data-testid="stHorizontalBlock"] { gap: .3rem; }
        .st-key-cats button { min-height: 64px; padding: .25rem; }
        .st-key-cats button p { font-size: .75rem; }
        .title { font-size: 1.9rem; }
        .st-key-choices button { min-height: 135px; }
        .st-key-choices button p { font-size: 60px !important; }
        .prompt { font-size: 1.9rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar - grown-up controls
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("👪 Grown-ups")
    st.toggle("🔊 Read questions out loud", key="sound_on")
    st.toggle("📷 Real photos (animals and colors)", key="photos_on")
    ss.level_picker = ss.levels[ss.category]  # keep picker in sync with the game
    st.selectbox(
        "Level for this game",
        options=list(range(1, MAX_LEVEL + 1)),
        format_func=lambda n: f"Level {n} - {LEVEL_INFO[ss.category][n]}",
        key="level_picker",
        on_change=set_level,
    )
    st.button("🔄 Start over (all games)", on_click=reset_all, width="stretch")
    st.caption(f"Get {STARS_TO_LEVEL_UP} stars to level up. Each game has its own level.")
    st.caption("Photos: Wikimedia Commons ([animal credits](app/static/animals/CREDITS.md), "
               "[color credits](app/static/colors/CREDITS.md)). Voice: Microsoft neural TTS.")

# ---------------------------------------------------------------------------
# Main screen
# ---------------------------------------------------------------------------

st.markdown('<div class="title">🦁 Tiny Explorers 🌈</div>', unsafe_allow_html=True)

with st.container(key="cats"):
    cols = st.columns(len(CATEGORIES))
    for col, (cat, label) in zip(cols, CATEGORIES.items()):
        col.button(label, key=f"cat_{cat}", width="stretch",
                   type="primary" if cat == ss.category else "secondary",
                   on_click=choose_category, args=(cat,))

cat = ss.category
level = ss.levels[cat]
stars = ss.stars[cat]
st.markdown(
    f'<div class="level-row">Level <b>{level}</b> of {MAX_LEVEL} · {LEVEL_INFO[cat][level]}</div>'
    f'<div class="stars">{"⭐" * stars}{"☆" * (STARS_TO_LEVEL_UP - stars)}</div>',
    unsafe_allow_html=True,
)

q = ss.q
st.markdown(f'<div class="prompt">{q["prompt"]}</div>', unsafe_allow_html=True)
big_photo = photo_url(q.get("picture_photo"))
if big_photo:
    st.markdown(f'<div class="picture-photo"><img src="{big_photo}" alt="{q["picture"]}"></div>',
                unsafe_allow_html=True)
elif q["picture"]:
    extra = " count" if cat == "numbers" else ""
    st.markdown(f'<div class="picture{extra}">{q["picture"]}</div>', unsafe_allow_html=True)

# Lay out answer buttons: 2 or 3 per row
choices = q["choices"]
per_row = 2 if len(choices) in (2, 4) else 3

# Real photos on the buttons (the emoji label stays for screen readers)
photos = {label: url for label, path in q.get("photos", {}).items() if (url := photo_url(path))}
photo_css = "".join(
    f'.st-key-choice_{i} button {{ background: #fff url("{photos[label]}") center 22% / cover no-repeat; }}'
    f'.st-key-choice_{i} button p {{ opacity: 0; }}'
    for i, label in enumerate(choices) if label in photos
)
if photo_css:
    st.markdown(f"<style>{photo_css}</style>", unsafe_allow_html=True)

with st.container(key="choices"):
    for start in range(0, len(choices), per_row):
        row = st.columns(per_row)
        for i, (col, label) in enumerate(zip(row, choices[start:start + per_row]), start):
            col.button(label, key=f"choice_{i}", width="stretch",
                       disabled=label in ss.wrong or bool(ss.solved),
                       on_click=answer, args=(label,))

# Highlight the right answer while celebrating
if ss.solved and ss.solved in choices:
    i = choices.index(ss.solved)
    st.markdown(
        f"<style>.st-key-choice_{i} button:disabled {{ opacity: 1; filter: none; "
        f"border: 6px solid #06d6a0; transform: scale(1.06); "
        f"box-shadow: 0 0 0 6px #c8f7e6; }}</style>",
        unsafe_allow_html=True,
    )

if ss.message:
    kind, text = ss.message
    st.markdown(f'<div class="msg {kind}">{text}</div>', unsafe_allow_html=True)

c1, c2 = st.columns(2)
c1.button("🔊 Say it again", width="stretch", on_click=say, args=(q["speak"],))
c2.button("⏭️ New question", width="stretch",
          on_click=lambda: (ss.__setitem__("message", None), new_question()))

if ss.celebrate:
    st.balloons()
    ss.celebrate = False

# ---------------------------------------------------------------------------
# Voice - plays the natural recorded clips (static/voice, made by make_voice.py).
# A tiny component installs the player into the main page once, then hands it
# the sentences to say. say_id changes each time so the snippet re-runs.
# ---------------------------------------------------------------------------

if ss.sound_on and ss.say_lines:
    clips = recorded_clips(folder_stamp("static", "voice"))
    items = [{"text": t, "file": clip_name(t) if clip_name(t) in clips else None}
             for t in ss.say_lines]
    components.html(
        f"""
        <script>
        // line #{ss.say_id}
        (function() {{
          const P = window.parent;
          if (!P.__teVoice) {{
            const s = P.document.createElement("script");
            s.textContent = {json.dumps(player_js())};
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
