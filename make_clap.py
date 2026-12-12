"""Make the clapping sound played after a right answer (static/sfx/clap.mp3).

It's synthesized (no recording needed): a few people clapping for about a second.

    pip install numpy scipy lameenc
    python make_clap.py
"""

from pathlib import Path

import lameenc
import numpy as np
from scipy.signal import butter, sosfilt

RATE = 44100
OUT = Path(__file__).parent / "static" / "sfx" / "clap.mp3"


def one_clap(rng, brightness):
    """A single hand clap: a short burst of filtered noise with a few quick echoes."""
    n = int(0.09 * RATE)
    t = np.arange(n) / RATE
    noise = rng.standard_normal(n)
    sos = butter(2, [700 * brightness, 3200 * brightness], btype="band", fs=RATE, output="sos")
    burst = sosfilt(sos, noise)
    env = np.zeros(n)
    for delay, amp in [(0.0, 1.0), (0.006, 0.55), (0.012, 0.3)]:  # hands meet in quick bursts
        d = t - delay
        env += np.where(d >= 0, amp * np.exp(-np.clip(d, 0, None) / 0.012), 0)
    return burst * env


def main():
    rng = np.random.default_rng(7)
    length = 1.6
    track = np.zeros(int(length * RATE))
    # four clappers, each clapping steadily, slightly out of sync
    for person in range(4):
        tempo = rng.uniform(0.17, 0.22)
        start = rng.uniform(0.0, 0.08)
        brightness = rng.uniform(0.85, 1.2)
        loud = rng.uniform(0.6, 1.0)
        t = start
        while t < length - 0.12:
            clap = one_clap(rng, brightness) * loud * rng.uniform(0.8, 1.0)
            i = int(t * RATE)
            track[i:i + len(clap)] += clap[: len(track) - i]
            t += tempo * rng.uniform(0.93, 1.07)
    # gentle fade out, normalize
    fade = np.ones_like(track)
    fl = int(0.45 * RATE)
    fade[-fl:] = np.linspace(1, 0, fl) ** 2
    track *= fade
    track = track / np.max(np.abs(track)) * 0.85
    pcm = (track * 32767).astype(np.int16)

    enc = lameenc.Encoder()
    enc.set_bit_rate(96)
    enc.set_in_sample_rate(RATE)
    enc.set_channels(1)
    enc.set_quality(2)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(enc.encode(pcm.tobytes()) + enc.flush())
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
