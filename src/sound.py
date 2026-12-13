"""Original stereo score and effects. No sample files or plugins required."""

import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from pathlib import Path

SR = 48000
T = np.arange(SR * 15 // 2) / SR


def score(k, name):
    rng = np.random.default_rng(108 + k)
    out = np.zeros((len(T), 2))

    def add(f, v, pan=0):
        s = int((f - 1) * SR / 24)
        L = min(len(v), len(T) - s)
        out[s : s + L] += v[:L, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])

    def tone(f, hz, level, decay, pan=0, bend=0, attack=0.005):
        t = T[: int(min(7.5, decay * 8) * SR)]
        wave = np.sin(2 * np.pi * hz * (t + 0.044 * bend * (1 - np.exp(-t / 0.044))))
        add(f, level * wave * (1 - np.exp(-t / attack)) * np.exp(-t / decay), pan)

    def air(f, duration, lo, hi, level, pan=0, shape=1):
        t = T[: round(SR * duration)] / duration
        noise = signal.sosfilt(
            signal.butter(3, [lo, hi], fs=SR, btype="band", output="sos"),
            rng.normal(size=len(t)),
        )
        env = np.sin(np.pi * t**shape) ** 2
        add(f, level * noise / np.std(noise) * env, pan)

    def bell(f, hz, pan, level=1):
        for ratio, amp in [
            (1, 0.31),
            (2.005, 0.098),
            (3.007 if k != 1 else 4.12, 0.038),
            (5.4, 0.011),
        ]:
            tone(
                f,
                hz * ratio,
                level * amp,
                [0.43, 0.22, 0.85][k] / ratio**0.55,
                pan,
                0.009,
            )
        air(f, 0.05, 1100, 6000, 0.025, pan, 0.35)

    root = [110, 146.832, 82.407][k]
    if k == 0:
        tone(1, 55, 0.27, 1.4, attack=0.24)
        for i in range(10):
            f = 2 + 4 * i - 0.14 * i * i
            air(f, 0.036, 2900, 7600, 0.023 + i * 0.002, (-1) ** i * 0.4, 0.39)
            tone(f, 880 + i * 26, 0.062, 0.025, 0.18, 0.1)
        air(16, 0.64, 230, 2700, 0.085, shape=2)
        for f in [31, 40, 56, 63]:
            tone(f, 63, 0.56, 0.165, bend=2.1)
            air(f, 0.09, 120, 1600, 0.13, shape=0.28)
        air(37, 0.84, 210, 2100, 0.081, -0.36)
    if k == 1:
        bell(1, root * 2, 0.15)
        for i, f in enumerate([20, 29, 34, 39, 49, 54, 59, 64]):
            pan = [-0.6, 0.6, 0][i % 3]
            air(f - 0.8, 0.17, 880, 7300, 0.055, pan, 0.6)
            tone(f, root * (1.5 + i % 3), 0.28, 0.074, pan, 0.21)
            tone(f, root, 0.24, 0.086, pan, -0.18)
    if k == 2:
        for i, r in enumerate([0.5, 1, 1.5, 2.01]):
            tone(1, root * r, 0.18, 2, (-1) ** i * 0.45, attack=0.43)
        air(1, 1.91, 80, 1700, 0.12, shape=2.8)
        air(26, 0.85, 1200, 8200, 0.043, shape=2)
        tone(47, 43, 0.9, 0.72, bend=3.5)
        air(47, 1.5, 56, 480, 0.18, shape=0.24)
        air(47, 1.7, 3400, 9900, 0.046, shape=0.3)
        for i in range(18):
            bell(
                48 + rng.uniform(0, 16),
                root * rng.choice([6, 8, 9, 12, 16, 24]),
                rng.uniform(-1, 1),
                0.115,
            )
    for f, ratio, pan in [(70, 3, -0.24), (87, 4, 0.24), (105, 4.5, 0)]:
        bell(f, root * ratio, pan)
        tone(f, root * ratio * 0.25, 0.22, 0.35, pan)
        air(f - 5, 0.24, 380, 2400, 0.035, pan, 1.7)
    for j in range(8):
        air(110 + 1.6 * j, 0.044, 880, 3500, 0.015, -0.7 + j * 0.2)
    for j, r in enumerate([0.5, 1, 1.5, 2, 2.5, 3, 4, 6]):
        tone(
            122 + j * 1.72,
            root * r,
            0.34 / (1 + r * 0.22),
            0.92,
            (-1) ** j * 0.45,
            attack=0.075,
        )
    bell(138, root * 4, 0.2, 0.77)
    dry = out.copy()
    for i in range(25):
        d = int(SR * rng.uniform(0.028, 0.68))
        out[d:] += dry[:-d, ::-1] * (0.082 * np.exp(-d / SR * 3))
    out *= np.minimum(1, (7.5 - T[:, None]) / 0.52)
    out = np.tanh(out * 1.7)
    out *= 0.77 / abs(out).max()
    write(".cache/" + name + ".wav", SR, (32767 * out).astype(np.int16))


if __name__ == "__main__":
    Path(".cache").mkdir(exist_ok=True)
    for k, n in enumerate(["Relay", "Fold", "Perihelion"]):
        score(k, n)
