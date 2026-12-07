"""Exercise 2.2 · the owner's STREET NETWORKS of the four planning alternatives (his markups of 6 Dec 2026, redrawn smooth),
in the local frame of alt_landuse.py: u (m) along the north edge from its west end, v (m) into the site.

One definition for every drawing that uses them: alt_sketch.py (the street sketch on the programme base, OWNERNET=1) and
alt_masterplan.py (the masterplans on these networks, NEWNET=1).

  main   streets for cars the owner drew          sec    streets for cars we added (links, river-park edge, buffer edge)
  ped    pedestrian streets the owner drew        green  car-free green paths
  nodes  roundabouts (the first one: the hub)     junc   plain junctions (T / crossing)
  stations  (u on the north line, name) or ('b', v on the branch by the base, name)

BUFROAD: the service street on the buffer's inner edge as (u, v) points (alt_sketch.py / alt_masterplan.py compute it).
Not part of the site or of the tests."""


def owner_net(alt, BUFROAD):
    def bufpt(v_):                                                    # the point of the buffer-edge street at depth v
        q = sorted(BUFROAD, key=lambda c: c[1]); i = next(k for k in range(1, len(q)) if q[k][1] >= v_); (u0, v0), (u1, v1) = q[i - 1], q[i]
        return (u0 + (u1 - u0) * (v_ - v0) / ((v1 - v0) or 1), v_)
    if alt == 'municipalities':
        H = (396, 224)                                                 # the hub, moved ~30 m toward Las Gabias: the civic square stays pedestrian
        return dict(
         main=[[(2, -34), (172, 100), (307, 179), H],                                          # from Las Gabias station
               [H, (470, 150), (495, 98), (503, -2)],                                          # north to the Churriana street
               [(502, 97), (665, 101), (848, 125), (1020, 141), (1194, 151), (1380, 158)],     # quiet north street
               [(1401, -16), (1380, 158), (1332, 326), (1284, 435), (1203, 536), (1090, 677), (1038, 808), (958, 957), (875, 1123)],   # east
               [H, (509, 328), (708, 493), (916, 613), (1089, 682)],                           # diagonal to the east street
               [H, (301, 315), (178, 395), (97, 442)]],                                        # south-west
         sec=[[(1134, -4), (1138, 80), (1140, 148), (1132, 300), (1090, 470), (1000, 600), (916, 613)],   # + u≈1134 → north street → diagonal
              [(1090, 677), (1180, 720), (1290, 780), (1400, 850)],                            # + east street → east station / buffer street
              [(875, 1123), (800, 1075), (735, 1000), (660, 900), (580, 800), (480, 700), (400, 610), (320, 520), (240, 440), (178, 395)],   # + street on the river park's edge (~40 m in): closes the south dead end
              BUFROAD],                                                                       # + service street on the buffer's edge
         green=[[(395, 705), (470, 650), (580, 575), (708, 493)],                              # + car-free paths from the river park
                [(650, 1010), (760, 880), (850, 760), (916, 613)],
                [(900, 1400), (920, 1250), (875, 1123)],
                [(851, 125), (851, 560)]],                                                      # the green link (spine) crossing
         nodes=[H, (1380, 158), (1089, 682)],                                                    # roundabouts: 3-4 streets meet
         junc=[(502, 97), (1140, 148), (916, 613), (178, 395), (1400, 850), (875, 1123)],  # plain junctions (T / +)
         stations=[(90, 'Las Gabias'), (851, 'Churriana'), ('b', 880, 'Civic centre · employment'), ('b', 1480, 'River park south')],
         rows={})
    if alt == 'farmers':                                               # the owner's markup on Alt 3 (6 Dec 2026)
        return dict(
         main=[[(-2, -14), (44, 144), (138, 275), (295, 405), (516, 458), (743, 484), (894, 501), (1056, 470), (1184, 384), (1258, 262), (1318, 168), (1392, 8)],   # Las Gabias → round the farmland's north edge → Churriana street
               [(502, -11), (475, 122), (426, 235), (356, 342), (302, 407)],                 # from the Churriana street, west of the market square
               [(796, 470), (785, 537), (772, 767), (782, 1002), (809, 1225)],               # west of the green link, down to the river
               [(901, 503), (892, 718), (916, 956), (907, 1202), (918, 1330), (950, 1450), (1010, 1540), (1080, 1590), (1149, 1612)],   # east of the green link; (owner, 7 Dec) carried on south to the buffer street
               [(1526, 241), (1460, 400), (1414, 532), (1300, 970), (1133, 1682)],            # along the buffer, Agri-food hub → Farmland south
               [(1526, 241), (1592, 257)], [(1175, 1460), (1272, 1478)],                      # to the two stations
               [(1526, 241), (1553, 120), (1578, 0)]],                                        # (owner) the buffer street carried on north to the Churriana street
         sec=[[(660, 900), (776, 905), (912, 905), (1040, 905), (1326, 905)],                 # + farm street across the fields
              [(1258, 262), (1390, 248), (1526, 241)]],                                        # + (owner) link from the arc to the Agri-food hub station junction
         green=[[(175, 430), (230, 330), (260, 200)],                                          # + car-free paths: river → park, river → fields
                [(520, 760), (640, 700), (776, 700)]],
         nodes=[],
         junc=[(302, 407), (796, 490), (901, 501), (1526, 241), (1175, 1460), (776, 905), (912, 905), (1326, 905), (1258, 262), (1149, 1612)],
         stations=[(90, 'Las Gabias'), ('b', 260, 'Agri-food hub'), ('b', 1480, 'Farmland south')],
         rows={})
    if alt == 'investors':                                             # the owner's markup on Alt 4 (6 Dec 2026): black = streets for cars, blue = on foot
        return dict(
         main=[[(133, 223), (699, 288), (1440, 361)],                                          # across, south of the shopping street
               [(1534, 3), (1445, 361), (1372, 726), (1228, 1373), (1127, 1825)],              # along the business park, by the buffer
               [(133, 223), (332, 482), (576, 839), (841, 1227), (1146, 1680)],                # diagonal along the river park
               [(70, -8), (100, 100), (133, 223), (123, 324), (110, 443)],                    # (owner) from Las Gabias station through the gate to the river
               [(627, 281), (601, 545), (568, 835)],
               [(846, 18), (848, 1230)],                                                       # (owner) straight, from the station, where the green link was
               [(1150, 333), (1080, 1585)]],                                                   # (owner) straight
         sec=[], ped=[[(332, 19), (309, 245)], [(740, 47), (721, 288)], [(1142, 101), (1126, 330)]],   # pedestrian streets through the shopping street
         green=[], nodes=[],
         junc=[(133, 223), (627, 281), (847, 304), (1150, 333), (1445, 361), (568, 835), (848, 1230), (1080, 1585), (1150, 1680)],
         stations=[(90, 'Las Gabias'), (851, 'Shopping street'), ('b', 200, 'Business park'), ('b', 820, 'Business park south'), ('b', 1480, 'South')],
         rows={})
    if alt == 'residents':                                             # the owner's markup on Alt 2 (6 Dec 2026)
        H = (600, 316)                                                 # hub west of the central park: 4 streets meet
        return dict(
         main=[[(-23, -11), (198, 174), (478, 291), H],                                       # from Las Gabias station
               [H, (807, 337), (896, 320), (1077, 268), (1248, 188), (1362, 95), (1399, 18)],  # curve north of the square to the NE corner
               [(498, -30), (514, 128), (557, 241), H],                                       # from the Churriana street
               [H, (387, 321), (223, 368), (103, 429)],                                       # to the river (gate to the river)
               [(1399, 18), (1381, 125), (1328, 438), (1291, 720), (1258, 883), (1202, 1007), (1132, 1128), (1063, 1249), (986, 1367), (946, 1400)]],   # east, through the workshops
         sec=[[(705, 950), (776, 1050), (838, 1150), (890, 1250), (920, 1330), (946, 1400)],   # + river-park edge street, south part (owner: not the north-west part)
              [H, (625, 520), (640, 700), (670, 850), (705, 950)],                            # + west edge of the central park
              [(1225, 960), (1134, 962), (1000, 965), (851, 965), (705, 950)],    # + south of the local facilities to the river street
              [(1305, 640), (1400, 680), (1480, 715)],                                        # + east street → Workshops station / buffer street
              [(1225, 960), (1290, 962), bufpt(962)],                                        # + (owner) east street → buffer edge
              [(946, 1400), (1080, 1400), bufpt(1400)],                                      # + (owner) south junction → buffer edge, toward River park south
              [bufpt(v_) for v_ in (695, 962, 1200, 1400)]],                                    # + (owner) street on the buffer's inner edge joining the three links
         green=[[(415, 650), (500, 610), (600, 600), (700, 640)],                             # + car-free paths: river → central park
                [(618, 850), (700, 800), (760, 720)],
                [(851, 965), (851, 1200)]],                                                    # the green link down to the river
         nodes=[H],
         junc=[(1305, 640), (1225, 960), (851, 965), (705, 950), (946, 1400)] + [bufpt(v_) for v_ in (695, 962, 1400)],
         stations=[(90, 'Las Gabias'), (851, 'Central park'), ('b', 730, 'Workshops'), ('b', 1480, 'River park south')],
         rows={})
    raise KeyError(alt)
