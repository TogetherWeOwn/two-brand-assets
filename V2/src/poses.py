"""Export a reusable vector pose from each ink scene without the noise layer."""

import ink
import cairocffi as c

for j, t, fn in [
    (15, 10, ink.rail),
    (16, 6.45, ink.noir),
    (17, 7.43, ink.sports),
    (18, 0, ink.moth),
    (20, 12.9, ink.chalk),
    (22, 4.76, ink.dance),
    (23, 10, ink.chat),
]:
    w, h = (720, 1280) if j == 23 else (1280, 720)
    s = c.SVGSurface(f"film/F{j}.svg", w, h)
    q = ink.q = c.Context(s)
    q.set_line_cap(c.LINE_CAP_ROUND)
    q.set_line_join(c.LINE_JOIN_ROUND)
    fn(t)
    s.finish()
