"""Letters of flat strokes, one quad for each. They stay legible when small and need few triangles."""
import unicodedata
from block import *


def sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    strokes, at = [], 0
    for c in unicodedata.normalize("NFKD", word.upper()):
        if c not in letters.GLYPHS:
            at += .45 if c == " " else 0
            continue
        width, *parts = letters.GLYPHS[c]
        strokes += [[(x + at, y) for x, y in s.LineString(q).simplify(.07).coords] for q in parts]
        at += width + .3
    size = min((h1 - h0) / (1 + thick), (x1 - x0) / (at - .3 + thick))
    ox, oy = (x0 + x1) / 2 - (at - .3) * size / 2, (h0 + h1) / 2 - size / 2
    for q in strokes:
        for a, b in zip(q, q[1:]):
            a, b = np.array(a) * size + (ox, oy), np.array(b) * size + (ox, oy)
            u = (b - a) / np.linalg.norm(b - a) * thick * size / 2
            n = np.array([-u[1], u[0]])
            h.f.relief(name, s.Polygon([a - u - n, b + u - n, b + u + n, a - u + n]), d + .015, d + .015, "none")
