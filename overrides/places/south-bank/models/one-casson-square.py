"""One Casson Square. LiDAR roof 127 m OD. A double-height grid frames the crown."""
from place import build


def tower(m):
    m.apartments([(-17.3, -8.5), (8.7, -17.2), (17, 7.6), (-8.9, 16.3)], 122.5, 36, 8)


build(__file__, tower)
