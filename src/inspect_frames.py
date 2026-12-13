"""Find clipping in the actual Cycles plates and compare the hold with SVG."""

import cv2 as cv, numpy as np, sys

cv.setNumThreads(1)
for name in sys.argv[1:]:
    hits = []
    for f in range(1, 142):
        im = cv.imread(f".cache/{name}/{f:04d}.png", -1)
        assert im.shape == (720, 1280, 4)
        mask = im[:, :, 3] > 127
        if (
            not mask.any()
            or mask[0].any()
            or mask[-1].any()
            or mask[:, 0].any()
            or mask[:, -1].any()
        ):
            hits.append(f)
    style = "ink" if name == "Fold" else "night"
    ref = cv.imread("merch/Logo-" + style + ".png", -1)

    def crop(a):
        x, y, w, h = cv.boundingRect((a[:, :, 3] > 127).astype("uint8"))
        return a[y : y + h, x : x + w]

    out = crop(im)
    ref = cv.resize(crop(ref), out.shape[:2][::-1], interpolation=cv.INTER_AREA)
    u = ref[:, :, 3] > 127
    v = out[:, :, 3] > 127
    iou = (u & v).sum() / (u | v).sum()
    core = cv.erode((u & v).astype("uint8"), np.ones((7, 7), np.uint8)) > 0
    diff = np.abs(ref[core, :3].astype(float) - out[core, :3].astype(float))
    print(
        name,
        "blank or clipped frames",
        hits,
        "mask IoU",
        round(iou, 5),
        "mean RGB error",
        round(diff.mean(), 3),
        "of 255",
        flush=True,
    )
    assert not hits and iou > 0.97 and diff.mean() < 2
