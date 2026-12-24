"""North approach, west and east edges, station and road level in metres."""

from bridge import save
from suspension import gate, span


def build(m, far):
    # The end walls run on past the edge of the deck to meet the generated ones.
    span(m, 1, [(-9.46, 9.29, 51.44, 12.98), (-9.45, 9.30, 53.41, 12.95),
                (-9, 9.78, 133.5, 11.71), (-8.77, 9.42, 156, 11.4),
                (-8.66, 9.41, 161.17, 11.32), (-7.64, 8.17, 164.88, 11.26)],
         14.82, [[(-8.66, 161.05), (-8.83, 162.14), (-9.16, 162.74), (-9.55, 163.22), (-9.65, 163.59),
                  (-9.72, 164.41), (-9.8, 165.5)],
                 [(9.41, 161.05), (9.41, 162.36), (9.33, 162.75), (8.47, 163.9), (8.29, 164.56),
                  (8.28, 165.45)]], far)
    gate(m, 1, .39, 138.04, 9.41, 11.65, far)


save(__file__, build)
