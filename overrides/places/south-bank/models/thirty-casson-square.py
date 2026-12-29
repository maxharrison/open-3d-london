"""Thirty Casson Square. LiDAR roof 105 m OD, repeated bays from the river view."""
from place import build


def tower(m):
    m.apartments([(-16.8, -8.9), (8.8, -17.1), (17, 8.4), (-8.7, 16.5)], 100.7, 30, 8)


build(__file__, tower)
