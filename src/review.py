"""Decode the individual cuts, add title slugs and build a frame-accurate chapter reel."""

from PIL import Image, ImageFont, ImageDraw
from reel import cv, np, subprocess, Path, json, check
from looks import names
from scipy.io.wavfile import write

titles = ["Relay", "Fold", "Perihelion"] + names
root = Path("/usr/share/fonts/truetype/dejavu")


def font(px, bold=False):
    return ImageFont.truetype(
        str(root / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), px
    )


def slug(i, title):
    label = Image.new("RGB", (275, 48), (12, 12, 16))
    d = ImageDraw.Draw(label)
    d.rectangle((0, 0, 3, 48), fill="#FF0E52")
    d.text((19, 24), f"{i + 1:02}", font=font(18, True), anchor="lm", fill="#FF9C36")
    d.text((66, 23), title, font=font(20, True), anchor="lm", fill="#F7F7F7")
    return np.array(label)[:, :, ::-1].copy()


def reel():
    reel = Path("../TWO-13.mp4")
    meta = ";FFMETADATA1\ntitle=TWO Gaming LLC • 13 motion studies\n"
    audio = []
    reports = []
    for i, n in enumerate(titles):
        path = Path("motion", n + ".mp4")
        reports.append(check(path, 180)[0])
        print(reports[-1], flush=True)
        meta += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={7500 * i}\nEND={7500 * (i + 1)}\ntitle={i + 1:02}  {n}\n"
        pcm = np.frombuffer(
            subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "s16le", "-"]
            ),
            np.int16,
        ).reshape((-1, 2))
        assert len(pcm) >= 360000
        audio.append(pcm[:360000])
    Path(".cache/chapters.txt").write_text(meta)
    write(".cache/reel.wav", 48000, np.concatenate(audio))
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "1280x720",
        "-r",
        "24",
        "-i",
        "-",
        "-i",
        ".cache/reel.wav",
        "-i",
        ".cache/chapters.txt",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-map_metadata",
        "2",
        "-map_chapters",
        "2",
        "-c:v",
        "libx264",
        "-threads",
        "14",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "fast",
        "-crf",
        "16",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-movflags",
        "+faststart",
        str(reel),
    ]
    sheet = []
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff:
        for i, n in enumerate(titles):
            cap = cv.VideoCapture(f"motion/{n}.mp4")
            tag = slug(i, n)
            strip = []
            for j in range(180):
                success, im = cap.read()
                assert success
                if j in [7, 32, 43, 54, 69, 86, 104, 151]:
                    strip.append(cv.resize(im, (208, 117), interpolation=cv.INTER_AREA))
                im[649:697, 25:300] = tag
                ff.stdin.write(im.tobytes())
            sheet.append(np.hstack(strip))
            cap.release()
    assert ff.returncode == 0
    cv.imwrite("proof/All-motion.jpg", np.vstack(sheet), [1, 95])
    reports.append(check(reel, 2340)[0])
    chapters = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_chapters", str(reel)]
        )
    )["chapters"]
    assert len(chapters) == 13
    cap = cv.VideoCapture(str(reel))
    for i, (label, n) in enumerate(zip(chapters, titles)):
        assert (
            label["tags"]["title"].endswith(n) and float(label["start_time"]) == i * 7.5
        )
        cap.set(cv.CAP_PROP_POS_FRAMES, 180 * i + 7)
        ok, im = cap.read()
        assert (
            ok and np.mean(np.abs(im[649:697, 25:300].astype(float) - slug(i, n))) < 7
        )
        ref = sheet[i][:, :208]
        got = cv.resize(im, (208, 117), interpolation=cv.INTER_AREA)
        assert np.mean(np.abs(got[:102].astype(float) - ref[:102])) < 4
    cap.release()
    reports.append("13 chapter starts, labels and opening samples verified")
    Path("proof/all-video.txt").write_text("\n".join(reports) + "\n")
    print(reports[-2:])


if __name__ == "__main__":
    reel()
