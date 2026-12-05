"""Exercise 2.2 · the open triangle, west corner: the site of the owner's programme (owner, 5 Dec 2026, Map Studio, on the sheet
"2.2 — today, plan"). The owner drew four zones and wrote a note on each (our English reading of the notes):
  park   — "a beautiful, properly designed park round the river, with a running track and a cycle track, and seats and places to sit
            that look onto the river and the view of the fields"
  school — "here a public building: a school"
  strip  — "all the blue along the street wall and along the park's edge: shops, public rooms and cafés, with flats above"
  res    — "apartment buildings and flats; most important: design proper entrances and exits that connect to the streets around the
            triangle and allow comfortable movement through the whole area"
The zones below are the owner's shapes, converted from the sheet's pixels to UTM 30N (EPSG:25830) and rounded to 0.1 m; the
school's shape is clipped to the empty plot (no road, no neighbour). Everything else comes from data/ex22/frame_NW.json (open data:
OSM, Catastro): the streets the layout must meet, the river, the existing parks, paths and buildings.
  python3 triangle_site.py ../../data/ex22/frame_NW.json <site.json>        (run from tools/ex22_pages)
Not part of the site or of the tests."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd
from shapely.geometry import Polygon
from shapely.ops import linemerge

OWNER_ZONES = {
    'park': [[441469.4, 4110891.3], [441530.6, 4110839.9], [441475.0, 4110697.3], [441456.2, 4110448.6], [441477.3, 4110216.0],
             [441522.6, 4110132.6], [441812.2, 4109939.5], [441804.8, 4109922.3], [442040.4, 4109733.2], [442323.1, 4109588.5],
             [442449.9, 4109445.0], [442451.0, 4109345.0], [442276.7, 4109475.4], [442184.2, 4109554.7], [442041.7, 4109642.6],
             [441877.0, 4109717.9], [441737.7, 4109867.6], [441598.6, 4109984.7], [441465.8, 4110086.3], [441411.4, 4110155.2],
             [441390.9, 4110201.7], [441372.5, 4110285.7], [441373.5, 4110531.2], [441414.2, 4110721.5]],
    'school': [[441250.7, 4110436.4], [441361.9, 4110460.6], [441365.8, 4110351.6], [441325.9, 4110338.6]],
    'strip': [[442444.4, 4110556.8], [442445.2, 4110519.9], [441579.0, 4110287.0], [441580.5, 4110158.8], [442440.7, 4109619.8],
              [442441.1, 4109487.4], [442233.3, 4109647.7], [441814.5, 4109925.3], [441819.2, 4109945.9], [441551.1, 4110121.5],
              [441501.4, 4110180.5], [441493.5, 4110345.5]],
    'res': [[442444.7, 4110505.1], [442429.8, 4109652.3], [441620.3, 4110175.6], [441623.3, 4110282.9]],
}
JUNCTIONS = [('Rotonda Carretera de Gabia (roundabout, bus stop)', 441478, 4110365, 'roundabout'),
             ('Paseo de los Pinos', 441669, 4110400, 'T'), ('Paseo de la Alameda', 441757, 4110427, 'T'), ('Calle Paseo de la Alameda', 441799, 4110435, 'T'),
             ('Camino de Churriana (roundabout on the Carretera de Gabia)', 441970, 4110470, 'roundabout'),
             ('Calle Proyecto J', 442023, 4110489, 'T'), ('Calle Los Chopos', 442110, 4110508, 'T'), ('Calle Santa Isabel', 442199, 4110528, 'T'),
             ('Calle Las Margaritas', 442314, 4110555, 'T'), ('Calle los Lirios', 442403, 4110572, 'T')]
BRIDGES = [('Carretera de Granada a Alhama (road bridge, at the roundabout)', 441381, 4110341), ('Carretera de Alhendín (road bridge)', 441688, 4109935),
           ('Circunvalación Norte (road bridge, north)', 441418, 4110672)]
CAR = ('trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service')


def build(frame_json):
    D = wd.load(frame_json); G = wd.design(D)
    park, school, strip, res = [Polygon(OWNER_ZONES[k]).buffer(0) for k in ('park', 'school', 'strip', 'res')]
    school = max(wd.polys(school.intersection(G['school_site']).buffer(-0.5).buffer(0.5)), key=lambda q: q.area)
    ring = lambda g: [[round(x, 1), round(y, 1)] for x, y in g.exterior.coords]
    line = lambda g: [[round(x, 1), round(y, 1)] for x, y in g.coords]
    rm = D['river'] if D['river'].geom_type == 'LineString' else linemerge(D['river'])
    if rm.geom_type != 'LineString': rm = max(rm.geoms, key=lambda l: l.length)
    named = lambda nm: [line(g) for g, s in D['streets'] if s.get('nm') == nm]
    return dict(
        epsg=25830, frame=list(D['FR'].bounds),
        zones=dict(park=ring(park), school=ring(school), strip=ring(strip), res=ring(res)),
        zone_area_m2=dict(park=round(park.area), school=round(school.area), strip=round(strip.area), res=round(res.area)),
        base=[ring(q) for q in wd.polys(D['base'])],
        river=line(rm), water=[dict(ww=w.get('ww'), nm=w.get('nm'), line=line(g)) for g, w in D['water']],
        streets=[dict(hw=s.get('hw'), nm=s.get('nm'), line=line(g), car=s.get('hw') in CAR) for g, s in D['streets']],
        junctions_north=[dict(nm=a, at=[b, c], kind=k) for a, b, c, k in JUNCTIONS], bridges=[dict(nm=a, at=[b, c]) for a, b, c in BRIDGES],
        gabia_road=named('Carretera de Gabia'), alhendin_road=named('Carretera de Alhendín'), circunvalacion=named('Circunvalación Las Gabias - Alhendín'),
        carril_bici=named('Carril Bici Peatonal de la Vega de Granada: Alhendín-Gabias'), ciclovia=named('Ciclovía Armilla-Churriana-Gabias'),
        parks=[dict(nm=nm, poly=[ring(q) for q in wd.polys(g)]) for g, nm in D['parks']],
        buildings=[dict(lv=b.get('lv') or 1, use=b.get('b'), poly=ring(g)) for g, b in D['blds']],
        landuse=[dict(lu=lu, poly=[ring(q) for q in wd.polys(g)]) for g, lu in D['landuse'] if lu in ('farmland', 'orchard', 'meadow', 'grass', 'industrial')],
        axes=dict(O=[441481.0, 4110337.0], E=[0.976, 0.217], note='E = unit vector along the Carretera de Gabia (towards ENE); the park edge runs along about (0.848, -0.531) (towards SE)'),
    )


if __name__ == '__main__':
    site = build(sys.argv[1]); json.dump(site, open(sys.argv[2], 'w'))
    print('site', sys.argv[2], os.path.getsize(sys.argv[2]), 'bytes', site['zone_area_m2'])
