"""Icons of public places shared by the Metro Front boards (front_board.py, steps_board.py, rings_city.py)."""
from civic_corridor import *
DK5 = '#5E1A22'
def icon(k_, x, y, R_=16):
    f = R_ / 17; w_ = PAPER; P_ = lambda pts: poly([(x + a * f, y + b * f) for a, b in pts], w_); Q = lambda a, b, c, d, col=w_: rect(x + a * f, y + b * f, c * f, d * f, col); D = lambda a, b, r_, col=w_: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + a * f, y + b * f, r_ * f, col); Ln = lambda pts, w=2.2: line([(x + a * f, y + b * f) for a, b in pts], w_, w * f)
    bg = {'hospital': RED, 'health': RED}.get(k_, DK5); o = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (x, y, R_, bg, PAPER, 2.6 * f)]
    o.append({'hospital': lambda: Q(-8, -9, 4, 18) + Q(4, -9, 4, 18) + Q(-5, -2, 10, 4), 'health': lambda: Q(-2.8, -9, 5.6, 18) + Q(-9, -2.8, 18, 5.6),
              'school': lambda: P_([(0, -8), (12, -2.5), (0, 3), (-12, -2.5)]) + P_([(-6.5, 1.5), (0, 4.7), (6.5, 1.5), (6.5, 6), (0, 8.6), (-6.5, 6)]) + Ln([(10, -2), (10, 5)], 1.6),
              'nursery': lambda: Q(-9, 0, 8, 8) + Q(1, 0, 8, 8) + Q(-4, -9.5, 8, 8), 'sport': lambda: Q(-6, -1.4, 12, 2.8) + Q(-8.6, -6, 3.2, 12) + Q(5.4, -6, 3.2, 12) + Q(-11.4, -3.4, 2, 6.8) + Q(9.4, -3.4, 2, 6.8),
              'elderly': lambda: D(-2, -8, 3) + P_([(-5.5, -4), (.5, -4), (2, 2), (1, 9.5), (-1.5, 9.5), (-1.8, 4), (-4, 9.5), (-6.6, 9.5), (-4.6, 2)]) + Ln([(1, -2), (6, 1)], 2) + Ln([(6.4, .6), (6.4, 9.4)], 1.7),
              'community': lambda: ''.join(D(a, b, q) for a, b, q in ((-7, -4, 2.7), (7, -4, 2.7), (0, -6.5, 3.4))) + P_([(-11, 7), (-10, -.4), (-4.4, -.4), (-5, 7)]) + P_([(11, 7), (10, -.4), (4.4, -.4), (5, 7)]) + P_([(-3.8, 8.5), (-3.8, -2), (3.8, -2), (3.8, 8.5)]),
              'fire': lambda: '<path d="M%.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f Z" fill="%s"/>' % (x + 1 * f, y - 11 * f, 1 * f, 6 * f, 7 * f, 7 * f, 7 * f, 13 * f, 0, 5 * f, -3.5 * f, 8 * f, -8 * f, 8 * f, -4.6 * f, 0, -8 * f, -3 * f, -8 * f, -7.6 * f, 0, -5 * f, 7 * f, -6 * f, 9 * f, -13.4 * f, w_),
              'museum': lambda: P_([(0, -10), (10, -4.5), (-10, -4.5)]) + ''.join(Q(a, -3, 2.6, 8.5) for a in (-8, -3.6, 1, 5.4)) + Q(-10, 6.4, 20, 2.6),
              'library': lambda: P_([(-10, -6.5), (-1, -4), (-1, 8), (-10, 5.5)]) + P_([(10, -6.5), (1, -4), (1, 8), (10, 5.5)]),
              'town': lambda: Q(-9.5, -1.5, 19, 10) + Q(-3, -7, 6, 6) + Ln([(0, -7), (0, -12)], 1.5) + P_([(0, -12.4), (6, -10.6), (0, -8.8)]) + ''.join(Q(a, 1, 2.4, 3.4, bg) for a in (-7.2, -1.2, 4.8)),
              'market': lambda: P_([(-9, -8), (9, -8), (11, -1.5), (-11, -1.5)]) + Q(-8.6, 0, 2, 8.5) + Q(6.6, 0, 2, 8.5) + Q(-8.6, 3, 17, 5.5)}[k_]()); return ''.join(o)
NAMES = {'hospital': 'Hospital', 'health': 'Health centre', 'school': 'School', 'nursery': 'Nursery', 'elderly': 'Elderly centre', 'community': 'Community centre', 'sport': 'Sports centre', 'fire': 'Fire station', 'museum': 'Museum', 'library': 'Library', 'town': 'Town hall', 'market': 'Market'}
