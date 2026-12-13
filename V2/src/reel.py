from mix import *
from PIL import Image, ImageDraw, ImageFont
import cv2
from scipy.io import wavfile

cv2.setNumThreads(1)


def font(size, f="sans"):
    return ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVu"
        + {"sans": "Sans-Bold", "serif": "Serif-Bold", "mono": "SansMono"}[f]
        + ".ttf",
        size,
    )


def still(j):
    v = cv2.VideoCapture(f"film/F{j}.mp4")
    v.set(1, int([6.7, 10, 6.12, 7.36, 0, 2.1, 11, 2, 4.76, 10][j - 14] * 24))
    ok, pic = v.read()
    assert ok
    v.release()
    return Image.fromarray(pic[:, :, ::-1])


def card(j):
    title, kind, *_ = films[j - 14]
    kind = kind.split("  /")[0].upper()
    c = [
        "#ffad77",
        "#eab562",
        "#efe5cb",
        "#7adca2",
        "#ddc19d",
        "#ffc84d",
        "#98dfd1",
        "#7dbcfa",
        "#9082f1",
        "#b1e6ce",
    ][j - 14]
    im = Image.new("RGB", (1280, 720), c)
    dr = ImageDraw.Draw(im)
    k = "#151724"

    def tx(x, y, word, size, f="sans"):
        dr.text((x, y), word, font=font(size, f), fill=k, anchor="lm")

    tx(71, 79, "TOGETHER WE OWN     /     SHORTS     +     VOL. 02", 22, "mono")
    dr.line((71, 135, 1206, 135), k, 3)
    dr.line((71, 581, 1206, 581), k, 3)
    tx(66, 316, title, min(107, int(1760 / len(title))), "serif")
    tx(74, 462, kind, 30, "mono")
    tx(73, 639, "F" + str(j), 36)
    tx(1094, 639, "%02d SEC" % D[j - 14], 25, "mono")
    return np.ascontiguousarray(np.array(im)[:, :, ::-1])


def make():
    meta = ";FFMETADATA1\ntitle=Save me a seat  /  TWO 02\n"
    start = 0
    audio = []
    cards = []
    for j, d in enumerate(D, 14):
        c = card(j)
        cards.append(c)
        title = films[j - 14][0]
        meta += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={start}\nEND={start + 1500 + 1000 * d}\ntitle=F{j}  {title}\n"
        print(j, title, start / 1000, flush=True)
        start += 1500 + 1000 * d
        rate, y = wavfile.read(cache / f"{j}.wav")
        assert rate == sr and len(y) == d * sr
        audio.extend([np.zeros((72000, 2), dtype=np.int16), y])
    (cache / "cuts.txt").write_text(meta)
    wavfile.write(cache / "full.wav", sr, np.concatenate(audio))
    p = sp.Popen(
        [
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
            str(cache / "full.wav"),
            "-i",
            str(cache / "cuts.txt"),
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-threads",
            "12",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "21",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "proof/Seat.mp4",
        ],
        stdin=sp.PIPE,
    )
    for j, d in enumerate(D, 14):
        for f in range(36):
            p.stdin.write(cards[j - 14])
        v = cv2.VideoCapture(f"film/F{j}.mp4")
        for f in range(d * 24):
            ok, x = v.read()
            assert ok, (j, f)
            if j == 23:
                a = np.full((720, 1280, 3), (20, 13, 13), np.uint8)
                a[:, 437:842] = cv2.resize(x, (405, 720), interpolation=cv2.INTER_AREA)
                x = a
            p.stdin.write(x)
        assert not v.read()[0]
        v.release()
    p.stdin.close()
    assert p.wait() == 0


if __name__ == "__main__":
    make()
