"""Record a natural-sounding voice clip for every sentence in the game.

Uses Microsoft's free neural voices through the `edge-tts` package.
Run this once on your computer (it needs internet), then commit the
static/voice folder so the deployed app can play the clips:

    pip install edge-tts
    python make_voice.py            # only records clips that are missing
    python make_voice.py --redo     # re-record everything (e.g. after changing VOICE)

Other friendly voices to try: en-US-EmmaNeural (cheerful), en-US-JennyNeural
(warm), en-US-AnaNeural (a child's voice).
"""

import asyncio
import sys
from pathlib import Path

import edge_tts

from content import all_phrases, clip_name

VOICE = "en-US-AvaNeural"   # warm, caring, friendly
RATE = "-12%"               # a little slower for little ears
PITCH = "+4Hz"              # a touch brighter
OUT = Path(__file__).parent / "static" / "voice"


async def record(text, sem):
    path = OUT / clip_name(text)
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(str(path))
                return
            except Exception as e:  # network hiccup - try again
                if attempt == 2:
                    print(f"  failed: {text!r} ({e})")
                await asyncio.sleep(1 + attempt)


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    redo = "--redo" in sys.argv
    phrases = all_phrases()
    todo = [t for t in phrases if redo or not (OUT / clip_name(t)).exists()]
    print(f"{len(phrases)} sentences, recording {len(todo)} with {VOICE}...")
    sem = asyncio.Semaphore(6)
    await asyncio.gather(*(record(t, sem) for t in todo))

    # remove clips for sentences the game no longer uses
    keep = {clip_name(t) for t in phrases}
    for f in OUT.glob("*.mp3"):
        if f.name not in keep:
            f.unlink()
    print("done:", len(list(OUT.glob("*.mp3"))), "clips in", OUT)


if __name__ == "__main__":
    asyncio.run(main())
