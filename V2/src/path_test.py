"""Measure reachable ball centers against a horizontal cut through the actual print."""

import trimesh, cv2, numpy as np
from collections import deque
from PIL import Image, ImageDraw
from scipy import ndimage

item = trimesh.load("object/both/Labyrinth.stl")
loops = item.section([0, 0, 1], [0, 0, 7]).discrete
scale = 5
mask = np.zeros((800, 800), np.uint8)
cv2.fillPoly(
    mask, [np.rint(p[:, :2] * scale + 400).astype(np.int32) for p in loops], 255
)
dist = ndimage.distance_transform_edt(mask == 0) / scale
valid = dist > 4.35
end = (400, 400)
start = (400, 695)
prev = {start: None}
seq = deque([start])
while seq:
    y, x = seq.popleft()
    if (y, x) == end:
        break
    for i, j in [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]:
        if 0 <= i < 800 and 0 <= j < 800 and valid[i, j] and (i, j) not in prev:
            prev[i, j] = (y, x)
            seq.append((i, j))
assert end in prev and valid[start]
p = end
route = []
while p is not None:
    route.append(p[::-1])
    p = prev[p]
print(
    len(loops),
    "perimeters, 8 mm ball, 0.35 mm extra radial clearance, 0.2 mm grid. Start at X +59 mm, Y 0. Center reachable.",
)
view = Image.fromarray(
    np.where(mask[:, :, None] > 0, [26, 45, 68], [250, 235, 213]).astype("uint8")
)
d = ImageDraw.Draw(view)
d.line(route, fill="#d3482d", width=7)
for x, y in [start[::-1], end]:
    d.ellipse((x - 19, y - 19, x + 19, y + 19), fill="#e15132")
view.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save("proof/route.png")
