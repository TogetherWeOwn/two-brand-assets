"""Original stereo scores and foley. The race announcer uses eSpeak NG."""

from scipy import signal
from scipy.io import wavfile
from pathlib import Path
import numpy as np, subprocess as sp, sys, os
from math import *
from words import films

D = [12, 22, 9, 16, 8, 19, 13, 26, 6, 11]
sr = 48000
cache = Path("../.cache/V2")


def mix(j):
    rng = np.random.default_rng(j)
    track = np.zeros((sr * D[j - 14], 2))

    def put(at, y, pan=0):
        a = round(at * sr)
        v = track[a : a + len(y)]
        v += np.asarray(y[: len(v)])[:, None] * np.sqrt([1 - pan, 1 + pan])

    def note(
        at,
        f,
        d,
        g=0.15,
        p=0,
        end=None,
        partials=(1, 0.29, 0.12),
        attack=0.007,
        fall=3,
        vib=0,
    ):
        t = np.arange(round(sr * d)) / sr
        phase = (
            2
            * pi
            * np.cumsum(f + ((end or f) - f) * t / d + vib * np.sin(2 * pi * 5.7 * t))
            / sr
        )
        y = sum(a * np.sin((i + 1) * phase) for i, a in enumerate(partials))
        put(
            at,
            g
            * y
            * np.minimum(1, t / attack)
            * np.exp(-fall * t / d)
            * np.minimum(1, (d - t) / 0.032),
            p,
        )

    def rush(at, d, g, lo, hi, p=0):
        t = np.arange(round(sr * d)) / sr
        y = signal.sosfilt(
            signal.butter(3, (lo, hi), btype="bandpass", fs=sr, output="sos"),
            rng.normal(size=len(t)),
        )
        put(at, g * y / np.std(y) * np.sin(pi * t / d) ** 1.5, p)

    def hit(t, f=135, p=0, a=0.32):
        note(t, f, 0.155, a, p, f * 0.32)
        rush(t, 0.063, 0.21 * a, 900, 4500, p)

    def play(t, seq, gap, d, g=0.16, p=0, **kw):
        for i, key in enumerate(seq):
            if key:
                note(t + i * gap, 440 * 2 ** ((key - 69) / 12), d, g, p, **kw)

    def say(at, string, rate=205):
        cmd = ["espeak-ng"]
        if os.getenv("SPEECH"):
            cmd += ["--path=" + os.getenv("SPEECH")]
        cmd += [
            "-v",
            "en-us",
            "-p",
            "67",
            "-s",
            str(rate),
            "-w",
            str(cache / "voice.wav"),
            string,
        ]
        sp.run(cmd, check=True)
        r, y = wavfile.read(cache / "voice.wav")
        put(at, 0.9 * signal.resample(y.astype(float) / 32768, int(len(y) * sr / r)))

    if j == 14:
        play(0.38, [79, 74], 0.57, 1.9, 0.26, partials=(1, 0.09, 0.38, 0.04, 0.23))
        for i in range(4):
            for k in range(3):
                hit(3 + i * 0.19 + k * 0.645, 170 + i * 58, i * 0.45 - 0.69, 0.16)
            note(1.43 + 0.16 * i, 300 + i * 100, 0.17, 0.1, 0.4 * i - 0.7, 750 + i * 46)
        play(2.4, [48, 55, 60, 64, 67, 71, 72, 76, 74], 0.33, 0.44, 0.12)
        for t in (6.1, 6.75):
            hit(t, 122, -0.2)
            rush(t, 0.2, 0.05, 110, 1100)
        rush(8.1, 1.1, 0.035, 200, 2700)
        hit(10, 96, 0, 0.49)
        rush(9.8, 0.89, 0.13, 90, 490)
        note(10.21, 280, 0.81, 0.19, 0.3, 58, vib=15)
        note(11.15, 880, 0.33, 0.13, 0.61, 420, vib=110)
    elif j == 15:
        for i in range(42):
            t = i * 0.435
            for a in (0, 0.135):
                hit(t + a, 109, 0.42 * sin(t), 0.11)
                rush(t + a, 0.075, 0.03, 570, 4600)
            if i % 2 == 0:
                note(t, [98, 123, 110, 82][i // 8 % 4], 0.73, 0.135)
        for i in range(5):
            play(
                0.435 + i * 3.48,
                [67, 71, 74, 76, 0, 74, 71, 0]
                if i % 2 == 0
                else [64, 67, 69, 71, 74, 69, 67, 62],
                0.435,
                1,
                0.12,
                -0.27,
                partials=(1, 0.1, 0.08, 0.23),
            )
        for i in range(13):
            play(7 + i * 0.62, [83, 86], 0.075, 0.14, 0.057, 0.52)
        rush(15.7, 5, 0.075, 160, 1450, -0.55)
        note(16.2, 820, 2, 0.043, 0.6, 415, vib=7)
        play(18.64, [59, 62, 67, 71], 0.29, 1.9, 0.14)
    elif j == 16:
        for i in range(6):
            t = i * 1.4
            note(t, [82, 98, 116, 110, 87, 82][i], 1.29, 0.29)
            rush(t + 0.55, 0.49, 0.023, 3100, 9500, -0.45)
            hit(t, 360, 0.3, 0.11)
        play(
            0.1,
            [
                64,
                67,
                70,
                0,
                71,
                0,
                65,
                0,
                64,
                62,
                0,
                58,
                59,
                0,
                0,
                0,
                64,
                0,
                67,
                70,
                71,
                70,
                64,
            ],
            0.35,
            0.49,
            0.091,
            0.2,
            partials=(1, 0.8, 0.69, 0.36, 0.19, 0.18),
            vib=3,
            fall=1,
            attack=0.06,
        )
        for i in range(19):
            rush(8.39 + rng.random() * 0.32, 0.043, 0.118, 1100, 9700)
    elif j == 17:
        for i in range(15):
            rush(i, 1.9, 0.017 if i < 6 else 0.039, 290, 1820, 0.8 * (-1) ** i)
        say(0.09, "And they're off, they're flying, they're absolutely...", 243)
        rush(2.12, 0.51, 0.076, 450, 2300)
        say(2.84, "Still at the line.", 156)
        say(5.47, "Wait. Watch the feelers!", 184)
        note(7.31, 1360, 0.52, 0.24)
        note(8, 230, 1.25, 0.13, -0.45, 1400, vib=50)
        rush(8, 1.3, 0.04, 1300, 5200)
        say(9.6, "Again, in slow motion.", 160)
        hit(12.54, 190)
        say(13.13, "High five! A draw!", 184)
        play(13, [60, 64, 67, 72], 0.13, 1.24, 0.088, 0.46)
    elif j == 18:
        for i in range(29):
            t = 0.47 + i * 0.245
            p = 0.91 * sin((t - 2) * 0.97)
            rush(t, 0.192, 0.041, 2300, 8800, p)
            rush(t + 0.087, 0.14, 0.059, 425, 1310, p)
        for t in (0.51, 7.36):
            rush(t, 0.44, 0.057, 450, 4100, -0.46)
        play(1, [86, 0, 91, 93, 0, 84, 86], 0.75, 1.6, 0.039, partials=(1, 0.03, 0.13))
    elif j == 19:
        for f in (60, 120, 180):
            note(0.01, f, 18.98, 0.039, fall=0.13, partials=(1,), attack=0.08)
        rush(0.11, 1.29, 0.06, 110, 1080)
        hit(0.18)
        for i in range(8):
            t = 1.8 + 2 * i
            for k in [48, 55, 60, 64]:
                play(
                    t,
                    [k + [0, -3, 2, -5][i % 4]],
                    0,
                    1.92,
                    0.036,
                    -0.1,
                    attack=0.17,
                    fall=0.85,
                )

        def vowel(at, f, d, g, p):
            t = np.arange(round(sr * d)) / sr
            hz = f * (
                1
                - 0.056 * np.exp(-t * 32)
                + 0.015 * np.sin(35 * t) * np.minimum(t * 4, 1)
            )
            phase = 2 * pi * np.cumsum(hz) / sr
            harm = np.arange(1, 21) * f
            a = (
                sum(
                    np.exp(-(((harm - center) / w) ** 2)) * v
                    for center, w, v in [
                        (760, 125, 1),
                        (1170, 161, 0.61),
                        (2740, 285, 0.23),
                    ]
                )
                + f / harm * 0.27
            )
            wave = sum(gain * np.sin(phase * (k + 1)) for k, gain in enumerate(a))
            put(
                at,
                wave * g * np.minimum(1, t / 0.085) * np.minimum(1, (d - t) / 0.065),
                p,
            )

        for i, (l, r) in enumerate(
            [
                (48, 0),
                (52, 0),
                (55, 0),
                (59, 0),
                (0, 67),
                (0, 71),
                (0, 72),
                (0, 76),
                (52, 72),
                (55, 71),
                (53, 69),
                (50, 67),
                (55, 74),
                (57, 76),
            ]
        ):
            for key, p in [(l, -0.42), (r, 0.42)]:
                if key:
                    vowel(
                        1.8 + i,
                        440 * 2 ** ((key - 69) / 12),
                        0.98 if i < 13 else 1.28,
                        0.136,
                        p,
                    )
        for f, p in [(196, -0.42), (784, 0.42)]:
            vowel(16.79, f, 0.36, 0.2, p)
        rush(13.4, 0.51, 0.048, 1100, 4210)
        rush(14, 1.18, 0.042, 670, 2770)
        hit(17.12, 102, 0, 0.55)
    elif j == 20:
        for i, t in enumerate(
            [0.09, 0.92, 1.84, 2.77, 3.68, 6.33, 6.71, 7.1, 7.95, 12, 12.19, 12.38]
        ):
            hit(t, 109 + i % 3 * 61, (-1) ** i * 0.42)
            rush(t, 0.21, 0.091, 600, 4300)
        for i in range(8):
            rush(4.09 + i * 0.22, 0.19, 0.08, 1800, 6800)
        rush(8.07, 1.94, 0.075, 2100, 8100, 0.66)
        rush(10, 2.1, 0.09, 300, 2850)
        note(10.1, 970, 1.89, 0.116, 0, 201, vib=28, fall=0.7)
    elif j == 21:
        for i in range(9):
            rush(i * 2, 3.95, 0.056, 86, 850, 0.55 * (-1) ** i)
        for i in range(35):
            rush(i * 0.43, 0.33, 0.035, 436, 3359, 0.8 * sin(i * 0.36))
        for i in range(4):
            t = 0.59 + i * 4
            play(
                t,
                [62, 66, 69, 74, 73, 71, 69, 66],
                0.5,
                0.87,
                0.088,
                0.32,
                attack=0.08,
                fall=1,
            )
            play(t, [38, 0, 45, 38, 42, 0, 45, 49], 0.5, 1.15, 0.14, -0.27)
            for k in range(4):
                hit(t + k, 112, 0, 0.11)
        for t in (2, 7, 13, 15, 21, 21.32):
            note(t, 1264, 0.21, 0.07, 0.63, 1980)
        rush(18.64, 0.81, 0.1, 960, 7812)
        hit(19.51)
        rush(20.3, 1.51, 0.1, 210, 1710)
        play(21.3, [50, 57, 62, 66, 69, 74], 0.21, 3.4, 0.13, fall=2)
    elif j == 22:
        for i in range(8):
            hit(0.23 + i * 0.25, 160, (-1) ** i * 0.4)
            note(0.24 + i * 0.25, 1072, 0.117, 0.091, -0.32, 520, vib=42)
        for i in range(15):
            t = 3.03 + 0.19635 * i
            hit(t, 940 + i % 3 * 212, (-1) ** i * 0.4)
            note(t, 1860, 0.064, 0.125, 0.31, 1240)
        note(4.24, 620, 0.55, 0.073, -0.62, 1360, vib=46)
    else:
        for t in (9.51, 9.78):
            note(
                t,
                154,
                0.178,
                0.36,
                partials=(1, 0.26, 0.12, 0.17),
                fall=0.5,
                attack=0.02,
            )
    for delay, amp in (
        [(0.117, 0.23), (0.229, 0.18), (0.356, 0.13)] if j == 19 else [(0.048, 0.1)]
    ):
        d = int(sr * delay)
        track[d:] += amp * track[:-d, ::-1]
    if j == 19:
        track[int(17.28 * sr) :] *= 0.45
    track = np.tanh(track * 1.54)
    track *= 0.86 / abs(track).max()
    track[-1200:] *= np.linspace(1, 0, 1200)[:, None]
    wavfile.write(cache / f"{j}.wav", sr, (track * 32767).astype("int16"))


def finish(j):
    mix(j)
    args = ["ffmpeg", "-loglevel", "error", "-y"]
    if j in [14, 19, 21]:
        args += ["-framerate", "12", "-i", str(cache / str(j) / "%04d.png")]
    else:
        args += ["-i", str(cache / f"{j}.mp4")]
    sp.run(
        args
        + [
            "-i",
            str(cache / f"{j}.wav"),
            *(["-vf", "hqdn3d=3:2:4:3"] if j == 21 else []),
            "-r",
            "24",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "8",
            "-preset",
            "fast",
            "-crf",
            "21" if j == 21 else "19",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=" + films[j - 14][0],
            f"film/F{j}.mp4",
        ],
        check=True,
    )
    print(j, flush=True)


if __name__ == "__main__":
    for j in map(int, sys.argv[1:]) if sys.argv[1:] else range(14, 24):
        finish(j)
