"""Two Southbank Place. Surveyed roof and inset plant floor."""
from place import build


def offices(m):
    m.office([(24, -24), (-37, -5), (-25, 26), (39, 4)], 71.5, 17, range(4), "dark")
    m.office([(21, -20), (-31, -3), (-23, 21), (32, 2)], 79.5, 2, range(4), "metal")


build(__file__, offices)
