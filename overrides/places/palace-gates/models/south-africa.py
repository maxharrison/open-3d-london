"""Unmapped north pier of the South and West Africa Gate. The DSM peak at the end
of wall 288607286 pairs with way/374950461 on the other side of The Mall.
"""

from ironwork import Model, PALETTE, memorial_pier, save

m = Model(PALETTE)
memorial_pier(m, (221.54, 804.26), (-.608, .794), 1.562, 1.071, 6.06, 6.61, "figure", side=1)
save(m, __file__, (222, 804), 5.98)
