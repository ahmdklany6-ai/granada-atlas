"""Presentation · moves of residence from the city of Granada to the five towns (owner, 1 Dec 2026: "where do people go?").
Reads INE's EMCR microdata (Estadística de Migraciones y Cambios de Residencia: one tab-separated file a year, CSV/EMCR_<year>.tab
inside https://www.ine.es/ftp/microdatos/emcr/datos_<year>.zip; record design dr_emcr_Desde2021.xlsx in the same folder) and
counts, for each year, the moves between municipalities (TIPO_MIGR = MI):
  to      from Granada (18 087) to each of the five towns,
  back    from each of the five towns to Granada,
  other   where everyone else leaving the city went: a named municipality of the province, a town of the province under 10,000
          residents (INE blanks the code of municipalities under 10,000), or elsewhere in Spain,
  named   whether INE names the town that year (a town under 10,000 residents has no code, so its moves cannot be counted:
          Alhendín before 2023).
Usage: python3 tools/ex22_pages/emcr_flows.py <out.json> EMCR_2023.tab EMCR_2024.tab …
Not part of the site or of the tests. The microdata are downloaded, not committed."""
import csv, sys, json, collections

FIVE = {'021': 'Armilla', '062': 'Churriana de la Vega', '905': 'Las Gabias', '014': 'Alhendín', '145': 'Ogíjares'}
OUT, FILES = sys.argv[1], sys.argv[2:]
res = {'source': 'INE, Estadística de Migraciones y Cambios de Residencia (EMCR), microdata, moves between municipalities '
                 '(TIPO_MIGR = MI); https://www.ine.es/ftp/microdatos/emcr/', 'city': 'Granada (18087)', 'years': {}}
for path in FILES:
    to, back, other, seen = collections.Counter(), collections.Counter(), collections.Counter(), set()
    year, out_total = None, 0
    with open(path, newline='', encoding='latin-1') as f:
        r = csv.reader(f, delimiter='\t'); h = next(r); ix = {k.strip('"'): i for i, k in enumerate(h)}
        g = lambda row, k: row[ix[k]].strip().strip('"')
        for row in r:
            if g(row, 'TIPO_MIGR') != 'MI': continue
            year = year or g(row, 'ANYO')
            pp, mp, pd, md = g(row, 'PROVPROC'), g(row, 'MUNIPROC'), g(row, 'PROVDEST'), g(row, 'MUNIDEST')
            if pd == '18' and md in FIVE: seen.add(FIVE[md])
            if pp == '18' and mp in FIVE: seen.add(FIVE[mp])
            if pp == '18' and mp == '087':
                out_total += 1
                if pd == '18' and md in FIVE: to[FIVE[md]] += 1
                elif pd == '18' and md: other['province, a named municipality'] += 1
                elif pd == '18': other['province, a town under 10,000 residents'] += 1
                else: other['elsewhere in Spain'] += 1
            elif pd == '18' and md == '087' and pp == '18' and mp in FIVE: back[FIVE[mp]] += 1
    res['years'][year] = {'out_total': out_total, 'to': {t: to[t] for t in FIVE.values()}, 'back': {t: back[t] for t in FIVE.values()},
                          'other': dict(other), 'named': {t: t in seen for t in FIVE.values()}}
    print(year, 'leaving the city', out_total, 'to the five', sum(to.values()), dict(to), 'back', sum(back.values()))
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('written', OUT)
