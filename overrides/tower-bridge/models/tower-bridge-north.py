"""North approach, west and east edges, station and road level in metres."""

from bridge import save
from suspension import gate, span


def build(m, far):
    span(m, 1, [(-9.46, 9.29, 51.44, 12.98), (-9.45, 9.30, 53.41, 12.95),
                (-9, 9.78, 133.5, 11.71), (-8.77, 9.42, 156, 11.4),
                (-8.62, 9.41, 162.94, 11.29), (-7.64, 8.17, 164.88, 11.26)],
         14.82, [[(-8.65, 162.7), (-8.53, 163.33), (-8, 163.97), (-7.64, 164.88)],
                 [(9.42, 162.25), (9.31, 162.77), (8.33, 163.96), (8.17, 164.58)]], far)
    gate(m, 1, .39, 138.04, 9.41, 11.65, far)


save(__file__, build)
