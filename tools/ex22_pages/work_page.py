"""Unit 03: a red page of six numbers about work, a pair to the team's page "Today: a fence between the towns", 800 x 450 mm (30 Dec 2026).
Sources: jobs against working residents, social security 2016 (Junta de Andalucia, PTMAGR summary; "primera corona" is wider than the five towns); trips Armilla-Granada 2019 (PTMAGR
diagnosis); people without work and people in farming in the five towns, census 2023 (INE); province and Spain, EPA third quarter 2026 (press reports of INE).
Usage: work_page.py <folder with the Open Sans woff2 files> <out.html>"""
import sys
FD, OUT = sys.argv[1:3]
BG, LINE, NUM, HEAD, TXT = '#832023', '#A24A46', '#E07A6E', '#F8E3DF', '#ECC3BC'
CELLS = [('27,594', ['fewer jobs than working residents', 'in the towns around Granada (2016)']), ('43,993', ['more jobs than working residents', 'in the city of Granada (2016)']), ('63,317', ['trips a day between Armilla', 'and Granada, for all reasons (2019)']),
         ('7,592', ['people without work in the five', 'towns, 16% of the workforce (2023)']), ('16% / 10%', ['unemployment in Granada province,', 'against all of Spain (2026)']), ('1.5%', ['of working residents in the five', 'towns work in farming (2023)'])]
T = lambda x, y, s, z, c, w: '<text x="%s" y="%s" font-size="%s" fill="%s" font-weight="%d">%s</text>' % (x, y, z, c, w, s)
o = [T(136, 130, 'Today: homes here, work in the city', 55, HEAD, 700)]
o += [T(136, 189 + 39 * i, s, 25.5, TXT, 400) for i, s in enumerate(['The five towns grew with homes, but the work gathers in the city of Granada. People leave their towns', 'to work, and about one in six people who want to work has no job.'])]
X, Y = (136, 760, 1336), (533, 763)
for i, (n, ls) in enumerate(CELLS):
    x, y = X[i % 3], Y[i // 3]; o.append(T(x - 4, y + 22, n, 86, NUM, 300)); o += [T(x, y + 73 + 35 * j, s, 25, TXT, 400) for j, s in enumerate(ls)]
o.append('<path d="M712 466V666M1288 466V666M712 698V896M1288 698V896M136 682H697M728 682H1273M1304 682H1866" stroke="%s" stroke-width="1.6"/>' % LINE)
ff = ''.join("@font-face{font-family:O;font-weight:%d;src:url('file://%s/open-sans-latin-%d-normal.woff2')}" % (w, FD, w) for w in (300, 400, 700))
open(OUT, 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:800mm 450mm;margin:0}*{margin:0}svg{display:block;font-family:O;width:800mm;height:450mm}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 1125"><rect width="2000" height="1125" fill="%s"/>%s</svg>' % (ff, BG, ''.join(o)))
