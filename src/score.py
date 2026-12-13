"""Synthesized stereo score, 24 frames per second, 48 kHz. No external samples."""

import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from sound import T, SR


def design(k, name):
    rng = np.random.default_rng(952 + k)
    song = np.zeros((len(T), 2))
    root = [73.416, 110, 55, 98, 164.814, 65.406, 92.499, 82.407, 130.812, 61.735][k]

    def mix(f, s, pan):
        a = round((f - 1) * 2000)
        n = min(len(s), len(T) - a)
        song[a : a + n] += s[:n, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])

    def note(f, hz, vol=0.3, decay=0.5, pan=0, bend=0, attack=0.004, metal=0):
        t = T[: int(7 * SR * decay)]
        a = 2 * np.pi * hz
        phase = a * (t + bend * 0.08 * (1 - np.exp(-t / 0.08))) + metal * np.sin(
            a * 2.013 * t
        ) * np.exp(-t / decay * 2)
        mix(
            f, vol * np.sin(phase) * np.exp(-t / decay) * (1 - np.exp(-t / attack)), pan
        )

    def air(f, d, lo, hi, v, pan=0, power=1):
        t = T[: round(d * SR)] / d
        noise = signal.sosfilt(
            signal.butter(2, [lo, hi], fs=SR, btype="band", output="sos"),
            rng.normal(size=len(t)),
        )
        mix(f, v * np.sin(np.pi * t**power) ** 2 * noise / noise.std(), pan)

    def strike(f, gain=1):
        note(f, root, 0.55 * gain, 0.29, bend=2.15)
        air(f, 0.19, 80, 900, 0.18 * gain, 0, 0.26)
        air(f, 0.054, 1900, 7700, 0.08 * gain, 0.15, 0.37)

    def sweep(f, d, lo, hi, pan, level):
        t = T[: round(d * SR)]
        mix(
            f,
            signal.chirp(t, lo, d, hi, method="logarithmic")
            * np.sin(np.pi * t / d) ** 2
            * level,
            pan,
        )

    if k == 0:
        air(1, 3.8, 100, 620, 0.17)
        for i in range(72):
            f = rng.uniform(3, 78)
            air(f, 0.06, 3100, 8400, rng.uniform(0.012, 0.06), rng.uniform(-1, 1), 0.3)
        for f in [17, 40, 58]:
            strike(f)
            for ratio in [4.1, 7.3, 11.02]:
                note(f, root * ratio, 0.12, 0.43, metal=1.5)
        air(57, 1.9, 2200, 7100, 0.07, 0, 0.38)
    elif k == 1:
        for i in range(27):
            f = 1 + i * 3 - 0.034 * i * i
            note(
                f,
                root * [2, 3, 6, 9, 12][i % 5],
                0.15,
                0.048,
                (-1) ** i * 0.5,
                metal=0.8,
            )
            if not i % 4:
                note(f, 55, 0.37, 0.09, bend=1)
        for f in [43, 45, 47, 49, 51, 60]:
            strike(f, 0.44)
    elif k == 2:
        for j in range(5):
            sweep(1, 1.89, 74 * 2**j, 19 * 2**j, (-1) ** j * 0.48, 0.18 / (1 + j * 0.2))
        air(1, 1.96, 100, 3000, 0.16, 0.12, 3)
        strike(49, 1.52)
        air(49, 1.69, 60, 780, 0.14, 0, 0.25)
        for f in [50, 52, 54]:
            note(f, root * (f - 49), 0.25, 1.3, bend=-0.61)
    elif k == 3:
        for i in range(13):
            note(
                1 + i * 5,
                root * [1, 1.5, 2, 3, 4, 6, 8, 6, 4, 3, 2, 1.5, 1][i],
                0.31,
                0.45,
                0.7 * np.sin(i * 1.1),
                metal=1.35,
            )
    elif k == 4:
        for j in range(54):
            note(
                rng.uniform(1, 61),
                root
                * rng.choice([2, 4, 6, 8, 9, 12, 16, 24])
                * rng.uniform(0.995, 1.005),
                0.052,
                0.42,
                rng.uniform(-0.88, 0.88),
                metal=0.42,
            )
        for f in [35, 41, 44, 52]:
            air(f, 0.27, 1300, 9500, 0.15, 0.38, 0.28)
            note(f, root / 2, 0.27, 0.15, bend=2.6)
    elif k == 5:
        for j, f in enumerate([8, 15, 23, 28, 33, 41, 44, 47, 50, 53, 56]):
            pan = (-1) ** j * 0.56
            air(f - 3, 0.17, 500, 3100, 0.095, pan, 1.75)
            note(f, 132, 0.34, 0.08, pan, 1.2, metal=2.9)
            strike(f, 0.68)
        sweep(55, 0.51, 980, 161, -0.37, 0.063)
    elif k == 6:
        for j, f in enumerate([1, 18, 26, 34, 44, 53]):
            pan = (-1) ** j * 0.69
            sweep(f, 0.58, 890, 69, pan, 0.14)
            air(f, 0.59, 150, 3600, 0.16, -pan)
            note(f + 6, root, 0.32, 0.21, bend=1)
    elif k == 7:
        air(1, 5.6, 60, 510, 0.095)
        for i in range(41):
            f = rng.uniform(1, 95)
            note(
                f,
                rng.uniform(320, 1350),
                rng.uniform(0.036, 0.103),
                0.062,
                rng.uniform(-1, 1),
                -0.7,
            )
        for i in range(4):
            note(
                1 + i * 12,
                root * [1, 1.5, 3, 4][i],
                0.24,
                1.28,
                (-1) ** i * 0.4,
                -0.17,
                0.23,
            )
    elif k == 8:
        for j in range(36):
            f = 2 + 1.6 * j
            hz = root * [1, 2, 3, 4, 6, 8, 12, 16][(j // 2 + j % 3) % 8]
            for m in [1, 3, 5]:
                note(f, hz * m, 0.135 / m, 0.053, 0.61 * np.sin(j), attack=0.002)
            if j % 4 == 0:
                note(f, root / 2, 0.28, 0.14, bend=0.44)
    else:
        for r in [0.75, 1, 1.5, 2, 3, 4.01]:
            note(1, root * r, 0.24, 1.5, r / 4 - 0.5, attack=0.38)
            note(45, root * r, 0.25, 1.9, 0.5 - r / 4, attack=0.2)
        air(27, 1.43, 170, 4900, 0.07)
        strike(50, 0.72)
    # Three linked accents and the resolution, orchestrated for each shot.
    chord = [
        [1, 1.5, 2, 3, 4],
        [1, 2, 3, 4, 6],
        [1, 1.5, 2, 2.25, 3],
        [1, 1.25, 1.5, 2, 3],
        [0.5, 1, 1.5, 2, 4],
        [1, 1.5, 2, 3, 4],
        [1, 2, 3, 4, 5],
        [1, 1.5, 2, 2.5, 3],
        [0.5, 1, 2, 3, 4],
        [1, 1.5, 2, 3, 4.5],
    ][k]
    decay = [0.41, 0.14, 0.95, 0.52, 0.86, 0.19, 0.28, 0.84, 0.13, 1.1][k]
    for j, f in enumerate([70, 87, 105]):
        ratio = chord[[2, 3, 4][j]]
        note(
            f,
            root * ratio,
            0.32,
            decay,
            0.32 * (j - 1),
            metal=[1.6, 0.8, 0.1, 0.78, 0.62, 2.2, 0.6, 0.35, 1.1, 0.07][k],
        )
        note(f, root * chord[0], 0.26, 0.34, bend=0.24)
        if k in [0, 5]:
            strike(f, 0.48)
        if k in [1, 8]:
            for i in range(3):
                note(
                    f + i * 2, root * ratio * 2 ** (i - 1), 0.13, 0.061, 0.4 * (-1) ** i
                )
        if k in [2, 6, 9]:
            air(f - 6, 0.37, 160, 1300, 0.059, 0, 1.7)
    for j, r in enumerate(chord):
        note(
            117 + j * [2, 4, 1, 3, 4, 2, 2, 3, 4, 1][k],
            root * r,
            0.32 / (1 + 0.24 * r),
            0.95,
            (-1) ** j * 0.43,
            attack=0.02 + 0.17 * decay,
            metal=0.28,
        )
    if k in [0, 2, 5, 6, 9]:
        strike(129, 0.58)
    dry = song.copy()
    for i in range(28):
        d = int(SR * rng.uniform(0.034, 0.65))
        song[d:] += dry[:-d, ::-1] * 0.08 * np.exp(-d / SR * 2.3)
    song *= np.minimum(1, (7.5 - T[:, None]) / 0.57)
    song = np.tanh(song * 0.165 / np.std(song))
    song *= 0.76 / np.max(abs(song))
    write(".cache/" + name + ".wav", SR, (song * 32767).astype(np.int16))


if __name__ == "__main__":
    from series import NAMES

    for k, n in enumerate(NAMES):
        design(k, n)
