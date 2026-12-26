"""The Australia Gate piers and wall terminals on Spur Road, and the West Africa pier on The Mall.
Each footprint is the oriented rectangle of the corresponding OSM building. Heights from the
first-return DSM and the relative heights of the two kinds of pier in photos 10 to 12.
"""

from ironwork import Model, PALETTE, memorial_pier, save

m = Model(PALETTE)
# Walk north-east along the roadside. The two inner piers carry lanterns.
memorial_pier(m, (174.34, 641), (.832, .555), 1.01, .95, 5.45, 3.98, "finial")       # 374947924
memorial_pier(m, (177.52, 643.39), (.832, .555), .815, .76, 5.45, 3.09, "finial")   # 374947925
memorial_pier(m, (194.74, 655.32), (.814, .581), 1.28, 1.394, 5.31, 7.13, "trophy") # 374947926
memorial_pier(m, (199.81, 658.92), (.815, .579), 1.235, 1.214, 5.17, 5.62, "lamp")  # 374947923
memorial_pier(m, (213.51, 669.07), (.811, .585), 1.15, 1.175, 5.18, 5.62, "lamp")    # 374947921
memorial_pier(m, (218.58, 672.5), (.813, .582), 1.341, 1.322, 5.01, 7.13, "trophy")  # 374947922
memorial_pier(m, (240.22, 778.54), (-.608, .794), 1.562, 1.071, 5.98, 6.61, "figure") # 374950461

save(m, __file__, (211, 686), 5.31)
