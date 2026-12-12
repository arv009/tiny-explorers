# 🦁 Tiny Explorers

A simple learning game for toddlers, made with Python and Streamlit.

**Games:** Animals · Colors · Shapes · Objects · Letters · Numbers · Tracing (lines & shapes, numbers, letters)

**Levels:** each game (and each tracing set) has 5 levels. Get 5 stars to level up.

| Level | What changes |
|-------|--------------|
| 1 | 2 big choices, a few easy items |
| 2–3 | 3 choices, more items |
| 4 | 4 choices, all items (Letters: "Apple starts with…") |
| 5 | 6 choices plus a challenge (Animals: "Who says Moo?", Colors: "What color is the pumpkin?", Objects: "Which one do we drink from?", Letters: little letters) |

**Tracing:** kids trace with a finger. It counts when most of the guide is covered (every part of it, not just one end); scribbling doesn't count. Higher levels need neater tracing.

**After a right answer:** a clap sound, the right picture glows for 3 seconds, then the next question is read out. No pop-ups or balloons.

Real photos everywhere, drawn shapes and paint dots - no emojis.
Grown-ups can turn the voice off, pick a level, skip a question, or start over in the sidebar (tap `>>` at the top left).

## Files

| File / folder | What it is |
|---|---|
| `app.py` | The Streamlit app (screens, buttons, levels) |
| `content.py` | All the animals, colors, shapes, letters, numbers and sentences |
| `make_voice.py` | Records the voice clips (run when you change sentences) |
| `assets/voice_player.js` | Plays the clips and the clap; works on phones after the first tap |
| `components/tracer/` | The finger-tracing pad (plain HTML/JS, no build step) |
| `make_clap.py` | Makes the clap sound in `static/sfx/` |
| `static/voice/` | Recorded voice clips (natural "Ava" neural voice). Only questions, "try again" and level-ups are spoken |
| `static/animals/`, `colors/`, `objects/`, `letters/` | Photos from Wikimedia Commons + `CREDITS.md` in each |
| `.streamlit/config.toml` | Colors, and turns on serving of the `static` folder |

## Run it on your computer

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Changing what the game says

Edit `content.py`, then record the new sentences (needs internet):

```bash
pip install edge-tts
python make_voice.py
```

To try a different voice, change `VOICE` at the top of `make_voice.py` and run `python make_voice.py --redo`.
If a sentence has no clip, the app falls back to the phone's own voice.

## Changing an animal photo

Replace the file in `static/animals/` (same name, e.g. `dog.jpg`). Landscape photos about 480px wide work best.
If you use photos from the internet, check the license and update `CREDITS.md`.

## Put it online (free) with Streamlit Community Cloud

1. Create a GitHub repository and upload **everything** in this folder, including `static/` and `.streamlit/`.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, pick your repo, and set the main file to `app.py`.
4. Click **Deploy**. You get a link you can open on a tablet or phone.

### Phone tips
- Sound starts after the first tap (phones block sound until you touch the screen).
- On iPhone/iPad, if there's no sound, check the volume and the silent switch.
- Add it to the home screen (Share → Add to Home Screen) so it opens like an app.
- Free apps go to sleep when nobody uses them; the first visit after that takes a few seconds to wake up.
