"""Decode the complete review cuts and assemble the private viewing copy."""

import json, subprocess
from pathlib import Path
import cv2 as cv, numpy as np

cv.setNumThreads(1)


def check(path, count):
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )
    v, a = [s for s in info["streams"] if s["codec_type"] in ("video", "audio")]
    assert v["width"] == 1280 and v["height"] == 720 and v["r_frame_rate"] == "24/1"
    assert a["channels"] == 2 and a["sample_rate"] == "48000"
    audio = np.frombuffer(
        subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "f32le", "-"]
        ),
        np.float32,
    )
    assert abs(len(audio) / 96000 - count / 24) < 0.04 and 0.2 < abs(audio).max() < 1
    cap = cv.VideoCapture(str(path))
    n = 0
    shots = []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        n += 1
        assert im.std() > 5
        if n in [1, 48, 70, 87, 105, 155]:
            shots.append(cv.resize(im, (384, 216), interpolation=cv.INTER_AREA))
    cap.release()
    assert n == count
    return (
        f"{path.name}  {n} decoded frames  {n / 24} s  stereo 48 kHz  peak {abs(audio).max():.3f}",
        shots,
    )


if __name__ == "__main__":
    movies = [Path("motion", n + ".mp4") for n in ("Relay", "Fold", "Perihelion")]
    reel = Path("../TWO-Review.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for path in movies:
        cmd += ["-i", str(path)]
    subprocess.run(
        cmd
        + [
            "-filter_complex",
            "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]",
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "15",
            "-threads",
            "8",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            str(reel),
        ],
        check=True,
    )
    rows, shots = zip(*[check(path, 180) for path in movies])
    Path("proof/video.txt").write_text("\n".join([*rows, check(reel, 540)[0]]) + "\n")
    cv.imwrite(
        "proof/Sequence.jpg", np.hstack([np.vstack(col) for col in shots]), [1, 95]
    )
