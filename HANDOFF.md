# Granada Atlas — handoff (state at build 5.32, 10 Nov 2026)

This document lets a new Claude Code session continue the project without the original chat. Short operating rules
are in `CLAUDE.md`; feature and data documentation is in `README.md`.

## 1. Status

| Item | Value |
| --- | --- |
| Repository | GitHub `ahmdklany6-ai/granada-atlas` (back since 10 Nov 2026 after a one-day suspension, ticket #4976314). Work branch `claude/vigilant-ritchie-wammdd`; `main` deploys. The GitLab copy `gitlab.com/ahmdklany6/granada-atlas` is frozen at 5.29 and no longer updated |
| Live site | **https://ahmdklany6-ai.github.io/granada-atlas/** (GitHub Pages from `main`). The GitLab site https://granada-atlas-597777.gitlab.io/ still shows 5.29 (left in place, not updated) |
| Publishing from a cloud session | push the work branch, open a PR to `main` and merge it (GitHub MCP tools); GitHub Pages deploys `main`. Verify with the `live-check` workflow (workflow_dispatch, script `live_atlas.py`) — this sandbox cannot open *.github.io. The GitLab API route (§28–31) is retired |
| Current build | **5.32** (`version.json`, `window.GA_BUILD` in `index.html`, all `?v=5.32` asset queries) |
| Latest feature work | 5.31: north arrow to the right of the scale bar, centred glyph (§33). 5.30: back on GitHub, merged with the other session's axonometric human dimension (§32). 5.29: map screen layout + model workshop print preset (§31). 5.28: city growth extents as a normal layer, OFF by default (§30). 5.27: opening page and story tour (see §29). 5.26: fixes from the 5.25 live review, factory analysis frame, GIF export (§28) |
| Data version | `2026-11-10-v16` in `data/manifest.json` (5.30 merge; 5.27: `base_edge`, `tour_area`; 5.26: `ex13f`) |

Build history (newest first): 5.31 north arrow right of the scale bar, centred · 5.30 back on GitHub; merged with the other session's "5.26" (axonometric human dimension, now a second artistic style) · 5.29 map screen (no zoom buttons, controls top-right, north + scale, language and analysis buttons in the top bar) and the model workshop (40 × 40 cm) print preset · 5.28 city growth as a switchable layer (OFF by default) · 5.27 opening page and story tour (base → five towns → agglomeration) · 5.26 fixes from the 5.25 review (RTL typography, legend follows the topic, phone chrome, LTR numbers), old test failures fixed, factory analysis frame, metro stations, GIF export · 5.25 Atlas shell (☰ menu, WHERE × WHAT) · 5.24–5.22 Exercise 1.3 artistic maps · 5.21 Southern axis page with the two research boards · 5.20 southern-axis essentials layers (metro extension, 1931 tram, Escúzar / IFMIF-DONES) on by default · 5.19 print up to 700 dpi built in strips · 5.18 print at full resolution + "Map only" template · 5.17 / 5.16 Exercise 1.3 identity card · 5.15 one card format, historical extents · 5.14 current study area red on the locator · 5.13 olive tree cover, black study-area marks, complete analysis PDF, print scaling, PNOA blank detection · 5.12 historical place cards keep their grid with translation labels · 5.11 3D camera/terrain fix, opaque 3D, regional zoom, layers across zooms, climate snapshot, trees model + 3D trees, trilingual historical places · 5.10 legend placement, section trees in metres, street-detail view, historical framing and image cards, optional 3D · 5.9 colour hierarchy, infrastructure/water/climate layers, landmarks, print layout · 5.8 palette + grounded sections + floating panels · 5.7 street sections + submission states · 5.6 street-layer control, standalone sections,
classified climate rasters, dashed fabric marks, historical red dots explained · 5.5/5.4 smooth building scales and
street hierarchy at close zoom · 5.3 (v5) analysis page, viewers, unified Comparison, phone/iPad · v4/v3/v2 earlier.

## 2. The project and its users

An architecture / urban-planning student team in the studio *Urban Transformation as a Regional Laboratory* (SCE,
2026–27) studies **Granada, Spain**. The site is their research tool and deliverable factory:
map + study-area selection → fabrics (Ex 1.2) → image wall (Ex 1.1) → exercise management → city identity card
(Ex 1.3) → (not built yet) research question and interventions.

## 3. Requirements to keep (owner's standing instructions)

- **Hosting**: free; same public URL for every update; never hand over `localhost`/`file://` as a result; never
  claim publication before verifying the live URL.
- **Privacy**: no credentials in the repo; each visitor's work stays in their browser; no collaborative editing
  unless requested; do not upload personal research files or saved projects unless explicitly requested.
- **Data publication**: "Open-data layers only" — keep private the supplied PDFs, QGIS projects, QML styles,
  NUMPOINTS layers and reports. Only publish supplied material when redistribution rights and authorization are
  established. (A user-supplied bus-frequency file and Overture places were published at the owner's request; their
  licence notes are in the manifest.)
- **Layout (5.8)**: the map fills the workspace; three independent floating panels over it — Analysis physically LEFT,
  Study area and Layers physically RIGHT (separate tabs and states, stacked when both open), same places in every
  language. All start closed as labelled tabs; one click opens, one click closes; closing reveals the map at once (no
  reserved column); opening/closing never changes map view, layers, selection, results or unsaved input. Desktop: any
  combination open without overlap. Tablets: one side at a time. Phones: one bottom sheet at a time from the bottom bar
  (Analysis · Map · Study area · Layers) with a large close button.
- **Design / palette (5.8)**: red `#992B2A` with the owner's mood-board colours (cream `#E5E3DA`, light blue `#A9C0CB`,
  blue-grey `#9DBCD1`, chartreuse `#BFB065`, khaki `#A49250`, dark olive `#53461C`, oxblood `#5A1D22`, burgundy brown
  `#74362D`, deep wine `#452928`, dark brown `#29100C`), all in `js/palette.js` — the only place colours are defined.
  Light and restrained: cream backgrounds; red for primary actions, selection and cut outlines; blues/olives/burgundies
  for thematic classes; chartreuse sparingly (≤ 1 class on climate scales); sequential/diverging scales stay meaningful.
  Never recolour reference photos, historical maps or original service tiles. IBM Plex Sans (+ Arabic, Hebrew);
  reference images are references only, never templates.
- **Languages**: Arabic, Hebrew, English throughout UI, maps, legends, exports; no clipping; numbers/units LTR.
- **Legends**: generated from the same classification definitions as the map, in every place (main map, analysis
  cards, enlarged viewers, comparison, exports); legend swatches reflect displayed opacity.
- **Data honesty**: never invent values; estimates labelled; missing/uncovered data stated, never shown as zero;
  failed external services never block the page and offer Retry.
- **Viewers**: maps, photos, charts and sections open large with zoom/pan/pinch, inspection, export and Escape.
- **Fabric marks**: dashed outlines, no heavy fills, plain numbers (no circles/badges), consistent everywhere.
- **Climate maps**: restrained palettes, little yellow; legends synchronised; no cosmetic filters over external
  rasters with an unchanged legend.

## 4. Architecture (where things are)

Static ES5/ES2017 scripts loaded in order by `index.html` (no bundler). Key modules in `js/`:

| Area | Files |
| --- | --- |
| Shell, panels, selection, sections UI | `app.js` (floating panels: `GA.panels.set/isOpen/toggle`, body classes `left-collapsed` = Analysis closed, `right-collapsed` = Study area closed, `layers-collapsed` = Layers closed; `--lw-eff/--rw-eff` = covered width for overlays and `fitTo`), `selection.js`, `store.js` (localStorage project, backup/restore) |
| Map layers | `layers.js` (buildings: 50 m aggregation < z12.5, simplified `buildings_lite` 12.5–14.5, detail tiles ≥ 14.5; streets with progressive reveal), `layers_ext.js` (places, bus, canopy, trees, flood, noise, LST, history), `style.js` (basemap) |
| Classified external rasters | `rasterclass.js` (LST via bundled GIBS colormap `data/ref/gibs_lst_colormap.json`; flood, noise, tree cover re-classed; legends from the same tables) |
| Data access | `data.js` (manifest, 1 km chunked tiles, `alongLine` corridor loading), `ext.js` (external services) |
| Analysis | `analysis.js`, `report.js`, `gallery.js` + `gallery_ext.js` (cards), `mapcard.js` (canvas map renderer), `fabric.js` (analysis page), `compare.js` (Comparison + Ex 1.2 sheets) |
| Sections | `section.js` (compute + drawing for canvas/SVG/PDF, map drawing tool), `section_view.js` (large viewer), `pdf.js` (raster pages + `vectorPainter`) |
| Exercises / studio | `ex13.js`, `studio.js` (Miro squares, climate board, schedule), `exercises.js` (requirements), `submission.js` (four states) |
| Palette | `palette.js` (loaded in `<head>`; writes `P.ui` as `--c-*` CSS custom properties; groups: `ui`, `landuse`, `band`, `period`, `tier`, `poi`, `fac`, `places`, `bus`, `choro`, `slope`, `elevRamp`, `lst`, `noise`, `flood`, `canopy`, `chart`, `section`, `material`, `mark`, `basemap`) |
| Other | `history.js` (historical explorer), `library.js` (image wall), `viewer.js` (viewers, `panZoom`), `fabricmark.js`, `i18n*.js` (newest `i18n_v8.js`) |
| 5.11 modules | `trees.js` (shared tree model: species/form/sizes recorded vs estimate, silhouettes), `trees3d.js` (3D trees), `regional.js` (locator below zoom 10), `view3d.js` rewritten (composite terrain, centre-elevation sync, opaque extrusions), `layers.js` legend states (failed → cause + Retry, not drawn at this scale → Zoom to layer), `i18n_v11.js`; `.github/workflows/live-check.yml` + `tools/verify/*.py` (runner-side checks against the public site and open data) |
| 5.10 modules | `view3d.js` (2D/3D switch, `gadem://` local terrain tiles from the MDT25 grid, extrusions), `i18n_v10.js`; `app.js` `placeLegend()`; `section.js` `windowProfile()` + metre-scale trees; `section_view.js` Full section / Street detail |
| 5.9 modules | `layers_v9.js` (water, infrastructure, climate layers via `GA.layersExtra`; `GA.climate.windStats/rainStats`), `printlayout.js` (`#/print`, `GA.printLayout`), `i18n_v9.js` |
| Tools | `tools/build_flow.js` (flow paths from the DEM), `tools/build_data.js`, `build_extra.js`, `build_trees.py`, `build_buildings_lite.js`, `build_terrain_display.js` (re-renders elevation/slope/building-floors display PNGs from the repo data in the palette colours and writes the class tables to the manifest) |

## 5. GIS layers (published, open data — see `data/manifest.json` and README for sources/licences)

Buildings (OSM, floors/periods), streets + major streets, land use, parks, water, admin (barrios/districts/
municipality, GHSL urban centre), facilities (health/education/stay, Overpass snapshot), bus stops + scheduled
service (26 Oct 2026), Overture places, mapped trees (OSM snapshot 31 Oct 2026), contours, IGN MDT25 terrain
(DEM, slope, hillshade), 100 m built grid, figure-ground raster. External live services: NASA GIBS LST, MITECO SNCZI
flood (WMS/WFS) and SICA noise, EEA tree-cover density, IGN historical maps/orthophotos, Wikipedia/Commons.
GIS export: GeoPackage/GeoJSON + QML styles (generated) + DEM GeoTIFF, EPSG:25830.

## 6. Exercises and Miro deliverables

- **Ex 1.1 image wall**: ≥ 40 visual materials with attribution; ≥ 5 "surprise" data points with source and year.
- **Ex 1.2 urban fabrics**: ≥ 4 fabrics numbered on the city map; equal square samples, same scale; five components
  per fabric (section, network, land use, heights, periods); section line on the plan; justification paragraph and
  one sentence per fabric; printable sheets (sources, years, north, scale) and PDF.
- **Ex 1.3 city identity card**: same square frame/scale/north on 5 maps (10×10 or 15×15 km, choice stated);
  identity page (names in Hebrew/English/Spanish, country, student names, population/area/density with year and
  source); each page: number, title, map, legend, scale, north, source/year, one sentence; sixth synthesis sentence;
  a different representation per topic; **one PDF and one image per page to Miro**.
- **Studio / Miro**: climate mapping uploaded to its Miro place before the 1 Nov lecture; five squares per student;
  all class materials organised in Miro before the field visit. No Miro integration exists — export here, upload by
  hand, then confirm. States are separate: *tools available · content completed · exported · uploaded to Miro*.
  The schedule year 2026 is provisional (the e-mail gives no year).

## 7. Street sections — latest requirements (build 5.7 implements them)

1. Architectural presentation: buildings both sides, terrain, street and sidewalks in one section; cut buildings
   with the muted red outline and white interiors; warm beige/brown background buildings with subtle textures only
   where documented; floor slabs, roof shapes, balconies, facade details only where data or user input supports
   them; line-weight hierarchy (strong cut, lighter elevations, delicate dimensions).
2. Accuracy: real footprints, available heights, terrain; never present invented roofs, balconies, materials, floor
   layouts or sidewalk widths as surveyed; schematic + labelled + user-editable when unknown; equal horizontal and
   vertical scales by default, any exaggeration clearly disclosed.
3. Trees and details: real mapped trees near the line with configurable projection distance; on-section vs projected
   distinguished; unknown species/canopy → neutral symbol, size marked schematic; a few subtle human figures for
   scale, never confused with observations.
4. Controls and annotations: draw A–B anywhere without a study area; move endpoints; reverse view; adjust background
   depth; no chart-style X axis or grid; scale bar, A–B labels, relevant elevation levels, a simple dimension chain
   for verified street/sidewalk widths; a locator map with line, endpoints, viewing direction; study areas dashed with
   plain numbers.
5. Viewing and export: click opens a large zoom/pan viewer; usable on phones and iPads; high-resolution PNG and
   vector PDF/SVG with sources, dates and estimation notes; ar/he/en without clipping or reversed measurements.

How 5.7 meets them is summarised in README ("Street sections (build 5.7)").

6. **Grounding (5.8, owner report of floating buildings)**. Cause found: background buildings were placed at the cut
   line's terrain height at the point opposite their centroid and drawn flat across their whole projected width, so on
   slopes their lower ends floated up to ~9 m above the drawn ground (and buildings near A/B took an unrelated
   elevation). Cut buildings were already at/below the terrain. Now: cut buildings stand on the lowest MDT25 ground
   between their facades (meeting the terrain there; slabs horizontal) with the uphill ground shaded + dashed and named
   schematic; background buildings (and trees behind the cut) stand on their own MDT25 ground (footprint + face towards
   the cut), drawn as a pale ground band with a legend item and note. Nothing is snapped to the foreground terrain.
   The owner's annotated screenshot (blue circles) did not reach the 5.8 session — verified instead on four lines
   (the three test lines + `[-3.5935,37.1800]→[-3.5935,37.1770]`, Albaicín, buildings at both ends), both directions.

### Reference image (inspiration only — NOT in the repository)
The owner shared a studio board (31 Oct 2026) whose lower panel is a street section "A–A – Vasilissis Olgas"
(Thessaloniki) with a small locator map. It is **inspiration for clarity and architectural detail only**: cut outline,
floor lines, a pitched roof, trees and cars on the street, a dimension chain of sidewalk/carriageway widths under the
street, level marks and a locator inset. **Do not copy its composition, colours (blue/beige identity) or layout.** The
image is not committed because its redistribution rights are unknown and the repository is public; attach it to the
Claude Code chat by hand if you want it in view.

## 8. Test results (last full run, 1 Nov 2026, build 5.8)

| Suite | Result |
| --- | --- |
| `tests/*.test.js` (geometry, clip, proj, export, dates) | pass |
| `ui_test_v2.py` | pass (0 failures) |
| `ui_test_v3.py` | pass except "no page errors": the RTL-text plugin (unpkg) cannot be downloaded in the test container — environment only, as at 5.7 |
| `ui_test_v4.py` | pass (incl. build check 5.8) |
| `ui_test_v5.py` | pass |
| `ui_test_v6.py` | pass |
| `ui_test_v7.py` | pass (LST check now reads the palette) |
| `ui_test_v8.py` | pass |
| `ui_test_v9.py` (new: panels, palette, grounding, exports, fabric numbers) | 91/91 |
| `import_test.py` | pass |

Map text (glyphs) is stubbed in the test container, so map labels — including the fabric-number layer — cannot be seen
rendered there; the layer, its data, position and style are tested, and its appearance must be checked on the live site.

Test lines used: narrow + sloping `[-3.5930,37.1752]→[-3.5930,37.1738]` (Calle Alamillos de San Cecilio, 5.8 m,
52 m rise); wide + trees `[-3.6004,37.1727]→[-3.5980,37.1727]` (Acera del Darro, 48 m, trees on and off the cut);
sloping mixed `[-3.5990,37.1792]→[-3.5975,37.1792]` (Calle Elvira → Albaicín, 38 m rise).

## 9. Known issues and limitations

- Data gaps: nearly all building heights are estimates (floors × 3 m; only 67 buildings have `height`); no sidewalk
  or carriageway widths in the data (facade-to-facade width comes from OSM footprints, ±1–2 m); roof shapes on ~1,300
  buildings; no materials/balconies in data; OSM trees incomplete (2 with height, 0 with crown); MDT25 (25 m) smooths
  street-scale slopes and has no kerbs.
- Section PDF is vector, but Arabic/Hebrew labels are embedded as images (not selectable). Ex 1.3 and climate-board
  PDFs are still image pages.
- Section endpoints are moved on the main map (Sections tab), not inside the viewer.
- Old test suites (v2–v8) assume panels open: `tests/ui_test_v2.py` `PANEL_HOOK` opens them after load (v9 disables it
  with `window.__noPanelHook` to test the real all-closed default).
- (Fixed in 5.8) Fabric numbers: one numbering everywhere = position in the saved list (`GA.fabricStyle.numberOf`),
  plain red number centred above the boundary's top edge. Deleting a fabric renumbers those after it.
- With a fabric open, "Draw section" attaches the new section to that fabric (close the fabric for a standalone one).
- The owner's annotated section (31 Oct/1 Nov, Cuesta de María de la Miel → Calle Pilar Seco, Albaicín) arrived after
  the first 5.8 commit; reproduced as `[-3.5942,37.1813]→[-3.5959,37.1813]` (same streets, end levels +762.1/+753.0,
  59.9 m facade gap vs 60.6 m in the screenshot — the owner's exact endpoints are not known) and checked both ways.
- The `clim.miroNote` string still says "change the status by hand"; it should say "confirm the upload".
- The schedule year (2026) is provisional.
- Browser tests are slow under software GL and must run one at a time; the in-app browser panel used for live checks
  pauses rendering when hidden (use JS checks, `map.redraw()`, or emulate a viewport).
- If NASA changes the GIBS LST colormap, update `data/ref/gibs_lst_colormap.json` (the LST legend then falls back to
  the service legend automatically if the table cannot be read).

## 10. Next tasks (suggested order)

1. Owner review of 5.8 (palette, grounded sections, panels) on real study streets, including the spots circled in the
   owner's screenshot; then owner review of the 5.7 sections on real study streets; refine from feedback (e.g. move endpoints inside the
   viewer; optional section title block; numbered fabric references consistent between locator and Comparison).
2. Vector PDF for Ex 1.3 pages and the climate board (reuse `pdf.vectorPainter`).
3. Fix the `clim.miroNote` wording; review all "status" strings for the four-state model.
4. Next studio stage: research question and interventions (not started).
5. Keep README/HANDOFF updated each build.

## 11. What did not transfer automatically

- The original claude.ai conversation itself (only this summary).
- The owner's browser data (saved fabrics, sections, notes, library images) — it lives in their browser; use
  **Status → Download backup (JSON)** to move it. Never commit backups.
- Private attachments: studio briefs (DOCX/PDF), the claude.ai Project documents, QGIS projects, PDFs, GIS files
  and the reference image — attach or copy them yourself when needed.
- claude.ai Project memory and the in-app browser panel used for live checks.
- GitHub push access on your machine (log in with `gh auth login` or your usual Git credentials).

## 12. Build 5.8 deployment record

- PR https://github.com/ahmdklany6-ai/granada-atlas/pull/1 merged into `main` as `7b6982c` (owner's authorisation, 1 Nov 2026).
- "pages build and deployment" run 22 for `7b6982c`: **completed, success**.
- `main` serves `version.json` = 5.8 and `GA_BUILD = '5.8'`.
- NOT yet verified on the public URL from the Claude session: the cloud environment's network policy denies
  `ahmdklany6-ai.github.io` (proxy 403 / DNS blocked). Next session: allow that host (environment → Network access →
  Allowed domains) or have the owner hard-reload the site and check Status → build 5.8, the cream/red palette, the three
  panel tabs, a sloping section and fabric numbers above saved fabrics.

## 13. Build 5.9 (owner requests of 1 Nov 2026) — status per feature

Legend: VERIFIED = tested in this repository's browser suites with the real published data; UNVERIFIED-LIVE = implemented,
works with test stubs, but its data comes from a live external service that the Claude environment cannot reach
(network policy: only GitHub/PyPI/npm), so it has never been seen with real data; NOT DONE.

| Feature | Status | Notes |
| --- | --- | --- |
| Red colour hierarchy (ramps, stops, bus frequency, trees, noise classes, land use, neighbourhood lines over choropleth) | VERIFIED (local data layers); noise colours UNVERIFIED-LIVE | noise tiles come from MITECO SICA, reclassified in the browser |
| Separate boundary layers (municipality outer, neighbourhoods red, districts + GHSL) | VERIFIED | districts/GHSL off by default to keep the legend compact |
| Construction period investigation | VERIFIED | source gap: 39 of 101,674 footprints dated; unknown hatched; Catastro named as the better source (not connected) |
| Railways and Granada Metro, stations | UNVERIFIED-LIVE | read from the basemap's OSM vector tiles (OpenFreeMap) |
| Water-supply / wastewater / stormwater NETWORKS | NOT DONE | no open dataset reachable; layer says "not connected" |
| Mapped canals, ditches, drains (OSM) | VERIFIED | not the municipal stormwater network (stated) |
| Terrain-derived flow paths | VERIFIED | computed offline from MDT25; approximation |
| Covered Darro route | UNVERIFIED-LIVE | drawn only where OSM tags tunnel/culvert in the basemap tiles; whether the Darro segment is tagged has not been seen |
| Seasonal wind rose | UNVERIFIED-LIVE | ERA5 via Open-Meteo, fetched by the visitor's browser; tested only with synthetic stubs inside the test runner — no synthetic or cached values are shipped in `data/` |
| Rainfall means | UNVERIFIED-LIVE | as above (1991–2020 daily) |
| Historical landmarks with footprints/polygons | VERIFIED geometry (published data); Wikipedia text UNVERIFIED-LIVE | |
| Images under the linked-place paragraphs | UNVERIFIED-LIVE | the article's own Commons lead image + author/licence; otherwise "no suitable image" |
| Additional historical maps (archive research) | NOT DONE | needs internet research; existing archive unchanged |
| Print workspace (A4–A1, orientation, margins, true scale, dpi, templates with slots: maps at own scales, legend, sections, analysis cards, wind rose, rainfall chart, uploaded images, captions, reorder, preview, PDF/PNG) | VERIFIED | measured scale within 0.5 % (A3 1:5,000 → 1:5,006; A2/A4 two maps at 1:5,000 and 1:10,000) |

Next session with network access (allow archive-api.open-meteo.com, *.wikipedia.org, commons.wikimedia.org,
upload.wikimedia.org, tiles.openfreemap.org, ahmdklany6-ai.github.io): open the live site and check the wind rose and
rainfall values against an independent source (e.g. AEMET normals for Granada airport), the metro line and stations, the
Darro culvert, and the place images; then research historical maps (IGN Cartoteca, Archivo Municipal, BNE, Real
Chancillería) and connect Catastro INSPIRE construction years.

## 14. Build 5.10 (owner requests of 2 Nov 2026)

| Request | Done | Notes |
| --- | --- | --- |
| Trees smaller than people in sections | yes | cause: schematic trees were drawn in fixed PIXELS; now metres on the drawing's scale (ellipse crowns, so VE applies equally); recorded height/crown kept; missing → editable schematic 6 m / 4 m crown, dashed, "not measured" |
| Legend hidden behind the Layers panel | yes | `placeLegend()` measures the free map space from the panels actually on screen; collapses to a "Legend" button with a compact scrollable panel when space is short; returns to its place when panels close |
| Long sections unreadable | yes | Full section / Street detail at the same true scale; Fit height / Fit entire section; pan by arrows, slider, overview strip; exports take the view on screen (title states "detail a–b m of L m"; locator highlights the stretch) |
| Optional 3D view | yes | terrain from the repository's MDT25 via a local tile protocol (flat at the edge outside the 20 km square — stated); extrusions: tagged height solid, floors × 3 m lighter "ESTIMATE", no data flat; Reset view; layers/fabrics kept |
| Consistent historical image cards | yes | 4:3 frames, subgrid-aligned rows, object-fit cover, click → full image viewer with author/licence |
| Frame the historical map on Granada | yes | fits the municipal boundary once per opening; "Zoom to Granada"; "Fit historical map" explains the IGN series are national (explorer min zoom 11) |

Still unverified with live data (network policy of the build environment): Commons images in the cards, IGN historical
tiles, OpenFreeMap tiles (rail/metro/culverts), Open-Meteo wind/rain — see §13.


## 15. Build 5.11 (owner requests of 2 Nov 2026)

How it was verified: this cloud environment cannot reach the public site, Open-Meteo, Wikipedia, Overpass or OpenFreeMap
(network policy; GitHub and S3 work). Everything needing the open internet ran on a GitHub runner through
`.github/workflows/live-check.yml` (`workflow_dispatch` input `script`, or a push to a `claude/**` branch touching
`tools/verify/`): results and screenshots (base64 JPEG between `===IMG` markers) are in the job log, fetched with
`gh api repos/OWNER/REPO/actions/runs/ID/logs`. Nothing from those runs is committed except the dated data snapshots below.

| Request | Done | Cause / notes |
| --- | --- | --- |
| 3D: huge triangles when zooming in | yes | MapLibre 4 samples the ground under the map centre only when an animation starts; the 3D switch animated before any terrain tile had loaded, so the centre stayed at 0 m while Granada lies at 650–800 m. Zooming in then put the camera inside the terrain. Now the centre elevation follows the ground on every move and tile load, and the tilt waits for the tile under the centre. Verified z15–18.8, pan, rotate, 2D↔3D ×2 |
| Opaque 3D buildings, measured vs estimate | yes | opacity 1; recorded `height` = blue-grey (`palette.extrude.measured`), floors × 3 m = floor ramp; no data = flat hatch. MapLibre sinks walls 10 m below the centroid ground: footprints on > 10 m of slope may show a gap — counted in the 3D note |
| Zoom out to Spain / Mediterranean / North Africa | yes | minZoom 3, `renderWorldCopies: false`, no bounds; country borders, country and sea names in the interface language; Granada locator + study-area dots below zoom 10 (`regional.js`) |
| No walls / stretched terrain outside the DEM | yes | `gadem://` tiles composite MDT25 (inside the 20 km square) with Terrain Tiles on AWS Open Data (Terrarium, CORS open), 600 m blend; fallback: smooth 3 km ramp to a flat reference level and terrain off below zoom 9, stated in the note |
| Layers disappearing when zooming out | yes | generic: every enabled layer is drawn, summarised (buildings 50 m raster, major streets, trees 250 m cells, locator) or its panel row and legend say "not drawn in detail at this scale" with **Zoom to layer**; never removed from the legend. Checked at zooms 4.3–17.6 |
| Wind and rainfall "Failed" | yes | diagnosed from a runner: the requests work (HTTP 200, CORS *), but Open-Meteo's free tier is 600 units/min and 5,000/h **per IP**; one wind request costs ≈ 52 units, one rain request ≈ 78, so repeated reloads exhaust it (HTTP 429). Fix: closed periods → shipped snapshot `data/climate/` (`tools/build_climate.py`, retrieved 2 Nov 2026; cell 37.25, −3.50; 87,672 h; 10,958 days); live API only as fallback. A failed layer shows cause + Retry, never its legend |
| Section trees, grounding, detail | yes | same metre scale as figures/buildings (5.10); now the shared model: recorded height/crown used, otherwise the shared editable illustrative size (dashed, "schematic"); silhouettes by species type; trunks on their own ground. No balconies/materials added (no evidence in the data) |
| Historical page language | yes | `wikiSummary` always asked es.wikipedia; now the interlanguage-linked ar/he/en article (snapshot `data/ref/history_places.json`, live fallback). Articles exist for ar 5/13, he 3/13, en 6/13 places; the rest are translations of the Spanish summary in `tools/history_translations.json`, labelled "translation … AI-assisted … check the original", the Spanish original one click away; source + CC BY-SA on every text |
| Trees: sources | yes | no open municipal inventory: opendata.granada.org (CKAN, 6 datasets), datos.gob.es and Junta de Andalucía list none for Granada (2 Nov 2026). OSM refreshed (2 Nov 2026): 7,426 trees + 139 rows; 67 species/genus, 435 leaf type, 2 heights, 0 crown diameters, 0 circumferences; 2 ambiguous `diameter` tags shown, not used |
| Trees: map, 3D, card, overview | yes | card: species, form (and its basis), leaf, height, crown, trunk — "recorded" or "Unknown · illustrative estimate"; 2D crowns at true scale from zoom 15.5; 250 m overview below 13; opaque 3D trees (≤ 2,500 in view, from zoom 15). Mapped data contains no palms or columnar trees, so those forms exist in code but appear nowhere on the map |

Local tests (2 Nov 2026, this environment, software GL): `node tests/*.test.js` (incl. new `trees.test.js`, 32 checks) pass;
`ui_test_v4` (build check 5.11), `ui_test_v10` (climate/history now test the live-API fallbacks; tree colour check updated to
the olive classes), `ui_test_v11` (3D check now reads the ground directly — `queryTerrainElevation` is relative to the centre
elevation in MapLibre 4, which is why 5.10's test passed with the bug), `ui_test_v9` (panels, palette, legends) and `ui_test_v12` (new) pass. Not re-run this build: v2, v3,
v5–v8. Browser 3D frames under software GL take up to minutes — `ui_test_v12` takes `SECTIONS=1,…,8` to run parts.

Remaining limitations: building heights remain mostly floor estimates (67 tagged heights); tree sizes are illustrative for all
but two trees; MDT25 is 25 m; the ERA5 cell (~25 km) is not station data (annual mean 511 mm in the cell; not checked here against AEMET station normals);
translations of Spanish summaries are AI-assisted and should be checked by a reader of the language.

### 5.11 deployment record and live verification

- PR https://github.com/ahmdklany6-ai/granada-atlas/pull/5 squash-merged as `d2593ee`; "pages build and deployment" run
  41503101651 succeeded. A GitHub runner fetched 70 files the page uses (code, styles, MapLibre, manifest, climate, history and
  tree data) from the public URL: all byte-identical to `main` `d2593ee` (`tools/verify/live_files.py`).
- Live in a browser on the runner (real services): build 5.11 served and running; wind and rainfall load from the shipped
  snapshot with no Open-Meteo request; their legends show the statistics; the Arabic historical page shows Arabic texts and
  real Commons images (screenshot in the job log).
- Not possible on the runner: moving the map with the real basemap in software WebGL did not finish within the job limit
  (an A/B probe, `tools/verify/hang_probe.py`, showed build 5.10 freezing the same way on the runner: the runner's software WebGL, not a regression). The same files rendered in this environment with
  real OpenFreeMap tiles and glyphs fetched by the runner (`tools/verify/fetch_tiles.py`) move in 1–2 s, so the map
  screenshots of 3D, the regional view, layers, climate and sections were made locally from the verified-identical files.
- 5.12 (follow-up): the translation label and the "Original text" fold took grid rows of their own on translated place
  cards (text and image out of line); label, text and original now share the card's text row.

## 16. Build 5.13 (owner review of 3 Nov 2026)

| Item | Status | Cause / change |
| --- | --- | --- |
| 1 Vegetation colours | fixed | `ext.js` TCD_CLASSES had hard-coded bright greens. Now from `palette.canopy` = #E5E3DA / #BFB065 / #A49250 / #53461C for 1–29 / 30–59 / 60–79 / 80–100 % (thresholds unchanged); 0 % = white veil (`canopyZero`), missing (> 100) = hatched (`tcdHatch`, also in `mapcard` via `raster.missing`). One table → live raster, cards, comparison, exports, all legends (`rasterClass.canopyLegend`). 3D trees / 2D crowns: `palette.tree3d` in the same olives; `palette.trees` olive. |
| 2 Study-area marks | fixed | `fabricmark.js`: black dashed boundary (`palette.mark.boundary` #161616) over a white under-stroke, width 3; bold number above the TOP-RIGHT corner (`topRight`, `cornerLL`), moved sideways with a leader line when crowded, never hidden (map layer `text-allow-overlap` + `ignore-placement`). Used by the main map, selection, saved areas, history explorer, cards, location maps, comparison (black, differing dashes), section locator, studio squares, viewer, GIS QML (black dashed outline). |
| 3 Analysis PDF | fixed | `fabric.exportPDF` drew card maps with a title only. Now `boardPages` + `js/boardexport.js`: each map panel = map at 2× (scale bar, north, boundary, number) + legend from `card.legend` + indicators with units/estimate flags + chart (`card.chart`, same data as the page) + findings + source/date + method/limits. Identity page lists contents and what was omitted. |
| 4 Print readability | fixed | Board text ≥ 19 px at 150 dpi (≈ 9 pt), body ≈ 10.5 pt; two panels per A3 page, a single panel goes wide; empty sections omitted (option "Include empty sections", `b.pdfEmpty`). Print workspace: all text × paper factor (A4 1, A3 1.41, A2 2, A1 2.83), legend auto-sized to its slot, empty slots omitted and the others reflowed (option "Keep empty slots"). |
| 5 Blank PNOA | fixed | IGN `PNOA2024` and `PNOA2023` are in the capabilities but return a 2,203-byte plain-white JPEG over Granada (runner check 3 Nov 2026; 2022 and older have imagery). Every historical image is checked (`blankness`); PNOA falls back to the most recent flight with imagery, labelled "PNOA 2022 — …"; anything else is an explicit "Image unavailable" frame with the reason. The export waits for all images (`ensureHistory`). |
| 6 Missing area 3 | fixed (cause reproduced) | With four test areas (3 = Almanjáyar, ~3 km north) build 5.12's location map showed 1, 2, 4: it was always framed on a 3.6 km square around the open area, and areas outside the frame were not drawn or listed. Now "Show all areas" (default on) frames every saved area; off, the page says which areas lie outside. The main map could also drop a colliding number (MapLibre collision) and canvas exports could push one off the frame — both removed. |

## 17. Build 5.14 (owner request of 3 Nov 2026) — current study area in red on the locator

The owner asked for one exception to the 5.13 black-mark rule, on the analysis-page **location map only**:

| Item | Change |
| --- | --- |
| Current study area | `fabric.js` `LOC_CUR` = red `#992B2A` (`palette.red`), dashed `[11, 6]`, width 4.2 (others 2.2); its number red and larger (`LOC_NUM` 30 px vs `fabricStyle.NUM` 22), still just above the top-right corner and drawn first so it keeps its corner. |
| Other saved areas | unchanged: black dashes (`palette.mark.boundary`) over a white under-stroke, black numbers (`palette.mark.number`, now passed explicitly). |
| Interiors | the 6 % red tint inside the current area was removed — every interior is transparent. |
| Legend | "Current study area" (red dashed swatch) / "Other study areas" (black dashed swatch), `v13.locCurrent` / `v13.locOthers` in `js/i18n_v13.js` (ar / he / en). Generated from the same `locLegend()` the map uses. |
| Where | the page locator (`drawLoc`), its enlarged viewer (same style; framed on every saved area via the new `viewer.map({ fitRings })`), the viewer's PNG / PDF exports and the analysis-board PDF. `mapcard.js` now passes a per-number `color` to `fabricStyle.numberAt`. |
| Not changed | the main map, cards, comparison, sections, studio squares and every thematic layer colour keep the 5.13 marks and palette. |

Test: `python3 tests/ui_test_v13.py` (locator in en / ar / he, viewer, PNG / PDF exports, board PDF; spies on `fabricStyle.strokeRing` / `numberAt` per canvas and counts #992B2A pixels in the outputs).

## 18. Build 5.15 (owner requests of 3 Nov 2026)

### A. One card format for every analysis map and export
Order, always under the map and never beside it: **title → map → legend → key indicators → chart → short interpretation →
source and method**. One renderer, `GA.boardExport.card` / `cardNeeds` (`js/boardexport.js`), is used by:

| Where | Change |
| --- | --- |
| Analysis PDF / section PNGs (`fabric.boardPages`) | The single-card "wide" page (map + sidebar, the construction-period page) is gone. Cards flow across consecutive map sections, two per A3 page; the page title lists the sections on it and each card carries a small section kicker. One export-wide metric set (`boardMetrics`): one column width, one title band, one map height for every card **and** the location map, so maps in a row share top and bottom edges and every map has the same size. A card that would run past the foot is drawn in compact form (fewer finding / method lines) — never clipped. A section PNG stacks all its pages. |
| Identity page | Location map as a card (title, map, legend, "outside the frame" note, source) in column 1; the area's rationale, key indicators and contents as a text card in column 2. |
| Enlarged viewer PNG / PDF (`viewer.composed`) | Same card at 1800 px (text × 1.5). |
| Single-card PNG (`app.exportCardPNG`) | Same card; the map keeps its exact true-scale size. |
| Print workspace (`printlayout.js`) | Slot titles above their item; a map's legend is drawn directly under the map in columns (`legendUnder`); a separate legend slot is dropped when the page has a map (the others reflow); default slots: map only. |
| Analysis page (CSS) | Card titles have a fixed two-line band so maps in a grid row align; legend, indicators, chart, findings, source / method stay under each map. |

Not changed (their own poster formats, by design): the Comparison board (`compare.js` — panels are already title → map →
legend → findings), the Exercise 1.3 Miro sheets (`ex13.js`) and the Studio climate board.

Tests: `tests/ui_test_v14.py` (section A: board in en / ar / he — at most two cards per page, one map size, rows aligned,
nothing past the foot, a single card keeps the card format, reading-start side; the real PDF is rasterised; viewer card).
`tests/ui_test_v10.py` updated for the print workspace's default (no legend slot).

### B. Historical Maps page
**Built-up extent per period** (`data/ref/history_extents.json`, built by `tools/build_history_extras.py`; the selected
layer maps to ONE outline or to an explicit "no reliable boundary"; the map source is replaced on every switch, never
accumulated). Red `#992B2A`: dashed = approximate reconstruction from a map / photograph, solid = GHSL. The legend box
shows the selected layer's own date range, the outline's date, method, area and source, and states that the thin black
line is today's administrative municipal boundary, not the historical city.

| Layer | Outline | Source and method |
| --- | --- | --- |
| Minutas 1870–1950 | none | Granada sheets dated 1895 (GetFeatureInfo): the city is a hatched mass on incomplete, misaligned sheets — not traceable. |
| MTN50 1st ed. 1875–1968 | 1932 | Sheet 1009 "Granada" (1932; south edge on 1026 "Padul", 1931): urban fill extracted by colour, merged across streets (`tools/hist_extent_mapfill.py`). Approximate. |
| MTN50 drafts 1910–1970 | 1910–1970 (undated) | Same method on the "catastrones" sheet 1009 — edition year "sin datos", so the range is shown, no year invented. |
| AMS 1956–1957 | 1956–1957 | Traced by hand on the orthophoto (`tools/hist_extent_ams56_trace.py`, ~50–100 m). Approximate. |
| 1973–1986, 1981–1986, 1997–1998, 1997–2003, PNOA 2004–2024 | GHSL 1975 / 1990 / 2000 / 2015 / 2020 | JRC GHS-BUILT-S R2023A, 100 m: cells ≥ 20 % built, contiguous with the historic centre, holes filled (`tools/hist_extent_ghsl.py`). 1975/1990/2000 from Landsat of that time; 2015/2020 modelled by GHSL from 2014/2018 observations (said in the legend). Where the epoch is not the layer's date, the legend says "nearest documented epoch". Crosses the municipal line where the city spread. |
| MTN25 1975–2003 | none | Sheet edition year not recorded here. |

Raw inputs (GHSL tiles, WMS snapshots, GetFeatureInfo dates, Commons candidates) come from
`tools/verify/hist_extent_fetch.py` on the GitHub runner (job log only; nothing private committed).

**Images in the landmark popups** (`data/ref/place_images.json`): image above the description, with a Historical /
Present-day tag, caption (ar / he / en), date (c. / before / range), author, licence and Wikimedia Commons link; click →
the image viewer at 1600 px. Layers before 1990 prefer the historical image, recent layers the present-day one. 7 places
have a dated historical image (Rijksmuseum albumen prints of the Alhambra, Generalife and Albaicín c. 1850–1900; Doré's
Sacromonte engraving, 1874; Laurent's cathedral nave, before 1886, and Plaza Nueva, c. 1871); the rest have only the
article's present-day image (labelled). Almanjáyar has none (its page image is a metro stop not tied to the neighbourhood)
→ clean note. A failing image is replaced by a note (never a broken image). Popups are capped in height and sit above the
map controls on phones. Rejected candidate: the "Spain (1895)" book image for the Alcaicería (subject not stated).

Tests: `tests/ui_test_v14.py` sections B/C (data integrity; every switch leaves exactly one or zero outlines and updates
the period; 13 popups per language at 1440 / 820 / 390 px; viewer; broken-image fallback; no overflow).
Live: `tools/verify/live_515.py` (workflow_dispatch `script=live_515.py`, parts a = board, b = history).

## 19. Build 5.16 — Exercise 1.3 City Identity Card (owner request of 3 Nov 2026)

`js/ex13.js` was rebuilt. It draws six A3 **portrait** pages (identity + 01–05) from processed layers in `data/ex13/`
(built by `tools/build_ex13.py`; raw inputs from `tools/verify/ex13_fetch.py` on the GitHub runner;
independent checks in `tools/check_ex13.py` → `data/ex13/checks.json`). The brief attachment was not received in
this session; the requirements came from the owner's message and §6.

**Shared frame, stored once** (`data/ex13/frame.json`): EPSG:25830 x 440750–450750, y 4110000–4120000 (10 × 10 km), map
250 mm → 1:40,000, grid north. Chosen because it holds 98.7 % of the municipality's built-up
surface (GHSL 2020); 15 km would add the last 1.3 % at 1:60,000, where footprints are unreadable. Every layer is
anchored to this corner; nothing is auto-fitted (test: same map box on all five pages, deterministic redraw).

**Page layout** (same on every page): number + title + question above; 250 mm square map with north arrow, scale bar
and scale; legend under the map (swatches = `GA.palette.ex13` arrays used by the map; numeric ranges and units);
indicators + small stacked chart; one sentence (generated from the data, replaceable by the students' own); sources,
data year, units and limitations; footer with the frame coordinates. Numbers in Arabic/Hebrew are wrapped in LRM marks
(Chrome's canvas ignores isolate/embedding controls); open-ended classes use words in RTL ("more than", "below").

| Map | Data (kind) | Representation | Key results |
| --- | --- | --- | --- |
| 01 Density | JRC GHS-POP R2023A 2020, 100 m — cells are **counts** (checked), density = count ÷ 0.01 km² (equal-area). **Modelled.** | 100 m cells, 6 classes 0–1,000 … > 30,000 residents/km² | 325,935 residents in the frame; peak 39,785/km²; 64.2 % above 10,000/km²; inside the municipality +4.0 % vs Padrón 2020 (233,648) |
| 02 Morphology | OSM buildings (23 Oct 2026) 4 m raster; gap check GHS-BUILT-S 2020 | figure-ground, probable gaps hatched (GHSL ≥ 25 % built, OSM < 5 %) | coverage 10.9 %; 94 gap cells (0.94 km²); agreement 96.0 % |
| 03 City centre | OSM shops, food & drink, banks/pharmacies/post, markets (Overpass 3 Nov 2026); 21 duplicates removed; no coordinate stacks | quartic KDE r = 300 m, 50 m grid, smooth bands (100–≥ 2,000 places/km²), peaks C1–C6 | C1 Centro–Sagrario 2,776/km² (563 places ≤ 300 m), inside the 1932 city; C2 Armilla (outside the municipality) 53 % of C1; Overture cross-check r = 0.97 |
| 04 Climate | Landsat 8/9 C2 L2 ST_B10 (USGS), 29 clear scenes JJA 2024–2026 ≈ 11:50 local, QA_PIXEL masking, ≥ 27 obs/pixel. **Land surface, not air.** | 90 m blocks (native 100 m), 7 classes < 40 … ≥ 51 °C; NDVI ≥ 0.4 outline | median 44.8 °C; dense built 47.8 °C; vegetated 40.9 °C; bare unbuilt land 48.4 °C (hottest) |
| 05 Human dimension | OSM squares/pedestrian areas, parks + named public gardens ≥ 1,000 m², markets, cafés, playgrounds, libraries/community centres; GHS-POP for reach | symbols + areas; inhabited cells > 300 m from a square/park/market in pale blue | 91.9 % of modelled residents within 300 m (straight line); opportunities, **not** observed presence; no pedestrian counts; bus timetable not used (licence not stated) |

**Identity page** (5.17: the population date is localised): Hebrew / English / Spanish names, country, editable student names (red "not entered yet" until typed —
never invented), population 233,975 (INE Padrón, 1 Jan 2025, via Wikidata Q8810), area 88.02 km²
(published; our OSM boundary 88.19 km²), density 2,658/km²; the unit is the **municipality
(INE 18087)**, stated, and kept apart from the frame (≈ 326,000 modelled residents). 16 km locator with the frame;
synthesis + research question (generated, editable).

**Documented historic core**: the official Conjunto Histórico (BIC) boundary is not available as open data here and OSM
maps UNESCO property 314 only as a site (Alhambra and Generalife outlines, Albaicín as a point). The centre map compares
with the built-up city on the 1932 MTN50 sheet (approximate reconstruction, §18) and draws the UNESCO components.

**Cross-checks** (`checks.json`): population area-weighted vs cell centres 0.07 %; coverage vector 10.89 % vs raster
10.9 %; C1 kernel direct 2775 vs grid 2776; Plaza Nueva LST raw 43.6 °C vs build
43.6 °C; reach nearest-distance 91.82 % vs buffer 91.9 %. The LST grid orientation was checked against
building coverage (r = 0.15 normal vs −0.18 transposed; NDVI vs coverage −0.51).

**Exports**: combined PDF (6 × A3 portrait), one PNG per page (2339 × 3307 px, 200 dpi) singly or as a ZIP, GIS ZIP
(10 GeoJSON layers in EPSG:4326 + README with sources/licences: GHSL CC BY 4.0, OSM ODbL, Landsat public domain).
Exports are recorded as "exported"; "Uploaded to Miro" is confirmed by hand (`GA.submission`).

Not changed: OSM building data itself (the figure-ground uses the existing 4 m raster). Tests: `tests/ui_test_v15.py`;
`ui_test_v3.py` / `ui_test_v8.py` updated (1:40,000; only student names can be missing).


## 20. Build 5.18 — print layout: no pixelation at 1:50,000, "Map only" template (owner request of 3 Nov 2026)

### Pixelation at 1:50,000 — reproduced, two causes
Reproduced with `compose()` in the test browser (A3 / A1 landscape, 150 / 300 dpi, 1:5,000 / 1:10,000 / 1:50,000) and an
instrumented `maplibregl.Map` (requested pixel ratio, container, the canvas really created, the visible layers):

| Cause | Evidence | Fix |
| --- | --- | --- |
| **Layer content (scale-dependent, the visible one).** A print map at 1:50,000 renders at zoom ≈ 12.2; below `LITE_Z` (12.5) buildings are the **50 m summary raster** `ly-bld_floors-ov` (`raster-resampling: nearest`) — one 1 mm square per 50 m cell on paper. | Edge profile of the map has a strong spectral peak at the 50 m period: 26–65 × the background before, 1.1–2.1 after. | `layers.js` `printPrepare(z)` + `printStyle(style, z)`: when a print map renders below 12.5, the raster is hidden and the simplified 1 m footprints (`buildings_lite`, citywide) are drawn with the same class colours; their interactive cross-fade (opacity 0 below 12.5) is replaced by the layer's own opacity. Legend unchanged (same classes). The export message says so. |
| **Resolution cap (every scale, hidden).** MapLibre 4.7's default `maxCanvasSize` is 4096 × 4096: it silently lowered the pixel ratio (A1: canvas 4096 px for a 4825 px frame → ≈ 127 dpi; A3 300 dpi → ≈ 262 dpi) while the footer reported the requested dpi; the page was also capped at 40 Mpx (A1 300 dpi → 225 dpi), and the map was stretched into its frame with smoothing. | Spy: canvas `[4096, 1849]` for css `[3088, 1394]` × 1.5625. | `printlayout.js` `renderMap`: renders the frame at **exactly** its page-pixel size. `maxCanvasSize` = the GPU limit (min of MAX_TEXTURE_SIZE, MAX_RENDERBUFFER_SIZE, MAX_VIEWPORT_DIMS, ≤ 16384); when the frame needs more, it is rendered in overlapping tiles (96 CSS px overlap, containers in multiples of 96 CSS px so every offset is a whole device pixel) at the same zoom and stitched 1:1. A canvas smaller than requested (driver) → smaller tiles, never a lower dpi. The page canvas is probed (write + read a pixel at the far corner) instead of a fixed cap; only a browser that cannot hold it (e.g. iOS Safari ≈ 16.7 Mpx) lowers the dpi, and then the footer, the message and `pl.dpiCapped` say so. The map image is drawn at whole-pixel positions without resampling. |

Scale: re-measured with MapLibre's own `unproject` on the rendered map (ground metres per CSS px × frame width) —
1:5,006 / 1:10,012 / 1:50,062–50,063 for 1:5,000 / 1:10,000 / 1:50,000; the scale bar is drawn from the nominal scale and
its length agrees with the measured one within 0.6 % (tested). Footer "resolution" line and message: the real map dpi
(`wPx ÷ frame width in inches`) and the number of render tiles.

Results in this environment (SwiftShader, GL limit 8192): A1 landscape 300 dpi → page 9933 × 7016 px (300 dpi, was 225),
map 300 dpi in 2 tiles; A3 300 dpi → map 300 dpi in one 5400 px canvas (was clamped to 4095). On a desktop GPU (limit
16384) most frames fit one canvas. Seams checked at 100 % (no offset or doubled features). Text labels in the test
container are stubbed (no glyphs), so label placement across a tile seam has not been seen rendered; tiles overlap by
96 CSS px so labels near a seam are placed with the same neighbours in both tiles.

### "Map only (no legend or info)" template
`st.template = 'maponly'` (`pl.tpl.maponly`, ar / he / en in `js/i18n_v16.js`): the page holds the map alone, filling the
paper inside the margins — no title, legend, text, sources, footer or logos. Its own scale (`st.mo.denom`, default
1:50,000) and three toggles, default on: north arrow, scale bar, study-area boundaries and numbers (off hides the
`saved-areas*`, `sel-*`, `fabric-no`, `measure-line` layers in the print map only). PNG and PDF, A4–A1, both orientations,
same full-resolution renderer. File name `granada_atlas_map_1-<scale>_<paper>_<orientation>`.

**Saved in the browser**: all print options (paper, orientation, margin, dpi, title, subtitle, template, slots with their
scales and captions, map-only options) persist in `localStorage['granada-atlas.print.v1']`; uploaded images are not stored
(their slots come back empty).

Test: `tests/ui_test_v16.py` (≈ 15 min): A3 / A1, 150 / 300 dpi, 1:5,000–1:50,000 — page and map at the requested dpi, no
clamped map canvas, sharpness vs a 2× down/up cycle ≥ 0.9 (upscaled ≈ 0.7), no 50 m periodicity, measured scale ± 0.5 %,
scale bar = measured scale, PDF embeds the full-size page; map only — page = map, white margins, no text except the scale
bar / north arrow, toggles, A4–A1 both orientations PNG / PDF, labels ar / he / en, options restored after reload.

## 21. Build 5.19 — print layout up to 700 dpi (owner request of 4 Nov 2026)

**Request**: 400 / 500 / 600 / 700 dpi besides 150 / 200 / 300, every paper size, both orientations, PDF and PNG, "Map only"
included; the chosen dpi must be the real dpi; render in tiles within browser limits, matching edges, labels placed once,
no giant canvas; memory freed per tile; progress, Cancel; wait for tiles; exact scale; warn before very large exports.

**How** (`js/printlayout.js`, `js/pdf.js` `buildStrips`, new `js/pngstream.js`, strings `js/i18n_v17.js`):
- `plan()` lays the page out once (legend sizes, map frames in whole page pixels, section image), then the page is painted in
  full-width **strips** (≤ 24 Mpx each, a multiple of 16 rows, never taller than a map region). Text, legend and frames are
  redrawn in each strip (the canvas clips them); each strip goes to a sink and is freed. No canvas ever holds the page
  (A1 at 700 dpi = 23,150 × 16,370 px = 379 Mpx).
- `mapRenderer()`: one offscreen MapLibre map per map frame, reused for every region; container = largest region + 192 CSS px
  overlap on every side, in multiples of 96 CSS px (whole device pixels at any integer dpi); all regions share one pixel grid
  (same zoom, centre offsets in exact CSS px), so neighbours meet without resampling. Region ≤ GPU limit (min of
  MAX_TEXTURE_SIZE, renderbuffer, viewport; capped at 8192). Each region is captured only after `settle()`: a frame drawn with
  style, sources and tiles loaded, checked twice a frame apart (polled — waiting for MapLibre's `idle` event stalled for 180 s
  per region when a move needed nothing new). Tiles not loaded within 3 min → the export stops with that reason.
- **Labels at seams**: MapLibre places labels per viewport, so labels cannot be "placed once" for a frame larger than one GPU
  canvas. Mitigation + proof: the 192 px overlap means labels near a seam are placed with the same neighbours in both
  regions, and after every region the labels placed in each shared seam band (`queryRenderedFeatures` on the symbol layers)
  are compared with the neighbouring region's; the export message reports "Labels at tile edges match (n checked)" or names
  the edges where a label differs. In this test container glyphs are stubbed (no labels render), so the check is only
  meaningful with real fonts — see the real-basemap run below.
- **PDF** (`pdf.buildStrips`): one JPEG (q 0.92) per strip, placed at exactly the chosen ppi; each strip carries 16 extra rows
  that the next strip covers (no hairline between images in viewers); the file is a Blob of parts (no single byte array).
- **PNG** (`pngStream`): rows streamed through `CompressionStream('deflate')` into IDAT chunks (RGB, 8 bit) — any page size;
  a browser without CompressionStream gets an explicit "use PDF" message. Unit test `tests/pngstream.test.js`.
- **Never a lower dpi**: `effDpi()` returns the requested dpi; the footer resolution line and the message state it. A device
  whose GPU cannot hold one region (+ overlap) at that dpi, or a canvas the browser refuses, stops the export with the
  reason (`v17.gpuSmall`, `v17.canvasRefused`).
- **UI**: dpi 150–700; progress "Rendering: tile i of n (strip s of S)…"; Cancel (no file; offscreen maps removed); above
  100 Mpx a warning with the page size, estimated MB and minutes, "Don't ask again" (saved in
  `localStorage['granada-atlas.print.v1'].noLargeWarn`) and a "Warn before very large exports" checkbox to turn it back on.
- **PDF geometry**: the strip images' pixel grid is scaled to the exact paper size (Wpt / Wpx, Hpt / Hpx — paper sizes are not
  whole pixels, so this differs from 72 / dpi by < 0.01 %): a viewer at the chosen dpi maps each image pixel onto one device
  pixel. Placing strips at exactly 72 / dpi made `pdftoppm` resample by 3,508 → 3,507.9 rows and softened the raster
  (sharpness 0.90 vs 1.02 on the embedded pixels); `pdfimages -list` reports the chosen ppi either way.

**Results** (this environment, SwiftShader software GL; a desktop GPU is several times faster):

| Export (landscape) | Page px | Strips | Map regions | PDF size | Time |
| --- | --- | --- | --- | --- | --- |
| A2 600 dpi 1:50,000 / 1:10,000 | 14,031 × 9,921 | 6 | 15 | 7.4 / 9.1 MB | 80 / 105 s |
| A2 700 dpi 1:50,000 / 1:10,000 | 16,370 × 11,575 | 8 | 20 | 9.2 / 11.0 MB | 122 / 149 s |
| A1 600 dpi 1:50,000 / 1:10,000 | 19,866 × 14,031 | 12 | 32 | 9.6 / 14.3 MB | 129 / 197 s |
| A1 700 dpi 1:50,000 / 1:10,000 | 23,177 × 16,370 | 16 | 55 | 12.0 / 17.4 MB | 197 / 280 s |

Every strip image is at the chosen ppi; measured scale 1:50,061 / 1:10,012; the 16 rows each pair of strips renders twice
are the same picture (mean difference 0.02–0.05 of 255, i.e. JPEG noise); no step across any tile edge in 100 % crops; no
blank region. With the **real OpenFreeMap basemap and label fonts** (tiles z12–14 and glyphs fetched on a GitHub runner by
`tools/verify/fetch_tiles_print.py`, served locally to the identical code) A2 600 dpi at 1:50,000 and 1:10,000 report
"Labels at tile edges match (22 edges checked)"; 100 % crops across a strip seam through "SAN MATÍAS" and a column seam in
the centre show whole, single labels.

**Live verification**: the runner's software WebGL cannot render the page with the real basemap (5.18's `live_518.py`
waited 75 min in boot — same as §15), so the live check is `tools/verify/live_files.py` (every file the public page loads
byte-identical to `main`) plus the real-basemap render above made locally from those same files.

**Not done / limits**: labels are checked and reported at seams, not forced (MapLibre has no global placement across separate
canvases); the check needs a feature's layer + properties to identify it. PNG pages above a few hundred megapixels open
slowly or not at all in many viewers (the warning says so; PDF recommended). Strip height (24 Mpx) and the 8192 px
region cap bound memory to ≈ 100 MB (strip) + ≈ 256 MB (GPU canvas).

Tests: `tests/ui_test_v17.py` (≈ 45 min here; `QUICK=1` A2 600 dpi only, `CASES=` picks exports), `tests/pngstream.test.js`;
`ui_test_v16.py`, `ui_test_v10.py`, `ui_test_v4.py` and the node tests pass.

**5.19 deployment record**: `main` `622616e`; "pages build and deployment" run 41771170217 succeeded; live-check run
41771256706 (`live_files.py` on a GitHub runner): 78 files the public page loads byte-identical to `main` `622616e`
(incl. `js/pngstream.js`, `js/i18n_v17.js`, `version.json` = 5.19).

## 22. Build 5.20 — "Essentials: southern axis" layers (owner request of 8 Nov 2026)

**Request** (from the team's research on the southern metro and the Escúzar accelerator): add the train line and the
"factory" to the site as essential layers that are on as soon as the site opens.

**What** (`js/layers_south.js`, strings `js/i18n_v18.js`, colours `palette.south`, data `tools/build_south_axis.py`):
- Group `south` ("Essentials: southern axis"), first in `GROUPS` (`js/app.js`); three layers with `def.on: true`, so they are on
  for a first visit and for returning visitors whose saved layer state predates 5.20 (new ids get their defaults and go on top
  of the drawing order; a visitor who switches them off keeps that choice).
- `south_metro` — the metro line 1 extension as mapped in OSM while under construction (one track, 4,719 m), the current
  end (Armilla station node) and the end of the new track (Las Gabias, Plaza Estación de Tranvías). Stations are not in OSM
  yet → not drawn (legend says so). Re-run the tool when they are mapped / the line opens.
- `tram_1931` — the Granada–Gabia tram traced from the IGN MTN50 1st edition sheet 1026 (1931) + the two printed stations;
  approximate (±100 m). An earlier draft mistook the straight tree-lined Carretera de Alhama for the tram; the 1931 map
  settled it (the tram runs further north, past the south edge of Churriana).
- `escuzar_pole` — CITAI estate outline (393 ha), IFMIF-DONES (UGR-DONES plot only), Lidl, Amazon, Knauf plots with the
  operators' announced figures in the popups, Escúzar village (826, INE 2025) and the 10.7 km straight-line gap from the
  metro terminus. "Show on the map" / "Show the whole axis" buttons in each layer row.
- **MapLibre 4.7.1 gotcha**: a `symbol` layer with `symbol-placement: 'line-center'` (used for a "10.7 km" label on the gap
  line) made every tile of its GeoJSON source come out empty in the test browser — all features sharing that source vanished
  (popups and fills too). The label was removed (the distance is in the legend) and the Escúzar features use four small
  sources (estate, plots, village, gap). Do not add `line-center` labels to these sources without re-running
  `tests/ui_test_v18.py`.

**Tests**: `tests/ui_test_v18.py` (data + manifest, on at first visit and for an old save, group first, panels closed,
paint = legend = palette, legends ar/he/en, fit, popups) passes; `ui_test_v4.py` (build agreement), `ui_test_v9.py`,
`ui_test_v10.py`, `ui_test_v11.py` and the node tests pass.

**Open**: the seven station positions (add when mapped or published); the CTAGR bus line 0256C (2 runs each way on weekdays,
timetable from 6 Oct 2025) is cited in the research notes but not drawn; no isochrones yet.

## 23. Build 5.21 — "Southern axis" page with the two research boards (owner request of 8 Nov 2026)

The owner wanted the two boards made in the research chat (Escúzar estate / accelerator; metro 2026 vs the 1931 tram)
"as they are" on the site. New page `#/south` (`js/south_page.js`, nav button `v19.nav` "محور الجنوب", strings
`js/i18n_v19.js`, styles `.sb-*` in `css/app.css`): each board full width in the interface language
(`data/boards/south_<escuzar|metro_tram>_<ar|he|en>.jpg`, 4200 px wide), Open large (`GA.viewer.image`), Download image,
Show on the map (closes the page, switches the board's layers on, fits the axis). The Arabic boards are the originals;
Hebrew and English are the same pages with translated strings (`tools/boards/boards_i18n.py`); how the backgrounds were
fetched is in `tools/boards/README.md`. Board images are static: if the data changes (stations mapped, metro opened),
re-render them. Test: `tests/ui_test_v19.py`; `ui_test_v4.py` (1024 px nav, build agreement), `ui_test_v18.py`, node tests pass.

## 24. Build 5.22 — Exercise 1.3 morphology in an artistic map language (owner request of 8 Nov 2026)

The owner wanted the Exercise 1.3 maps "more artistic than architectural, simple, readable at a glance", each map with
its own language, and maps that can be played like a GIF (each layer lit alone, then built up one after another) with
a click on a legend item to highlight it. Several rounds of previews (private artifacts, not in the repo) led to the
morphology map as a **notation on a 250 m grid**; the owner approved it ("put it on the site"). The other four maps
are still architectural; the centre map is the next one to design (owner: grey base with white streets, a line grid,
the centre shown through a second map such as the aerial photo).

- Switch **Map language: Architectural / Artistic** in the 02 Morphology box of `#/ex13`; saved per project in
  `ex13.maps.morphology.style` (`'arch'` default, `'art'`). Map, legend, bar chart, sentence, limits and every export
  (page PNG, PDF, PNG ZIP) follow it. Switching back restores the figure-ground map unchanged.
- `js/ex13_art.js` (`GA.ex13art`): reads the same 4 m figure-ground raster at its own pixels (nearest, so the count does
  not depend on browser resampling) → built share per 250 m cell (40 × 40) → tone: sparse < 15 %, medium 15–35 %,
  compact > 35 %; a solid dark-brown line (palette `ex13art.edge` = wine #452928, 3.6 px per 1000 px) around contiguous
  compact cells; OSM squares / pedestrian areas as a blue lattice; real footprints underneath at 7 %; municipality
  line. Shares of the built area: 14.6 % sparse · 44.5 % medium · 41.0 % compact (338 / 310 / 183 cells). Data gaps are
  not drawn in this version; the limits line says so and gives their area. Colours: `GA.palette.ex13art`.
- Owner decisions during the rounds: no probable-gap layer, no street direction, no small-building / large-block
  symbols, no green in morphology; edge line solid (not dashed), dark brown, medium width.
- **Layer player** under the morphology preview (artistic only): Play layers (each layer alone 1.6 s with the others at
  10 %, then built up 0.9 s per layer, then all 2.8 s, loops), All, and one button per layer (click = highlight, click
  again = all). **PNG per layer (ZIP)** in the large viewer: one A3 page per layer (that layer full, others faint) + the
  whole map, for Miro or to assemble a GIF by hand. There is no animated GIF export yet.
- Strings `js/i18n_v20.js` (ar / he / en). Test: `tests/ui_test_v20.py`; `ui_test_v15.py`, `ui_test_v4.py` and node
  tests pass.

## 25. Build 5.23 — Exercise 1.3 city centre in the artistic map language (owner request of 8 Nov 2026)

After previews (aerial "window", animated grid of tiles, municipality-only and city-only cuts) the owner approved:
a 500 m grid over the **whole** map (stronger lines and dark dots inside Granada, light outside), the whole frame shown
with **built-up Granada at full strength and its surroundings faded**, and the centre as **black-and-white aerial
squares** that fade in one after another, densest first; crosses on the corners of the centre squares; peaks C1–C6 inside
Granada; Albaicín and Alhambra for orientation. No circles, no belt of intermediate cells (both rejected).

- Switch **Map language** now in both 02 Morphology and 03 City centre; saved per topic (`ex13.maps.<topic>.style`).
- Assets (built once, in the repo): `tools/build_ex13_art.py` → `data/ex13/art/centre_base.jpg` (grey street map of the
  frame: tones by built share smoothed over 250 m, OSM footprints, parks lighter, every OSM street white),
  `centre_aerial.jpg` (PNOA orthophoto from the IGN WMS, CC BY 4.0, grayscale + contrast, main streets white),
  `centre_city.png` / `centre_edge.png` (built city = smoothed built share ≥ 12 % inside the municipality, largest piece,
  19.6 km²), `centre_art.json` (18 squares of 500 m whose kernel reaches ≥ 500 places/km² and touch the city; method and
  sources). C2 (Armilla) is outside the municipality and is not drawn — said in the limits line. Re-run the tool if the
  frame, buildings, streets or kernel change. `dataVersion` bumped.
- `js/ex13_art.js`: `loadCentre`, `drawCentre(ctx, D, x, y, S, {focus | upTo, t})`, `centreLegend`, `keys(topic)`,
  `ready(topic)`. Legend items gained `patch` (image swatch) and `cross` (+ optional text) in `ex13.legend()`.
- The preview **player** is now generic (one per artistic topic) and draws straight into the preview's map box, so
  squares fade in smoothly; PNG per layer (ZIP) works for both topics.
- Strings `js/i18n_v21.js`. Tests: `tests/ui_test_v21.py`; `ui_test_v20.py` updated (per-topic radio names);
  `ui_test_v15.py`, `ui_test_v4.py`, node tests pass.

## 26. Build 5.24 — Exercise 1.3 density in the artistic map language (owner request of 8 Nov 2026)

Approved after previews (red needles on a line drawing; 200 m simplified version rejected — "back as it was"; then a
clearer angle, distinct colours, a top view beside the map, the grid over the whole map):
- One needle per inhabited 100 m GHS-POP cell inside the frame (6,558), length ∝ residents/km² (250 px per 40,000 per
  1000 px of map; the red reference needle = 10,000), coloured by class with `palette.ex13art.needles` = blue-grey,
  blue-deep, khaki, red, dark brown at 5,000 / 10,000 / 20,000 / 30,000 (`needleBreaks`); needles outside built-up
  Granada (the centre's city shape) at 30 %.
- View from the south-west across the city's NW–SE axis (`OB` in `js/ex13_art.js`: x' = 20 + 0.72x + 0.42y,
  y' = 330 + 0.5y per 1000 px); the scale bar is east–west only and says so; north arrow along the view; the standard
  north/scale of `drawMap` is skipped for this page only. Ground: 500 m grid over the whole map, main streets,
  municipality, city edge. Labels: tallest needle (39,785/km²), Albaicín, Alhambra.
- **Top view** of the same cells (each GHS-POP cell as its own quadrilateral — the grid is not aligned with UTM) under
  the map beside the legend (20 % of the map width so the A3 page fits; `cv.__layout.top`); it follows the player.
- Bar "Residents by density class" in the needle colours (no separate key — the legend names them).
- Strings `js/i18n_v22.js`. Test `tests/ui_test_v22.py`; v21, v20, v15, v4 and node tests pass.

## 27. Build 5.25 — Atlas shell: interactive research platform (owner request of 8 Nov 2026)

Restructure (not a rebuild) of the opening view into a full-screen research map driven by WHERE × WHAT.
- **Shell** (`js/atlas.js`, `GA.atlas`; CSS block "5.25 atlas" in `css/app.css`; strings `js/i18n_v23.js`):
  `body.atlas`, one slim bar with a ☰ (`#atl-burger`); the sidebar `#atl-side` (opens from the ☰ side — right in
  ar/he, left in en) holds accordion sections: Research requirements · Study areas · Layers · Historical maps ·
  Tools & pages · Display · Export. Reused, not duplicated: the old header navigation `#tb-nav` (every page and tool
  button) is *moved* into "Tools & pages", `#lang` into Display, and the whole Layers panel `#panel-layers` (groups,
  checkboxes, opacity, legends, search) into "Layers"; `GA.panels.set('layers')` now opens that section. New:
  "Reset layers" (every layer back to its `def.on` / `def.opacity`) and "Restore topic default". The Analysis and
  Study-area panels still exist and open from the sidebar. The old panel tabs / phone bar are hidden in this shell.
- **WHERE**: `GA.atlas.setArea('city'|'factory'|'metro')` — smooth `fitBounds` (padded clear of the panel), real
  boundary highlighted (factory: `data/vec/escuzar_pole.json`, 393 ha; metro: line 1 southern extension track
  `data/vec/south_metro.json` with a 600 m corridor drawn as an exact canvas stroke buffer per OSM piece), outside
  faded, markers `.atl-mk-factory` / `.atl-mk-metro`, "Back to Granada" `#atl-back`. No page reload.
- **WHAT**: the five research requirements = the five Exercise 1.3 topics (density / overcrowding, morphology, city
  centre ("Centro"), climate, human scale) — an assumption, because the brief was not attached; the two topics the
  owner named fit it. `GA.atlas.setTopic(k)` adds map layers built from `data/ex13/*` (same data, same palette classes
  as the A3 pages), veils the rest (never removes it), reveals the layer groups one by one (map-renderer opacity
  transitions; `prefers-reduced-motion` respected), updates the panel. WHERE and WHAT are independent: switching
  topic keeps the zoom; switching area keeps the topic.
- **Panel** `#atl-panel` (bottom-left; a bottom sheet under 700 px; collapsible without turning the analysis off):
  topic, question, area intro, indicators, legend generated from the palette classes and data breaks, sources,
  replay. City indicators = the audited frame values; **metro-corridor indicators are computed live** from the same
  grids/points (residents, peak density, share > 10,000/km², built coverage from the figure-ground raster, places by
  category, nearest centre peak, median LST, share ≥ 47 °C, residents beyond 300 m of a meeting place). Test v23
  cross-checks residents and places with shapely.
- **Factory: no analysis data.** The Escúzar estate lies 8.9–13 km outside the 10 × 10 km frame and outside the
  20 km OSM extract, so every topic shows "No data for this area", what is missing and how to add it (a second frame
  through `tools/verify/ex13_fetch.py` + `tools/build_ex13.py`). Nothing is estimated.
- **City animation**: no GIF exists in the project; the opening animation plays the documented built-up extents from
  `data/ref/history_extents.json` (MTN50 1932, AMS 1956, GHSL 1975–2020) with their dates — real temporal data only.
- Open: factory frame data; metro station positions are not mapped (only the track); the brief for the five
  requirements should be checked against the assumption above.
- Shell behaviour worth knowing: opening a floating panel or any page closes the ☰ menu; under 1000 px the menu and the
  side panels show one at a time; the atlas panel folds to its title bar while the study-area Analysis workspace is
  open and while a section / polygon is being drawn (unfolds after); the map legend (`placeLegend` in `js/app.js`) avoids
  the menu and the atlas panel (`ga:relayout` event). `raise()` keeps the atlas layers on top and moves layers ONLY when
  the order is wrong — an unconditional move re-fires `styledata` and loops forever (the map never becomes idle, so saved
  study-area boundaries/numbers were never drawn; fixed before release).
- Test hook: `window.__gaLegacyView` (set by `tests/ui_test_v2.py` `stub()`; v23 sets it false) keeps the pre-5.25
  opening view (no city fit, no growth animation) for the older suites. The old "all panels open" hook no longer opens
  Layers (the ☰ menu is an overlay).
- Tests: `tests/ui_test_v23.py` (new). Old suites adjusted where controls moved (v2, v3, v4, v5, v7, v9, v10, v11, v19).
  The older failures listed here at 5.25 (v3, v5, v7, v17) were fixed in 5.26 — causes in §28.

## 28. Build 5.26 — review fixes, old test failures, factory frame (owner request of 9 Nov 2026)

Hosting moved to GitLab Pages while the GitHub account is suspended (see §1). Each item has its own test.
1. **RTL typography** — letter-spacing and upper-casing break Arabic letters apart ("أ ط ل س"). `css/app.css` ends with a
   rule that switches both off for `html[dir=rtl]` and for any `:lang(ar)` / `:lang(he)` element; the map's sea and country
   labels get `text-letter-spacing: 0` in ar/he (`js/style.js`). Canvas/PDF text uses no tracking. Test v24 item 1 checks
   every visible element whose own text is Arabic / Hebrew (it fails without the rule).
2. **Map legend follows the topic** — with an atlas topic on, `#legend` starts with the topic classes (`GA.atlas.mapLegendHTML`,
   same `legendHTML` as the panel and the map paint); every other layer that is on folds under "Also on the map (n layers)".
   `placeLegend` (js/app.js) keeps the legend clear of the analysed area (`GA.atlas.legendAvoid`: frame / corridor / estate)
   — beside it, else above / below, else the Legend button — and of the atlas panel (checked after the frame rule). On
   tablets/desktop the panel's copy of the topic legend is hidden (shown once). Fits on wide screens leave 290 px for it.
3. **Phone chrome** — the site title stays on phones (≤ 480 px; ellipsis if needed); the north arrow is placed under the
   map control column (zoom, Draw section, 3D) by `placeNorth()` in js/atlas.js, whatever its height. 375–1280 px, ar/he/en.
4. **Numbers stay LTR** — `GA.ltrNums(html)` / `GA.ltrNumsDOM(el)` (js/i18n_v24.js) wrap number runs (sign, range, ×, scale,
   unit or %) in `<span dir="ltr">` in RTL only; applied to the atlas panel, map legend, popups, Southern-axis and Exercise
   1.3 pages. "(11 %)" no longer reads "(% 11)".
5. **v7** — the expanded map legend sat in the free map area while drawing a section, so clicks landed on it (lost vertex
   after Undo, too few handles on the reopened section, iPad Finish disabled). While the mode banner is shown the legend
   folds to its button and the atlas panel to its title bar.
6. **v5** — both checks were stale, not the page: the legend reads "Current / Other study areas" since 5.14, and the
   analysis PDF puts at most two cards per A3 page since 5.15 (identity + the pages the app planned, `GA.lastFabricPDF`).
7. **v3** — the historical snapshots were stubbed with a uniform 1-pixel image, which the app (since 5.12) correctly treats
   as "no coverage"; the test now serves a real picture for IGN GetMap requests. Its PDF check follows 5.15 as in v5.
8. **v17 seams** — JPEG keeps colour at half resolution and a decoder cannot interpolate it across two separate strip
   images, so each strip's outermost row differed slightly from the same row inside its neighbour. `js/pdf.js` now places
   every pixel at exactly 72/dpi pt (page = pixels × 72/dpi) and clips each strip to start half the overlap (8 rows) below
   its top, so the visible join lies inside both images. A1 600 dpi 1:50,000: 1.82 → 1.58; A1 700 dpi 1:10,000: 2.00 → 1.12.
   Note: poppler (the reference renderer of the test) itself renders some strips about one grey level away from its own
   decode of the same image; that part is the renderer's, not the file's.
   v16 (sharpness): an exactly 1:1 image makes poppler use a softer path (0.889 < 0.9), so placement is 72/dpi × (1 − 1e-7);
   `tests/pdfstrips.test.js` checks the strip PDF content stream.
9. **Climate / Human in the artistic language** — previews approved by the owner (9 Nov 2026) and on the site:
   `js/ex13_art.js` `drawClimate` (isotherms of the Landsat summer median, σ 1.4 smoothing, 38–56 °C; hot/cool points;
   7 layers) and `drawHuman` (buildings faint, shops/services, 300 m reach rings, places far from any; 6 layers). Both
   have the Architectural / Artistic switch, the layer player, PNG per layer (ZIP) and the GIF.
10. **GIF of the layer player** — `js/gif.js` (own GIF89a encoder: per-frame 256-colour table from the frame's pixels,
    LZW) and `GA.ex13.layersGif(k)`: each layer alone (1.4 s), then built up (0.9 s), then the whole map (3 s), looping;
    button "Animated GIF of the layers" next to "PNG per layer (ZIP)" in the viewer. `tests/gif.test.js` decodes it with Pillow.
12. **Factory analysis frame** — `data/ex13f/` (EPSG:25830 x 429000–441000, y 4101000–4111000, 12 × 10 km: the estate and
    the gap to the Las Gabias terminus; it meets the city frame there). Fetched on the GitLab runner by
    `tools/verify/ex13f_fetch.py` (ex13_fetch.py with FRAME / OUTDIR / EXTRA: + OSM buildings, streets, land use,
    municipalities, GHSL 2020), built by `tools/build_ex13f.py` with the city's method and breaks. The atlas builds topic
    layers per frame (factory ids end in `~f`), uses rectangular grids (`grid.nx/ny`), and computes the factory indicators
    live inside the estate and within 1 km (`factoryIndicators`). Values as built: 13,245 modelled residents in the frame,
    ~240 inside the estate (GHS-POP, modelled), 85 shops/services (1 inside the estate), summer surface median 48.9 °C
    (estate 47.8 °C), 3,073 OSM buildings (0.9 % coverage; 0.61 km² probable gaps vs GHSL). City data (data/ex13) unchanged. Municipal
    boundaries could not be fetched (Overpass overloaded), so the per-municipality row is hidden, not shown as zero.
13. **Metro stations** — searched 9 Nov 2026 (tools/verify/stations_search.py, osm_track.py on the runner): the Junta de
    Andalucía names seven stops (San Cayetano, La Paz, Churriana de la Vega, Arabuleila, La Gloria, Los Chopos, Las Gabias)
    but no source publishes positions with a reuse licence; OSM still maps the extension as under construction (6 ways, no
    stops). Stations are named in the metro legend and panel with the sources searched, never placed; the track is unchanged.
Tests: `tests/ui_test_v24.py` (items 1, 2, 3, 4, 9, 10, 12, 13), `tests/pdfstrips.test.js`, `tests/gif.test.js`; v3, v5, v7, v17 fixed; v2/v3/v5 ignore
only the sandbox-blocked RTL text plugin error.

## 29. Build 5.27 — opening page and story tour (owner request of 10 Nov 2026)

The owner's brief was written for build 5.22 on GitHub; it was implemented on top of 5.26 (atlas shell) as 5.27, with
`js/i18n_v25.js` and `tests/ui_test_v25.py` instead of the v20 names the brief used.

**What the visitor sees**
- **Opening page** (`#tour-intro`, static markup at the top of `<body>` so it appears at once): title غرناطة / גרנדה /
  Granada in red, the authors' names, red "Start the tour", white "Open the map of Granada", a language switch; the real map
  behind it, desaturated (`filter: grayscale`) and not interactive. Shown on **every** load of the plain URL (no "don't
  show again"); any hash (`#/south`, `#/print`, …) skips it; `#/tour` and the menu entry "Tour" (`#tb-tour`, first in the
  sidebar's tools & pages) reopen it. The authors' names as confirmed by the owner on 10 Nov 2026: أحمد زيد · يارا بشير /
  אחמד זיד · יארא בשיר / Ahmad Zid · Yara Bashir.
- **Step 1** the base alone (outline oxblood, light fill; the rest under a cream veil): 371 ha measured on OSM, military
  airfield since June 1922 (OSM says 21 June, the brief 20 June — so only the month is shown), Ala 78 since 1980, fence 8.7 km.
- **Step 2** the five towns (Armilla, Churriana de la Vega, Las Gabias = OSM "Gabia Grande", Alhendín, Ogíjares) in view;
  Space cycles: residents circles (INE 2025, change since 2015) · fence classes · dead ends + walking routes · 300 m band ·
  metro 2026 + tram 1931 (the metro runs ≈ 20 m from the north fence, computed live).
- **Step 3** the 34-municipality agglomeration; card: five towns +15.3 %, rest of the area +8.2 %, Granada city −0.8 %;
  income Granada €16,893 vs Las Gabias €12,492, Churriana €13,167. Space cycles: population change · income · rent index
  (missing €/m² explained) · city neighbourhoods (zooms to the city; section income missing) · southern axis.
  The last Enter ends the tour on the normal map at the current view: panels closed, tour layers and sources removed.
- Keys: Enter next step · Space / → next layer · Shift+Space / ← previous layer · Backspace previous step · Esc leave.
  Keys typed into inputs are ignored; Space/Enter on a focused button count once (key-up swallowed). On-screen buttons:
  Back, Previous layer, Next layer, Next / Open the map, Exit (pinned at the bottom of the card). URL: `#/tour`,
  `#/tour/1`, `#/tour/2/3` (history.replaceState, so no extra history entries). Card on the inline-start side (left in en,
  right in ar/he), bottom sheet under 700 px. `prefers-reduced-motion`: no flights (duration 0).

**Code**: `js/tour.js` (loaded after `atlas.js`); `GA.palette.tour` (map paint and card legends read the same breaks and
colours); CSS `.tour-*` at the end of `css/app.css`; during the tour `body.tour-on` hides the atlas panel, markers, map
legend and ☰. `atlas.js` `raise()` now keeps the atlas layers just below any `tour-*` layers, and its opening city fit is
skipped while the tour is on (deep links into the tour). Label layers use their own sources (`towns-l`, `barrio-l`): a
label whose font cannot load would otherwise stop the circles / lines of the same source from drawing.

**Data**: `tools/build_base_edge.py` (OSM API tiles of 0.01°, cache in `$CACHE`) → `data/vec/base_edge.json`;
`tools/build_tour_area.py` (INE wstempus tables 2871, 31025, 59060; `ESATLAS=` path to es-atlas `municipalities.json`;
`INE=` folder of saved responses optional) → `data/vec/tour_area.json`. Manifest entries `base_edge`, `tour_area`;
dataVersion `2026-11-10-v15`. Values match the brief (fence housing 42 % / open 33 % / road 17 %, 13 dead ends, ×1.49 and
×1.29, band 287 ha, five towns 91,476 residents) except: the agglomeration list on es.wikipedia now has **34**
municipalities (with Colomera and Valderrubio), not 32; the brief's "south ring +12.5 % vs north ring +6.2 %" could not be
reproduced without its ring definitions, so the card compares the five towns (+15.3 %), the rest of the area (+8.2 %) and
Granada city (−0.8 %).

**Missing, shown as missing**: rent in €/m² (INE IPVA is an index of change for municipalities over 10,000 residents
only — 14 of 34; MIVAU SERPAVI refused automated download with HTTP 403 on 10 Nov 2026; listing-site figures not used);
income by census section for the neighbourhoods (no section boundaries in the atlas yet). Base facts not re-checked on
es.wikipedia from this session (blocked); the Ala 78 / 1980 fact is from the brief.

**Tests**: `tests/ui_test_v25.py` (A opening page, B white button, C keyboard tour, D phone / iPad buttons, E reduced
motion, F RTL side and LTR numbers). The suites written before 5.27 import `tests/_nointro.py` (patches Playwright's
`new_context` / `new_page` to add `window.__noIntro = true`). The live check `tools/verify/live_atlas.py` opens the plain
URL for the opening page and runs the tour on the public site, then runs the older checks with `__noIntro`.

## 30. Build 5.28 — city growth as a normal layer, OFF by default (owner request of 10 Nov 2026)

**Problem (5.25–5.27)**: the atlas drew Granada's built-up extents (source `atl-growth`, layers `atl-growth-fill` /
`atl-growth-line`) by itself on the whole-city view; "Pause" only stopped the timer (`stopGrowth(true)` kept the shapes),
`setArea('city')`, `setTopic(null)` and `init` restarted it, and there was no checkbox — it always covered the map.

**Now** (`js/layers_growth.js`, loaded after `layers_south.js`; strings `js/i18n_v26.js`; colours `GA.palette.growth`):
- one layer **`city_growth`** in the layer manager, group History: checkbox, opacity, legend, status, source line; its
  state is saved with the other layers in `granada-atlas.layers.v1` (`on`, `opacity`, `opts.i` = period index,
  `opts.play` = playing, `opts.only` = outline only). Default OFF.
- OFF: fill and outline hidden, no timer (the timer checks the state at every tick and a layer-manager listener stops it
  whenever the layer goes OFF from anywhere: checkbox, reset layers, saved project, Hide button).
- ON: the extents up to the chosen period, older ones beneath (one fill colour per period: traced periods in the dark red
  family, GHSL epochs in the khaki family), the chosen period outlined in red. Switching ON never starts the animation.
  Controls in the Layers row: Play / Pause, period slider + seven period ticks (1932, 1956–1957, 1975, 1990, 2000, 2015,
  2020), "only this period's outline". Pause keeps the period; choosing a period pauses.
- Legend (from the same `GA.palette.growth.fills`): every period with its source kind — "approximate reconstruction from a
  map / aerial photo" (1932 MTN50, 1956–57 AMS), GHSL observed epoch (1975, 1990, 2000) or GHSL interpolated epoch (2015,
  2020; `observed: false` in `data/ref/history_extents.json`), plus km² for GHSL; the shown period is bold.
- `GA.growth` is the one controller: `play()`, `pause()`, `setOn()`, `setPeriod()`, `setOnly()`, `state`, `onChange()`,
  `buttonsHTML()` / `onButton()` for the atlas panel (city view, no topic) and the sidebar's Historical maps section,
  which show Play or Pause and "Hide the city growth layer" from the same state.
- The atlas no longer owns any growth source, layer or timer; `GA.atlas.state.growing` / `growthOn` read `GA.growth`.
  No code path turns it on: area / topic changes and init leave it as the visitor set it.
- `prefers-reduced-motion`: never plays by itself; a remembered "playing" layer opens on the latest period, still.
- Print layout and exports draw the map's own style and the layer manager's legend / sources, so the layer is printed
  (with its legend and source line) only when ON. `GA.printLayout.legendItems()` is exported for the test.

Release note: 5.27 (opening page and story tour, §29) was never published on its own; it went live together with 5.28.

**Tests**: `tests/ui_test_v26.py` (all of the above, ar / he / en); `tests/ui_test_v23.py` now expects the clean start and
no restart on `setTopic(null)`; the live check (`tools/verify/live_atlas.py`) checks the clean start, ON from the Layers
list with its legend, Pause, Hide from the atlas panel, and no return after a topic switch.

## 31. Build 5.29 — main map screen layout and the model workshop preset (owner request of 10 Nov 2026)

The owner sent an annotated screenshot of the English map screen and the Exercise 02 brief (model workshop, 11 Nov).

**Map screen** (`js/app.js`, `js/atlas.js`, CSS block "5.29 main map screen" at the end of `css/app.css`):
1. No NavigationControl. Zoom: wheel, pinch, double-click, MapLibre's own keys on the focused map, and a page-level
   + / = / − handler (ignored while typing, with a page or dialog open, or on the opening page). The canvas carries the
   hint as `aria-description` (`v27.zoomKeys`).
2. Draw section + 3D: the top-right control container is a flex row at the map's top-right corner (8 px), `direction:
   ltr`, every language. In Arabic / Hebrew, when the ☰ menu (which opens from the right) is open on a wide screen, the
   row moves left of it.
3. North arrow: the `.north` element is moved into the bottom-left control container next to the scale bar (one group,
   `.ga-north`, white box like the scale bar). `atlas.js placeNorth()` now lifts that group above whatever sits at the
   bottom-left (atlas panel open / folded / phone bottom sheet, tour card). On ≥ 701 px the atlas panel and the tour card
   sit at bottom 42 px so the group fits under them. Hidden in 3D (the map can rotate).
4. Language buttons `#tb-lang` (عربي · עברית · English, each in its own script and direction) at the end of the top bar
   (right in English, mirrored to the left in Arabic / Hebrew). They call `GA.i18n.setLang`, the same state as the Display
   section's switch; switching keeps the map view, area, topic, panels and the visitor's work.
5. The five analyses + "no topic": `#atl-topics` in the top bar (≥ 1200 px), a 42 px strip under it below 1200 px
   (`--top` = top bar + strip), sideways-scrolling on phones. Rendered with the ☰ menu's research list (`renderSide()`),
   so both always show the same topic.

**Model workshop (40 × 40 cm)** (`js/modelprint.js`, a collapsible block at the top of Print layout):
- Area: the map view (largest centred square, 90 %), a saved study area (its bounding square in EPSG:25830), or a square
  drawn on the map (two opposite corners). Exact scale = side × 1000 / 400 mm; the scale used is the next standard scale
  up (1:100 · 200 · 250 · 500 · 1,000 · 2,000 · 2,500 · 5,000 · 10,000), so the whole area fits; the model then covers
  400 mm × N on the ground, centred on the area. Above 1:10,000 the export is refused with the reason.
- A 400 mm square does not fit on A3 (297 mm): plan and aerial are two A3 landscape sheets each (north / south half,
  400 × 200 mm of model at x 10–410, y 52–252 mm), with the red model outline, crop marks outside the corners, a dashed
  join line and "sheet 2 continues here"; sections A–B (E–W) and C–D (N–S) through the model centre are 400 mm long, one
  sheet each, true scale (horizontal = vertical; `GA.section.draw` option `pxPerM`), with the model width marked above.
  The section lines are drawn on the plan / aerial sheets. A section taller than the sheet at that scale is not printed
  and the reason is reported.
- Plan: `GA.printLayout.mapRenderer` (now exported; option `center`) — the map as shown, measured scale printed on the
  sheet. Aerial: IGN PNOA WMS `pnoa-ma` (`OI.OrthoimageCoverage`), EPSG:25830 box in grid metres (ground × local UTM
  scale factor), tiles ≤ 2,000 px. Output: one PDF (`GA.pdf.build`, A3L pages at 150 / 200 / 300 dpi).
  `GA.modelPrint.last` = scale, ground size, sheets (kind, part, denom, measured, mm per metre, outline in mm).

**Tests**: `tests/ui_test_v27.py` (items 1–6 at 375–1440 px in ar / he / en; the outline measured on the rendered PDF).
Release note: published on 10 Nov 2026 at the owner's request (model workshop on 11 Nov) after v27, v24, v23, v26 and the
node tests passed; the remaining old suites were still running one at a time — see the commit series after 5.29 for any fix.



## 32. Exercise 1.3 human dimension as an axonometric drawing (other session, published on GitHub as "5.26" on 9 Nov 2026)

This work was done in another session and published on GitHub `main` (commit fc73ed2) just before the account was
suspended, while this session continued on GitLab (5.26–5.29). It was merged back in build 5.30: the human dimension now
has TWO artistic styles — "reach rings" (this session, §28 item 9) and "axonometric" (below) — chosen in the same switch.
Its test, originally `tests/ui_test_v24.py`, is now `tests/ui_test_v28.py` (v24 is the 5.26 review-fix suite here). The
functions were renamed `drawHumanAxo` / `humanAxoLegend` and its strings live in `js/i18n_v24.js` with ours.


After previews (flat layer player; then an axonometric drawing inspired by an owner reference where every layer is a 3D
object; labels in one ordered column; a simplified version was rejected — "back as it was"):
- 05 Human dimension box: **Map language** switch. The artistic map is a line drawing of the frame seen from the
  south-west (`K = 0.56`, ground diamond at the bottom of the square) with six objects: residents (GHS-POP 100 m cells
  > 15,000/km² as prisms floating above their place), commerce (chartreuse columns on peaks C1–C6, height ∝ shops/km²,
  300 m ring), shop streets (the six densest named streets as red walls, height ∝ shops per 100 m), buses (the 20 busiest
  stops as poles, height ∝ trips/day, schedule of 26 Oct 2026), meeting places (squares / parks as slabs, markets as
  blocks), visitors (251 hotels as cubes floating above their place). Labels sit in one column on the right, ordered by
  the height of their anchors so leaders do not cross. Top view of the same layers under the map (16 % of the map width
  so the A3 page fits). Heights are scales, stated; what has no data (time of day, walking routes, who uses places,
  informal activity) is named in the limits line.
- Data built once: `tools/build_ex13_human.py` → `data/ex13/art/human_ground.png`, `human_art.json` (run after
  `tools/build_ex13_art.py`). Colours `palette.ex13art.human`. Strings `js/i18n_v24.js`. Test `tests/ui_test_v24.py`.
- Not yet on the site: the climate "stacked layers on the terrain" preview (approved look, not integrated).

## 33. Build 5.31 — layer animation: build-up first, played in the large viewer (owner request of 10 Nov 2026)

The layer GIF of every artistic Exercise 1.3 map now starts with the build-up (layers appear one after another, 0.9 s
each), then the whole map (2.6 s), then each layer alone with the others faded (1.4 s each); loops. The large viewer has
**▶ Play animation** (plays that GIF in place, zoomable; Stop returns to the still page) and **Animated GIF** downloads the
same file without making it again. 80 dpi; built frame by frame (`GA.gif.encodeAsync`) so the page stays responsive and
the button shows progress. (This viewer button had been published on GitLab as 5.28 and was lost in the 5.30 merge.)
Strings `js/i18n_v29.js`. Test `tests/ui_test_v29.py`.

## 34. Build 5.32 — north arrow beside the scale bar, centred (owner request of 10 Nov 2026)

- Order in the bottom-left group, every language (never mirrored): scale bar, then north arrow, 7 px apart, both 26 px
  tall with their bottoms on one line (`css/app.css` 5.29 block + 5.31 rule for `.maplibregl-ctrl-scale`).
- The arrow glyph is geometry, not text: a 14 × 20 SVG with the triangle and an "N" drawn as paths (`js/app.js`), the
  group spanning x 1.5–12.5 / y 0.5–19.5 so its centre is the view-box centre; the 22 × 26 box centres the SVG with flex.
- `placeNorth()` (js/atlas.js) now also keeps the group clear of the attribution (besides the atlas panel and tour card).
- Print layout / map-only / PNG / PDF do not reuse this control: they draw their own north arrow (`GA.pages.northArrow`)
  and scale bar on the sheet, so they are unchanged.
- Test `tests/ui_test_v30.py`: 375–1440 px × ar / he / en, panel open and folded, device scale 2, tour step 1.
- The owner's request still said "publish to GitLab"; the site had moved back to GitHub the same day (5.30), so it is
  published on GitHub Pages.
- Built as "5.31" in this session while another session published its own 5.31 (layer animation, §33) on `main`; both
  merged as 5.32.

## 34. Build 5.33 — one button for all artistic maps; one artistic human map; the approved climate stack (owner request of 10 Nov 2026)

- Exercise 1.3 page: **All maps artistic** / **All maps architectural** at the top of the form set the five switches at
  once (saved per topic; each switch still works alone).
- 05 Human dimension: one artistic version — the axonometric drawing (§32). The 300 m reach-ring version is retired from
  the switch (code kept); an older saved `'art'` / `'axo'` both open the axonometric drawing.
- 04 Climate: the approved version (§29 on GitLab, 9 Nov 2026) — four layers (terrain, summer vegetation, buildings,
  summer surface heat) draped on the real terrain and stacked, seen from the south-west — replaces the isotherm version
  on this site. Assets `data/ex13/art/climate_*` from `tools/build_ex13_climate_art.py`; the isotherm code is kept as
  `drawClimateIso`. Strings `js/i18n_v30.js`. Test `tests/ui_test_v31.py`.

## 35. Build 5.34 — the GIF opens with the animation (owner request of 10 Nov 2026, with a screen video)
- The owner's video showed the layers growing in smoothly one after another. `layersGif` (js/ex13.js) now opens with that
  animation: each layer grows in over six frames (`upTo: i`, `t` eased 0 → 1; 110 ms each, the last held 500 ms), then the
  whole map (2.6 s), then each layer alone with the others faded (1.4 s each). The viewer's Play and the "Animated GIF"
  download use the same file. Morphology's newest layer now fades in with `o.t` like the other maps.
- Tests: `tests/ui_test_v32.py` (all five maps grow gradually), `tests/ui_test_v29.py` updated to the new frame order.

## 36. Build 5.35 — climate opens as one block that comes apart bottom-up (owner request of 10 Nov 2026)
- `drawClimate` build-up (`upTo` / `t`): step 1 fades in all four layers together as one block at the bottom; each next
  step lifts the remaining layers by one level, so terrain, then vegetation, then buildings, then heat are left at their
  own heights in turn. Titles appear only once a layer is apart. Focus and the whole map are unchanged. The page player
  and the GIF use the same sequence (player durations 1.1 / 1.5 / 1.5 / 1.5 s). Test `tests/ui_test_v32.py`.

## 37. Build 5.36 — climate opens upward all at once (owner request of 10 Nov 2026)
- Replaces the bottom-up peeling of §36: step 1 fades in the four layers as one block; steps 2–4 share one eased
  progress, so all layers move up together to their own heights (gaps equal at every moment). Titles fade in as the
  layers come apart. Player durations 1.2 / 1.0 / 1.0 / 1.0 s; the GIF uses the same sequence. Test `tests/ui_test_v32.py`.

## 38. Build 5.37 — climate opening smooth, no stalls (owner request of 10 Nov 2026)
- The GIF/viewer animation paused 0.5 s after every build-up step, which stopped the climate layers mid-rise. For maps
  marked `GA.ex13art.continuous(k)` (climate) the GIF now fades the block in (6 × 80 ms), then opens it in one continuous
  motion (24 frames × 70 ms, no pause), holds, then the whole map and each layer as before.
- Each climate layer is composited once with its outline into its own canvas (`KA.lay`), so each animation frame draws
  four bitmaps instead of eight images. Test `tests/ui_test_v32.py`.

## 39. Build 5.38 — train pictograms and the story tour reworked (owner requests A–F of 10 Nov 2026)

- **A. Pictograms** (`js/rail_icons.js`, one definition for map, legends, tour and popups): an early electric tram (boxy
  car, clerestory roof, trolley pole, two wheels) in `palette.south.tram` on the 1931 trunk line 100 m from its north-east
  end (just NE of Armilla, towards Granada); a light-rail car (rounded nose, window band, pantograph, bogies) in
  `palette.south.metro` on the metro track 700 m from its Armilla end. Original flat SVG with a white halo, added with
  `map.addImage` at 2×; 22 px at zoom 12 → 28 px from zoom 14; hidden below zoom 12; the point carries its line's
  properties, so a click opens the line's popup. Map layers `ly-smetro-icon`, `ly-tram-icon` (layers_south.js), legend rows
  in both layer legends; the print layout copies the images from the main map (`styleimagemissing`), so printed maps show
  them. The positions (`AT`) keep ≥ 40 px from the Armilla station circle and the town name at zoom 13. The
  Southern-axis page boards (south_page.js) are the team's pre-rendered JPEGs and were not changed.
- **B. Towns as built-up areas** (tour step 2, slide 1): `data/vec/tour_towns.json` from `tools/build_tour_towns.py`
  (OSM `landuse=residential` in the town's municipality, 40 m closing, the part at the OSM place node; see README data
  table). Red fill 30 %, 1.2 px red outline, under the base outline and the lines. Names only on the map (HTML labels,
  localised: `x33.nm.*`, white halo); residents 2025 and change 2015–2025 in the card list and the popup. A town without
  a shape would be listed with "no outline" (none now).
- **C. Where the streets stop** = step 2 slides 3 / 4 / 5 (route A, route B, both). Dead-end road sign (SVG, 18 px) on all
  13 dead ends; signs closer than 20 px are grouped into one sign with a count (never hidden). Routes 4 px on a 7.5 px
  white casing, A `palette.tour.routeA` (blue), B `routeB` (olive); each straight line in its route colour, 1.6 px dashed;
  arrows (`symbol-placement: line`, canvas chevrons); start/end circles with names; the figures on the map from the data
  (walk_m / straight_m / ratio, unchanged). Towns, metro, tram and pictograms fade to 30 % (`palette.tour.fade`).
- **D. Step 3 maps**: fills at 0.5 (`palette.tour.choroAlpha`; "no index" at 0.3) with the legend swatches at the same
  opacity; white municipal outlines; the five towns' red outline on top. A label on every municipality (5.39, owner: the value alone, small, no name — the name is in the popup):
  value (value alone where crowded), at the polygon's pole of inaccessibility (`GA.tour.polylabel`), moved to the nearest
  free spot with a leader line when crowded; missing values written as missing; numbers LTR. Placement is one greedy
  pass in screen space (priority: the five towns and Granada, then small polygons first), re-run on every map move;
  obstacles are the tour card, the controls and the attribution. A click opens a popup with name, value, year, source.
  Five towns and Granada use localised names; the other 28 municipalities keep their official names.
- **E.** Step 3 has four slides (population change, income, rents, Granada's neighbourhoods); the "Southern axis" slide
  and its strings (`tour.s3.l5`, `tour.s3.l5t`, `tour.lgEstate`) are gone; the layers stay on the map. "Next layer" is
  disabled on a step's last slide and "Previous layer" on its first; "Open the map" ends the tour.
- **F. Framing**: `GA.tour.freeRect()` = the stage minus the tour card (side panel: left in English, right in Arabic /
  Hebrew; bottom sheet on phones), the top-right controls and the bottom bars (attribution, scale, north), measured with
  getBoundingClientRect; `pad()` adds a 48 px margin. Each slide fits its own feature (base · base + towns · base + routes ·
  base + metro + tram · agglomeration · neighbourhoods). Refit on resize, language switch, card size change
  (ResizeObserver, only when the padding really changes), Back and every step.
- Strings `js/i18n_v31.js`. Popups during the tour come only from the tour (`GA.tour.popupAt`, called first by app.js).
- Tests: `tests/ui_test_v33.py` (new), `tests/ui_test_v25.py` updated for 7 + 4 slides. Data version `2026-11-10-v21`.
- Published on GitHub Pages (the request said GitLab; the site is on GitHub since 5.30).
- Built as "5.33" in this session while another session published 5.33–5.35 (Exercise 1.3, §34–36) on `main`; merged and
  released as 5.38 (5.36 and 5.37 were then taken by the same session's climate updates) (file names i18n_v31 / ui_test_v33, since v30 / v31 were taken).
- 5.39 (owner, same day): step-3 labels show the value only, 10.5 px, red for the five towns; names only in the popup.

## 40. Build 5.40 — the identity card as one illustrated map (owner request of 10 Nov 2026, with reference images)
- Exercise 1.3 page 00 has its own Architectural / Artistic switch (`e.idStyle`, saved in the project); the
  "All maps artistic / architectural" buttons switch it too. Architectural = the former locator page, unchanged.
- Artistic (`identityArt` in `js/ex13.js`, renderer `js/ex13_ident.js`): one big illustrated map over the whole A3 page
  (5.42 × 7.67 km of central Granada, EPSG:25830, north up): every OSM street thin, Darro / Genil / Beiro, parks with
  small trees, the hills outside the built city cream with IGN 10 m contours, district names in spaced capitals, and
  13 landmarks drawn as small 3D line drawings (studio red) at their OSM / Overture positions — Alhambra, Generalife,
  cathedral + Capilla Real, Mirador de San Nicolás, Abadía del Sacromonte, Cartuja, Hospital Real, San Juan de Dios,
  Plaza de Toros, Palacio de Congresos, Parque de las Ciencias, Estadio Nuevo Los Cármenes. The drawings are schematic
  (shapes simplified, enlarged, not to scale, not measured) and the page says so.
- The information is written in red in the top end corner (the city's name once, in the page's language; country, students,
  population / area / density with source and date, residents change 2015→2025 from INE via `tour_area`); the synthesis
  sits in the bottom end corner (hills south-east of the Genil); one small line of note + sources along the bottom edge.
- `tools/build_ex13_ident.py` → `data/ex13/art/ident.json` (es-atlas outlines, a DEM section — kept for later use; the
  owner chose the single-map page without locator maps or section). Strings `js/i18n_v32.js`. Test `tests/ui_test_v34.py`. Data version `2026-11-10-v22`.
- 5.41 (owner, same day): the scale bar sits further towards the start edge.

## 41. Exercise 2.1 "Scale" — IN PROGRESS on branch `claude/busy-thompson-newzwc` (not on `main`, not on the site)

**Language rule (owner, 20 Nov 2026): studio deliverables (sheets, maps, sections, texts for the exercises) are in ENGLISH ONLY.
Only the website is trilingual (ar / he / en). Do not produce Hebrew or Arabic copies of exercise material unless asked.**

**State on 15 Nov 2026.** Nothing of this is loaded by `index.html` yet: no page, no script tags, no build bump, no
tests. The work is delivered to the owner as print files (PNG / PDF / SVG) made by the scripts below. Publishing it on
the site is a later step, only when the owner asks (then: script tags + a page + `i18n_v33` in `index.html`, a new
`tests/ui_test_v35.py`, build bump, `dataVersion` bump, live-check).

**The assignment** (studio PDF, private — never commit it): one phenomenon read at three scales — city (1:5,000 or
1:2,000; the owner chose **1:10,000 covering the five towns**), area (**1:500** with at least one section), human
(film, collage or photo series) — plus a policy check, remote documentation and a strategy in two sentences.
Deadlines: Sun 15 Nov 2026 (phenomenon wording, policy excerpts, remote documentation, the maps with legend / scale /
sources, a section, a human-scale sketch, a draft text) and Wed 18 Nov 2026 (one **A1** sheet as PDF + image, a film
≤ 3 min or a collage with a QR code, a text ≤ 150 words).

**The phenomenon (agreed with the owner):** the Base Aérea de Armilla as a closed island in the middle of the growing
south (Armilla, Churriana de la Vega, Las Gabias, Alhendín, Ogíjares).

**Owner decisions so far**
- City level: one layer of information per map — 01 the island (base, 300 m band, fence by what lies outside),
  02 walking (dead ends, two detours against the straight line), 03 growth + metro (line 1 today and its extension,
  % residents change at each town, inset of the whole line), 04 the ceiling (aeronautical height limits) — plus a
  "gaps" panel (residents change, income, rent; the five towns against Granada city).
- Area level: eight 130 m windows **A–H** on the fence, each with a section across it. Eight do not fit on one A1:
  the owner still has to pick four.
- Sections as **vectors for Illustrator** (SVG, mm, 1 m = 2 mm). "Detail" style, agreed step by step: almost no words;
  cut buildings divided into floors; **everything cut (ground, slabs, walls) in the studio red**; the rest in mixed
  palette colours (pale-blue allowed envelope, red hatch = forbidden sky, façades by building type, people and cars in
  several palette colours); trees are the **owner's own PNG cut-outs** (private: `TREE_IMAGES` folder, never committed;
  without it the tool draws its own schematic trees).
- Trees come from the aerial photo (OSM maps none in the windows); an aerial version of every area.
- Remote documentation: covered by a collage the owner made.

**Code** — `js/ex21.js` (`GA.ex21`), strings `x34.*` in `js/i18n_v33.js`, colours `P.ex21` in `js/palette.js`.
`ready()` → `drawCity(ctx,x,y,w,h,{only:'island'|'walk'|'growth'|'height',t,k})`, `drawGaps`, `mapLegend(only,t)`,
`cityLegend`; `readyAreas()` → `drawArea(ctx,x,y,S,id,{t,k,aerial})`, `drawSection`, `areaLegend`, `drawAreaKey`,
`keyLegend`; `readyAerial()`, `loadAerial(id[,base])`, `aerialLegend(t,id)`. Frame of the city maps: `CITY`
(6400 × 5600 m = 640 × 560 mm at 1:10,000). `k` scales every line and label (print pages use `KF` 3.8).

**Data and tools** (all outputs in `data/ex21/`)
| File | Tool | Source and method |
|---|---|---|
| `easements.json`, `allowed_height.png` | `tools/build_ex21_easements.py` (`KMZ_DIR` = folder with the Ministry's KMZ) | Ministry of Defence KMZ of RD 118/2019 (Servidumbre Operativa Hoja 01–05 + SA aeródromo; downloaded from defensa.gob.es, **not in the repo**). Lowest limit surface (linear TIN of each file's 3D lines) minus IGN MDT25. Numbers on a 25 m grid; the picture on a 5 m grid. **Approximate, not the legal value.** |
| `metro_l1.json` | `tools/build_ex21_metro.py` | OSM relation 7183554 (26 stops, 47 min, every 8 min — OSM tags). |
| `areas.json` | `tools/build_ex21_areas.py` (`KMZ_DIR`), **then** `tools/build_ex21_canopy.py` | OSM buildings / streets / land use, fence, dead ends, section samples (ground, limit) and cuts. The canopy tool adds `canopy` ([x, y, crown diameter]) read from the PNOA photo. **`build_ex21_areas.py` rewrites the file without `canopy` — always run the canopy tool after it.** |
| `aerial/<id>.jpg`, `aerial/index.json` | `tools/build_ex21_aerial.py` (`SIZE`, `OUT`) | PNOA orthophoto (IGN WMS), stored as served; flight date (2022-08) and resolution (0.25 m) read from the service; `base_blurred_share` measured. |
| section SVGs (in `exports/`, git-ignored) | `tools/export_ex21_sections_svg.py` (`STYLE=detail|poster|plain`, `ONLY`, `OUT`, `TREE_IMAGES`) | from `areas.json`. |
| print pages (PNG at 200 dpi) | `tools/ex21_pages/city.py`, `areas.py`, `key.py`, `aerial.py` | Playwright scripts that call `GA.ex21.draw*` on a canvas; run from the repo root. Save the PNG with `dpi=(200,200)` (Pillow) so it places at true size; PDF via Pillow `resolution=200`. |

**Print conventions since 17 Nov 2026 (owner's notes in Granada Map Studio on the A1 sheet; he asked for the same on every
2.1 page):**
- **The title is written ON the map, in grey** (`P.ink3`, weight 600, a soft white glow, no plate): every `GA.ex21.draw*`
  takes `title` and `titlePx` and draws it in the top start corner (`mapTitle`); the page scripts have no header band any
  more. Page titles that belong to no single map (history sheet, gaps, work page), chart, table and inset titles are grey too.
  The scale goes at the end of the title ("… · 1:500").
- **No white plates**: the scale bar is a grey bar with haloed figures (`scaleBar`), the north arrow has the same glow
  (`northMark`, top END corner — left on Arabic/Hebrew pages, because the title takes the right).
- **`o.view = [x0, y0, x1, y1]`** (canvas px) = the visible window when a sheet shows only part of a map: the frame, title,
  north arrow, scale bar and the clip are drawn on that window (`furniture` / `frameTop` in `js/ex21.js`). Sheets must keep
  the window inside the data frame (6400 × 5600 m) — a window that ran past it showed as a blank framed strip beside each map.
- **Names stay whole inside the window** and clear of the title and north arrow (`place`): town names are shifted inwards,
  a place name sits on the part of its polygon that is visible, a street name goes on the first stretch where it fits.
- **Latin names and figures on the maps are always drawn left to right** (`ctx.direction = 'ltr'` inside `drawCity` and
  `drawArea`; the factory's `halo` picks the direction from the text). Before this, the Arabic and Hebrew pages showed
  "km ×1.49 5.8", "2025→2015 · % 7.1+" and "′B". In `i18n_v33.js` a year range with an arrow inside Arabic/Hebrew text is
  wrapped in LRI…PDI (U+2066/U+2069), otherwise it reads 2025→2015.
- **The two A1 sheets** (`tools/ex21_pages/sheets2.py <out> <he|ar|en>`, 841 × 594 mm; texts and title from
  `exports/ex21_text/text_<lang>.md`, git-ignored): sheet 1 = four maps at 1:15,000 (1931 MTN50, PNOA 2022, built-up by
  year, mean age), each with its key line; sheet 2 = the city map at 1:10,000 with its legend + the four 1:500 areas
  B S R C, each with its section on a common ground line. `sheet.py` is the older single sheet.
- **Resolution**: every page script reads `DPI` (default 200; the sheets 150); line weights and `KF` are given for 200 dpi
  and scale with it. `tools/ex21_pages/pack.py <in> <out> <lang> [dpi]` (needs `img2pdf`) turns the PNGs into RGB images with
  the resolution stored in the file (PNG for drawings, JPEG 95 for pages with photos) and PDFs at the true page size made
  from the same image without re-encoding. Run the scripts one after another, never in parallel.
- **Every map by itself** (owner, 17 Nov: "maps only, in English"): `tools/ex21_pages/maps_only.py <out> <lang>` writes one
  image per map, cut to the map's frame — the four city maps and the key map, the 1:500 areas (drawn and aerial), the three
  time maps, the ten historical pictures, the six people maps, and the maps exactly as they sit on the two A1 sheets — with
  the title on the map and a short credit in the bottom corner (`o.credit` in `js/ex21.js`: proper names and licences only, so
  one wording serves the three languages; a map exported alone has no page source line). Legends go to `legends/` as
  separate images (same `*Legend()` items as the maps), the full source sentences to `00_sources_<lang>.txt`. Then
  `NOPDF=1 PHOTO='^(aerial_|history_|time_|people_|sheet1_)' python3 tools/ex21_pages/pack.py …`. The sheet labels live in
  `tools/ex21_pages/_sheet_labels.py` (shared with `sheets2.py`).
- **Sharper 1931 map and 2022 photo**: the ten history pictures are 1600 × 1400 px (4 m per pixel), fine for the history
  sheet's 150 mm frames but soft on the A1 sheet (1:15,000 ≈ 95 dpi). `tools/fetch_ex21_hist_hi.py exports/ex21_time/hist
  mtn50 pnoa2022` fetches those two at 1 m per pixel (`<name>_hi.jpg`, four WMS tiles each, as served — the publisher's blur
  over the base stays; flight 2022-08 checked again with GetFeatureInfo); `sheets2.py` and `maps_only.py` use them when present.
- **Map 05, the strategy (proposal)** (owner, 17 Nov): `drawStrategy` / `strategyLegend` in `js/ex21.js`, page
  `tools/ex21_pages/city.py <out> <lang> strategy`, strings `x38.*`, colours `P.ex21s`. A walking strip outside the whole fence
  (schematic ~35 m), the 13 dead ends joined, four numbered places (Churriana sports centre, Río Dílar at the fence, metro
  Armilla stop, the extension's end at Las Gabias — its new stops are not published, so not drawn), a green corridor
  Ogíjares–Alhendín passing 250 m south-east of the base's tip. Title and source line say "proposal, drawn schematically".
- **The five towns' edges on the historical pictures** (owner, 17 Nov): `tools/build_ex21_town_edges.py` (`CATASTRO` =
  folder of the five towns' INSPIRE building.gml) → `data/ex21/town_edges.json`: for each picture year, today's Catastro
  buildings with a recorded year ≤ that year, joined (+80 / −65 m), pieces < 4 ha dropped. `drawTime(…{edges: <key>})`,
  `townEdgeLegend`, colours `P.ex21t`, strings `x39.*`. Picture dates from IGN GetFeatureInfo at the base: AMS 1956, Nacional
  03/1985, OLISTAT 04/1998, SIGPAC 2001; the Interministerial flight has no date here → 1973. **Ogíjares before 1987 is not
  drawn**: its Catastro dates 1,189 of 4,313 buildings 1986 (a revision year). Demolished buildings are missing, so old edges
  can be too small (the 1931 map shows bigger villages than the Catastro edge) — the page says so.
- **Sections, soft style with different buildings** (owner, 19 Nov, after reference sheets he showed — style only, nothing
  copied): `tools/export_ex21_sections_svg.py` `STYLE=detail`. Cut ground, slabs and walls stay studio red at ONE thickness;
  interiors plain (no texture, no lamps); thin warm-grey lines everywhere (no thick roof bands); near-white sky; a stippled
  soil fading under the cut; undergrowth under the trees; fence with footing, mesh and barbed-wire arm; asphalt, kerbs, street
  lights, benches. **Elevations behind the cut** (`facade`, `facade_style`): up to 100 m behind the plane every building is
  drawn solid and then veiled in white by distance (nearer hides farther; pale, yet distinct); beyond 100 m white volumes in
  mist. The style family comes from what is RECORDED — type, floors, Catastro year: `trad` (< 1965, ≤ 2 floors: whitewash,
  plinth, grilles, clay tiles), `house` (1965–89), `villa` (1990+), `brick` (blocks < 1982), `render` (1982–99), `boom`
  (2000–09: miradores, brick-colour panels), `new` (2010+: timber slats, glass balustrades), `shed`, `public`, `shop`, and
  `plain` when no year is on record. Materials, colours, window rhythm and roof forms are SCHEMATIC (typical of the period),
  and the source line under each section says so. Google Maps / Earth were NOT used (not reachable here, and their imagery
  may not be copied into published drawings).
- **Real façades from the Catastro's photos** (owner approved the host `ovc.catastro.meh.es`, 19 Nov): `tools/build_ex21_facades.py`
  (`CATASTRO`, `OUT`, `FETCH=1`, `AREAS=B,C`) writes `ref` (14-character parcel reference) on every building part of
  `data/ex21/areas.json` and downloads the façade photo of each parcel that shows in a section
  (`…/OVCFotoFachada.svc/RecuperarFotoFachadaGet?ReferenciaCatastral=<ref>`, JPEG 640 × 480, mostly dated June 2014) into the
  scratch folder — **the photos are never committed** (they are the Catastro's and show streets, cars and people).
  `data/ex21/facades.json` holds what was READ BY EYE from them, per parcel: wall material and colour, ground floor / dado,
  roof type, balcony type, awnings, shutters, doors, garage, extras (tower, chimney, garden wall), plus a one-line `seen`
  description and the photo date. `facade(…, obs=…)` then draws that building from the note (style `photo`); parcels
  without a photo keep the period family. Done for areas **B (21 of 22 parcels)** and **C (8 of 8)**; A, F, G, H still use
  the period families — run the tool with `AREAS=A,F,G,H`, look at the photos, add their notes. Caveat written under each
  section: the photo shows the street front, the section may show another side; openings stay schematic.
- **Exercise 2.2 "The phenomenon and interest groups"** (brief read 20 Nov 2026; hand-in Wed 25 Nov, stage 1 Sun 22 Nov):
  part A = the phenomenon on one A4 + the corrected 2.1 sheets; part B = three interest groups, each with a position, a short
  programme, an urban plan 1:1000, a section 1:500 on a shared line, a representative area 1:250, a street view and a 3D
  model, plus a comparison board with the collision points. The tutors asked for: the conflict stated exactly, the research
  question, and future scenarios (the base goes / stays). Nothing for part B is drawn yet.
- **What the plans say** (`data/ex21/policy_potaug.md`, quotes checked against the scanned Normativa pp. 249–250): the POTAUG
  (Decreto 244/1999) makes the base a "zona de ordenación concertada" whose aim is its **dismantling as a Defence installation**
  and a residential, facilities and services area as the central core of the five towns (art. 4.27); one Special Plan for the
  whole zone (4.28); no building meanwhile except for Defence (4.30). Not changed by the 2004 and 2022 modifications. No
  dwelling numbers, no date. The State renewed the base's easements in 2019 (RD 118/2019). Press, April 2024 (not official
  documents): a migrant centre on base land refused by the towns; the Diputación asked for the Colonia Dávila plot
  (105,000 m²) for a metropolitan park and a perimeter circuit — its position and the State's answer were NOT found, so it is
  not drawn anywhere. The municipal plans (PGOU/PGOM) of the five towns are still unread.
- **Policy map series** (owner, 20 Nov; English only): `tools/build_ex21_policy.py` (`CP` = folder with the five towns'
  INSPIRE CadastralParcels) → `data/ex21/policy.json`: precise municipal outlines (union of cadastral zoning; the atlas's
  `tour_area` outlines are quantised to ~200 m), the base split by municipality — Las Gabias 1.54 km² (41 %), Churriana 1.09
  (29 %), Alhendín 0.91 (25 %), Armilla 0.10 (3 %), Ogíjares 0.07 (2 %) — each municipality's area, the scenario numbers.
  `tools/ex21_pages/policy.py <out> [which]` draws four sheets: `who_decides` (A2, 1:15,000), `who_holds` (A2, 1:10,000),
  `over_time` (A2, five dates at 1:35,000), `three_futures` (A1, 1:15,000: A base stays closed / B edge opens / C dismantled,
  with a "where they collide" table). `drawCity` gained `o.over` (a sheet's own layers under the names), `o.avoid`,
  `o.townCols`, `o.noMuni`, `o.noBaseLabel`. Future C's blocks, streets, park and centre are schematic and say so; which
  open land may legally be built (POTAUG Vega protection) is not mapped.
- **Wording**: the base's name on English maps is "Armilla Air Base" (`x34.base`; it was the Spanish official name while the
  sheet title was English). The key map's title no longer counts the areas ("the eight 1:500 areas" was written before S and
  R were added; the map shows ten).
- **The ANALYSIS print style** (owner, 20 Nov 2026, after an outside graduation project's analysis maps he liked — the manner
  only, nothing copied; he approved a test of "Who decides" on the grey site map with the five municipalities drawn and named,
  then: "apply it to the other sheets and to the analysis maps of the earlier exercises; make the red more vivid if needed";
  then: "not the factory ones, only the base"). **Black, greys and white, and ONE red per map for the thing the map is about.**
  - Colours: `P.analysis` in `js/palette.js` — the studio red `#992B2A` itself (the owner withdrew the more vivid #D0241C: "#992B2A is our red"), its ramp
    r1–r6 (tints with white, shades with the darkest brown) and six neutral greys; the group also holds the analysis values of
    `ex21`, `ex21t`, `ex21s`, `ex21f`, `tour`, `choro` and the settings `an` (hatch, fence, fence classes as line patterns,
    period / density / edge class colours, paper grain, photo veil). Nothing else in the palette changed.
  - Switch: `GA.ex21.setStyle('analysis')` lays that group over `GA.palette` for everything drawn afterwards; `setStyle(null)`
    restores the identity palette. Print pages only — the site never calls it, and the 1:500 plans, the sections, the Granada A1
    map keep the identity style. With the switch on, every `GA.ex21.draw*` and `*Legend()` speaks the new language: grey ground
    with a fine paper grain; photos and the 1931 map "printed in grey" (greyscale + white veil, nothing edited — `anPhoto`);
    the base as a white void behind a black line with white dashes (`anBase` / `anFence`), hatched in the red when the base is
    the map's subject, in sparse grey otherwise; class rasters (height limits, built period, density, open land) recoloured
    from their own class tables (`anRaster`), so map and key share one definition; names in smaller spaced capitals.
    **The identity style is unchanged**: 18 maps drawn before and after compared pixel by pixel (scratch script `regress.sh`).
  - Page furniture: `tools/ex21_pages/_analysis.py` (`AN_JS`: `AN.head` small spaced title with a "+", series code and sheet
    number; `AN.frame` thin frame with corner crosses; `AN.scale` bar + written scale + "N ↑" under the window; `AN.key` from the
    `*Legend()` items; `AN.note` "+ HEADING" notes; `AN.src` sources small and grey; `AN.leader` curved leaders; `AN.mapSheet` one
    map on a sheet). Page scripts in the new style: `an_city.py` (01–05, the key map, the gaps), `an_time.py` (history, built,
    density, growth), `an_people.py` (ages, work), `policy.py` (`STYLE=analysis`, the default; `STYLE=soft` = the identity
    sheets), `maps_only.py` and `sheets2.py` (`STYLE=analysis`). The factory set stays in the identity style (owner).
  - After the graphic designer's notes (Tal Stadler, 22 Nov 2026): lighter grey ground (`ex21.built` g2, `street` g3), photos under a
    stronger white veil (`an.veil` 0.62), the towns' edges on the history pictures filled in red (`edgeFill()` 0.38 in the analysis
    style only), and the key drawn ON each map (`AN.keyOnMap`: one column, small, white ground with no frame, in the corner with
    least ink; `keyOn:false` puts it back under the map). Her trial fonts (Klim: Söhne, Untitled, Geograph) hold only ~67
    characters — no í, ñ, ², %, dashes — so they are not used; they stay out of the repo.
    One table of line weights for every analysis sheet: `AN.K` (3.0 px per unit at 200 dpi) on every big map, `AN.Ks` (2.0) on the small
    multiples (the five dates, the ten pictures), whatever the scale — the city, time, people and policy sheets all draw with it.
  - Which red on which map: see the table in the scripts' docstrings; the rule is one kind of red element per map (a line, a
    hatch, or one ramp of red tints for a sequential variable), everything else black or grey.

**Honesty notes (keep them on the drawings)**
- Building heights = OSM `building:levels` × 3 m (estimate); no levels = dashed outline, height unknown.
- The limit surface is interpolated between the published lines: approximate. Which file sets the limit, by area:
  A, B, D, E, G → `LEGA_SA_Aerodromo` (746 m; E 748.5); C → `Hoja05 H-PAPI RWY02` (713 m, ≈ 2 m allowed — a real
  wedge edge at x ≈ 443,971, not an artefact); F → the same file (729 m, ≈ 10 m); H → `Hoja02 PAPI RWY18` (690 m, ≈ 21 m).
- Façades behind the cut are **schematic by OSM building type**; roofs are drawn flat because no `roof:shape` is mapped
  in the windows (the aerial photo shows tiled pitched roofs on many houses — not used yet).
- Trees: positions from crowns detected in the PNOA photo (greenness + darkness, blobs ≥ 3 m²; hedges or dark lawns can
  pass, small or leafless trees can be missed); heights are schematic (from the crown width, 3–10 m) and always under
  the limit surface. People and cars are schematic. The fence height is not mapped.
- **The official photo blurs the base** (a smooth brown surface with a sharp edge): share of the base's pixels with no
  detail — B 100 %, C 96 %, G 100 %, H 84 %, F 24 %, A 1 %, D 0 %, E 0 %. In B the blur reaches the street edge, up
  to about 10 m outside the OSM outline. The photo is never edited here; the page says so.
- Credits: OpenStreetMap contributors (ODbL); IGN MDT25 and PNOA (CC BY 4.0, "PNOA © Instituto Geográfico Nacional de
  España"); "Origen de los datos: Ministerio de Defensa" (reuse under Ley 37/2007: cite, do not distort, no implied
  endorsement); INE tables 2871 (residents), 31025 (ADRH income), 59060 (IPVA rent, 14 of 34 municipalities).
- Google Earth / Maps imagery is not used (no access from the sandbox, and its terms forbid copying or tracing).

**Policy read so far** — Real Decreto 118/2019 (BOE-A-2019-6129; replaced RD 511/1989): art. 8 — 45 municipalities
affected; art. 9.2 — no construction, installation or planting without the prior agreement of Defence / civil aviation;
art. 9.3 — activities can be limited. RD 369/2023, second transitional provision: existing easements stay valid until
updated, update due within six years (mid-2029). Reference point 701.1 m; thresholds 18 → 676.2 m, 36 → 701.1 m.
**Not read yet:** POTAUG and the municipal plans (juntadeandalucia.es would not connect from the sandbox; ask the
owner for the PDFs). Four more Ministry files were downloaded (`LEGA_SA_Helipuerto`, `LEGA_SR`, `LEGA_SRA`, `LEGA_TM`)
and are **not** in the calculation; adding the helipad surface was offered, not answered.

**The factory set (owner request, 15 Nov 2026: "the factory and the small town beside it — maps, aerial photos, sections,
everything the exercise asks for").** "The factory" is the Escúzar estate (CITAI / Parque Metropolitano Industrial y
Tecnológico: IFMIF-DONES, Lidl, Amazon, Knauf) of §22; "the town" is the village of Escúzar. Same graphic language as
the base set; everything is in `js/ex21.js` (`readyFactory`, `drawFactory(ctx,x,y,w,h,{only:'estate'|'access'|'land'|
'time'|'photo', aerial})`, `factoryLegend`, `drawFactoryKey`; `readyAreas('factory')` switches the 1:500 windows to the
factory's), colours `P.ex21f`, strings `x35.*` (+ `x34.a.J…P`).
- `tools/build_ex21_factory.py` (`CACHE` = folder for downloads) → `data/ex21/factory.json` (frame 5.4 × 4.4 km =
  540 × 440 mm at 1:10,000) and `data/ex21/factory_areas.json` (six 130 m windows **J K L M N P**: Lidl, the IFMIF-DONES
  plot, an empty street in the estate's centre, the south gate, the village's north edge, the village centre). Then
  `AREAS=data/ex21/factory_areas.json python3 tools/build_ex21_canopy.py`, `AREAS=… OUT=data/ex21/factory_aerial
  python3 tools/build_ex21_aerial.py` (and `SIZE=2080 OUT=exports/ex21_factory/aerial` for print),
  `AREAS=… STYLE=detail OUT=exports/ex21_factory/sec python3 tools/export_ex21_sections_svg.py`. Print pages:
  `tools/ex21_pages/factory.py` (the four maps + the frame's aerial photo, which needs
  `exports/ex21_factory/aerial_frame.jpg`: PNOA GetMap of the frame at 4252 × 3464 px) and `SET=factory` with
  `areas.py`, `aerial.py`, `key.py`.
- **New sources** (two hosts added to the cloud environment with the owner's approval: `servicios.idee.es`,
  `www.catastro.hacienda.gob.es`): **Dirección General del Catastro**, INSPIRE buildings (ATOM zip per municipality;
  reuse is free "as long as the D. G. of the Cadastre (Ministry of Finance) is mentioned as author and owner") —
  footprints, floors above ground per building part, use, year, dwellings; **IGN MDT05** through the WCS of
  servicios.idee.es (`Elevacion25830_5`, format `application/asc`: 5 m cells with decimals; CC BY 4.0). OSM alone would
  not do: it has 106 buildings in the whole frame (the village's houses are not mapped) and the atlas's 25 m terrain
  model stops 1.7 km east of the estate.
- **Measured** (15 Nov 2026): estate 395.3 ha on the OSM outline (**the site says 393 ha since 5.20 — the stored polygon
  itself measures 395.3 ha projected and 395.6 ha geodesic; correct the site's figure when 2.1 is published**), 50
  buildings, 23.0 ha of footprints (5.8 % of the estate), first building on record 2007; village 652 buildings, 593
  dwellings, 7.8 ha of footprints, oldest building on record 1888, 826 residents (INE 2025); 718 m between the
  village's residential land and the estate's outline; village centre → IFMIF-DONES plot 2.8 km by road (1.9 km
  straight), → Lidl 3.9 km; the estate's bus stop → IFMIF-DONES plot 1.65 km on foot; bus line 0256 with 4 stops in
  the frame (2 in the village, 2 in the estate — the timetable is not in the data; the team's notes say two runs each
  way on weekdays, CTAGR timetable of 6 Oct 2025, not re-checked); solar plants 124.5 ha, quarries 25.7 ha (OSM;
  OSM land use is partial, so these are minimum figures); 10.7 km straight from the last metro stop (§22).
- **Honesty notes**: an industrial shed's or a church's height is **not** derived from its floor count (`hu` = height
  unknown → dashed in the sections); floors × 3 m (estimate) only for housing, offices, shops, public buildings. No
  aeronautical limit surface is drawn in this set. The PNOA photo is from August 2022: buildings with a later Catastro
  year (the UGR-DONES building, 2025; Lidl, 2023) are unfinished or absent on it — the aerial pages say so. Jobs,
  investment and opening dates are the operators' own announcements (data/vec/escuzar_pole.json), shown in a table
  headed "not checked here".
- **Policy, first pass (web search of 15 Nov 2026, pages not read in full — check before quoting)**: the estate is now
  branded CITAI (private capital, about 400 ha reported); land for the accelerator ceded by the Ayuntamiento de Escúzar
  to the Ministry of Science (agreement of January 2022); Junta de Andalucía, Acuerdo of 21 Feb 2023: IFMIF-DONES
  assigned to the Unidad Aceleradora de Proyectos de Interés Estratégico; a strategic plan commissioned to the PTS
  (March 2023); access road opened Sept 2024, a 9 km connection to the A-44 readied for public information (Oct 2025);
  Dec 2025: €99.87 M subsidy, total investment reported as €862.47 M (the atlas still stores "~€730 M"). Escúzar is
  **not** among the 34 POTAUG municipalities of the list the atlas uses (es.wikipedia) — to confirm in the plan. **Not
  found**: the estate's own planning instrument (municipal plan / plan parcial). Two "áreas de oportunidad" PDFs on
  juntadeandalucia.es turned out to be Seville's plan (POTAUS) — not used.
- **Not done yet for the factory set**: the planning instrument, the phenomenon wording, the human scale; publishing on
  the site.

**The base over time (owner request, 15 Nov 2026: how the place grew, crowding, how it could grow, how the built-up
grew).** `tools/build_ex21_time.py` (`CATASTRO` = folder with the INSPIRE building files of Armilla 18022, Churriana
18064, Las Gabias 18083, Ogíjares 18148, Alhendín 18015, Cúllar Vega 18058, Granada 18900; `INE` = folder with
t2871.json; `MTN50` = the frame's 1931 GetMap) → `data/ex21/time.json`, `built_period.png` (2 m/px, colour = period of
construction), `density.png` (dwellings/ha, 100 m cells), `edge_land.png` (open cells next to the towns, by ceiling).
`js/ex21.js`: `readyTime`, `drawTime(…{only:'built'|'density'|'edge'|'photo', photo})`, `drawDwellChart`, `drawPopChart`,
`timeLegend`; strings `x36.*`. Pages: `tools/ex21_pages/time.py` (the history sheet needs the ten pictures in
`exports/ex21_time/hist/`: IGN WMS primera-edicion-mtn `MTN50`, pnoa-historico `AMS_1956-1957`, `Interministerial_1973-1986`,
`Nacional_1981-1986`, `OLISTAT`, `SIGPAC`, `PNOA2004/2010/2016`, and pnoa-ma for 2022 — `PNOA2024` returned an empty
image for this frame). Findings: the 1931 MTN50 shows a small "Aeródromo" (~44 ha by colour, approximate) where the
base is now 371 ha; OLISTAT 1997–98 masks the base white; dwellings in today's buildings by decade peak in the 2000s
(~21,500 in the five towns) and fall after 2008; residents of the five towns 2015 → 2025 +15.3 %; scenario (pace of
2015–2025 continued): 91,476 → ~121,555 in 2045, ~14,200 more dwellings at 2.12 residents per recorded dwelling;
hypothetical: the base's 371 ha at the towns' median density (14 dwellings/ha) ≈ 5,200 dwellings / 11,000 residents.
Open land next to the towns (100 m cells): 513 ha with no ceiling below 60 m, 243 ha at 30–60 m, 128 ha at 15–30 m,
39 ha at 0–15 m. All labelled as scenario / measurement, not plan.

**Open (waiting for the owner):** language of the hand-in (he / ar / en) — it blocks the texts and the sheet; which
four areas go on the A1; how the city maps sit on the A1 (one 1:10,000 map is 640 × 560 mm and nearly fills an
841 × 594 mm sheet — proposal: one main map at 1:10,000 cropped to the base and its band, the other three small at
1:25,000); film or collage for the human scale. **To do then:** the phenomenon sentence, the draft and final text
(≤ 150 words) with the two-sentence strategy, a page of policy excerpts, the human-scale sketch, the A1 sheet.

## 42. Exercise 2.2 "Interest groups" — stage 1 (22 Nov 2026), on branch `claude/busy-thompson-newzwc` (print only, not on the site)
**Groups (owner: "طيب اعمل", 22 Nov):** private developer · residents of the five towns · Ministry of Defence (a case-specific
group, allowed by the brief). **Shared frame:** the north edge, Churriana de la Vega | Armilla, 710 × 570 m
(443390–444100 E, 4110420–4110990 N, EPSG:25830) = the 1:1000 map on an A1 landscape sheet. **Shared section line S–S:**
350 m square to the north fence from (443807, 4110985), fence at 228 m, 122 m into the base (chosen as the line, tried
every 20 m along the strip, that cuts the most buildings). **The empty strip:** two Catastro parcels, 16,736 m², between
Avenida de Poniente (metro extension) and Calle Santa Lucía; 2,298 Catastro dwellings within 400 m, 688 within 200 m.
Flight ceiling over the strip 13–17 m above the ground (RD 118/2019 surfaces minus MDT25, smoothed over ~30 m).
- Data: `tools/build_ex22_frame.py` → `data/ex22/frame.json` (Catastro buildings with floors/use/year/dwellings, Catastro
  parcels, OSM streets/land use/places/base/metro extension, municipal line, 10 m grid of ground + limit, the section's
  samples and cuts). Needs the Catastro BU and CP downloads and the easement KMZ (env CATASTRO, CP_DIR, KMZ_DIR).
- Sheets (`tools/ex22_pages/`, SVG → Chromium vector PDF A1 + pdftoppm PNG): `positions.py` (00 three positions, short
  programmes, the analysis behind them, schematic intents on the frame, where they meet and clash), `plan.py <out> residents`
  (01 plan 1:1000), `section.py <out> residents` (02 plan strip + section today + section with the proposal, 1:500).
  `_ex22.py` holds the palette (read from js/palette.js via node), ONE line-weight table and ONE type table for all groups;
  `groups.py` holds the shared ground and each group's proposal as geometry, so plan and section draw the same things.
- Developer and Defence are drawn as schematic intents only (positions sheet); their 1:1000 plans and 1:500 sections are
  stage 2 (Wed 25.11), with the 1:250 area at one point for all three, street views + 3D, the comparison board with the
  collision map, the phenomenon text (A4) and the corrected 2.1 A1 sheet.
- **Section buildings (owner, 22 Nov: "more detail … black and white" → "more texture" → "like the last 2.1 sections: textures and
  the houses' real shapes"):** `tools/ex22_pages/_bw.py`. Cut buildings: black walls and slabs, the roof as the façade photo shows it
  (clay tiles = a pitched roof, pitch schematic). Buildings up to 40 m beyond the line: drawn from what was read by eye from the
  Catastro's façade photo of each parcel (`data/ex22/facades.json`, 19 parcels, photos of 2 June 2014 — the photos themselves stay
  out of the repo): wall, base, roof, balconies, hoods, shutters, doors, garden walls, gates; number and place of openings
  schematic. 40–100 m beyond: outlines only. Ground: a black cut band over a stippled soil, hatched on the base side; the air above
  the ceiling hatched. Proposal in the same manner, in red. Textures are EXPLICIT lines and dots (`_bw.tex`), not SVG `<pattern>`
  fills: patterns made Chromium's PDF 20 MB and slow to rasterise; explicit geometry gives 2.3 MB.
- Fonts: Google's `latin` subset of IBM Plex Sans lacks ≈ → ←; `_ex22.export` asks for them by name (`&text=`), otherwise the PDF
  embeds a fallback serif for those signs (check with `pdffonts`).
- Honesty notes on the sheets: proposals schematic; heights = floors × 3 m (estimate); the fence height is not mapped; the
  metro extension's stops have no published positions ("M?" = a stop the residents ask for); Defence's "no gatherings under
  the approach" is our reading on the model of US air-base land-use zones, not a published rule for Armilla; the developer's
  homes are estimates (drawn blocks × 4 floors ÷ 100 m²; base land × 64 homes/ha, Sde Dov's planned density).

### 42.1 The developer's and Defence's plan 1:1000 and section 1:500 (23 Nov 2026)
- `python3 tools/ex22_pages/plan.py <out> developer|defence` and `section.py <out> developer|defence` (residents is the default).
  Geometry in `groups.developer()` / `groups.defence()`; the positions sheet reads the same numbers.
- Developer (2.2-D): bars parallel to the fence plus a row on Avenida de Poniente; each block as high as the ceiling allows,
  1 m under it (floors of 3 m + 0.6 m parapet) → 3–5 floors, ≈ 135 homes; shops on the avenue row; station square at San
  Cayetano; private garden court over one parking level; phase 2 on the base (dashed, 5 floors drawn — it pierces today's
  ceiling, so only if the base leaves and the easements are lifted), ≈ 1,409 homes at Sde Dov's density. All schematic.
- Defence (2.2-M): easements kept (ceiling redrawn red); the strip open (crops or meadow, no buildings, no gatherings —
  our reading); inside the fence a 6 m clear zone, an inner fence, a 4 m patrol road, masts every ~60 m (schematic).
- Section people/cars/metro are flat-colour figures from the palette (`_bw.figure`, `car_flat`, `tram_flat`); façades behind
  the cut are opaque in a warm-grey line; proposed trees use the owner's tree PNGs from `TREE_IMAGES` (never committed).

### 42.2 Three more edge areas for the residents (23 Nov 2026, owner's circles on 2.1 map 02)
- Frames: `data/ex22/frame_W|E|S.json`, built by `tools/build_ex22_frame.py` with env `FRAME`, `SEC_A` (outer end of the line),
  `SEC_LEN`, `STRIP_PTS`, `OUT` (the builder now reads all five towns' Catastro and adds OSM water + water crossings):
  W `FRAME=441616,4109365,442326,4109935 SEC_A=441922,4109529 STRIP_PTS=441990,4109700`;
  E `FRAME=443799,4109484,444509,4110054 SEC_A=444283,4109751 STRIP_PTS=444120,4109780`;
  S `FRAME=443432,4107739,444142,4108309 SEC_A=443794,4107894 STRIP_PTS=443790,4108080`.
- Proposals in `tools/ex22_pages/edges.py` (typed elements shared by plan and section); sheets with
  `AREA=W|E|S python3 tools/ex22_pages/plan.py <out> residents` and `section.py` (codes 2.2-RW / RE / RS).
  W: river park on the Río Dílar between the ring road and the fence (banks replanted, walk, footbridges, rest stop).
  E: farm park on the field by Carretera de Sierra Nevada (allotments, orchard, meadow, tree row, farm hall, crossings).
  S: river square at the south tip's dead end, banks replanted, walks along the Dílar and the Acequia Nueva, footbridges.
- River channels in the sections are schematic (width/depth not surveyed); on W and E the flight ceiling is 50–65 m up
  and is noted above the drawing instead of drawn.
- 23 Nov (later): the developer and Defence on the three edge areas too: `AREA=W|E|S … plan.py/section.py <out> developer|defence`
  (`edges.developer` / `edges.defence`; codes 2.2-DW…MS). Developer: bars parallel to the fence on the same open land, as high as
  the ceiling allows (1 m under it) and at most 6 floors (our cap), 20 m from the river (our assumption), courts over parking,
  phase 2 on the base. Defence: the north-edge security band and the open land kept open. All 25 stage-1 sheets in one PDF.

### 42.3 West-edge sketches over the owner's drone photo (24 Nov 2026)
- `tools/ex22_pages/sketch_w.py <photo> <out>`: hand-drawn marker sketches (today, residents, developer, Defence) and a
  build-up GIF each; `GUIDE=1` writes the same drawings without any text (`*_guide.jpg`), as position guides for an image AI.
  The photo (black and white) is the owner's and is never committed.
- The developer's bars are drawn in the photo's perspective: a pinhole camera fitted to the road (lane edges 7 m apart, assumed;
  horizon y = 19; lens f = 1279 px assumed; ~40 m up, ~17° down; check: the farm shed comes out 10.8 m wide, ~5 m eaves).
  Bars placed as on sheet 2.2-DW (22 m or more from the river, 4 m or more inside the fence, parallel to it, 40 × 12 m, 6 floors);
  phase 2 on the sheet's 74 × 54 m grid, dashed. Ground taken flat (MDT25: 2–4 m above the river, base 1–5 m higher).
- Paused (owner switched to image-AI prompts, 24 Nov): `tools/ex22_pages/walk3d_export.py <ex22_N_residents_full.json> <scene.json>`
  + `walk3d.html` (three.js r128 from cdnjs): a walkable 3D scene of the residents' north edge with a "market walk": 20 shop
  pavilions (1–2 floors, each checked under the flight ceiling) and a covered market opposite the San Cayetano stop; walk / model
  views and six viewpoints. Shops, uses, names and sizes are ours (examples). Not published, not on the site.
- Build-up GIFs of the west edge (24 Nov, owner's pictures from an image chat: red line drawings added step by step):
  `tools/ex22_pages/fade_gif.py <out> <name> <opacity> <photo|auto|auto:img,img> <step1> …` lifts the red ink off each step and lays it
  over ONE photo faded on white (owner: 40 %, each layer at once, 0.6 s per step, no fades); `auto` rebuilds the clean photo when
  it was not sent. `tools/ex22_pages/together_gif.py <out> <name> <stack|row|grid> "<label | source>=<prefix>" …` puts the three
  build-ups on one board (stack for a phone, grid for a 16:9 screen); IBM Plex Sans (owner: no handwriting font here; TTFs made
  from the npm package `@ibm/plex-sans` with fontTools, FONT_DIR, never committed); the GIF palette keeps the text inks exact.
  HONESTY: the developer's steps are drawn over the owner's site photo; the residents' and Defence's steps came back on an
  AI-GENERATED view (hangars, straight fence: not the site). Every board says so above each panel and in its caption; keep that
  until those two are redone over the site photo. Nothing of this (pictures, GIFs, fonts) is in the repository.

### 42.4 Presentation maps (27–29 Nov 2026) and the full-page A1 set
All in `tools/ex22_pages/`, print/presentation only (not on the site, not in the tests); outputs, fonts, photos, downloaded data and
the owner's drafts are never committed. One neutral base (black, white, light greys), the subject of each map in the studio red.
- **Base plan** `base_plan.py <frame.json> <out>`: the owner's last choice is `LIGHTER=1 ROADS_BLACK=1 RIVER_TONE=white` at
  1:25,000 (`RES=2.1165` → 9933 × 7016 px = A1 at 300 dpi); `plan_labels.py` adds names and the metro (`METRO_BLACK=1`,
  `METRO_RED=1`, `NO_METRO=1`, `GRANADA_AT=lon,lat`). `BOTH=1` also writes `base_plan_noscale.png` (for maps that draw their own bar).
- **Full A1 page at 1:25,000** (owner, 29 Nov: "every map on A1, no frame, the map over the whole page"). A1 landscape is
  21,025 × 14,850 m; the atlas's data is only 20 km wide (hence the old 800 mm plan with a white strip each side). The frame is now
  `435127.5 4106200 456152.5 4121050` (the old one widened by 512.5 m each side, so nothing moved on the page):
  1. `osm_extra.py <dir>` — OSM API for the two side bands (buildings, streets, land use, water, accommodation), same properties
     as the atlas tiles; a feature is used only when the atlas lacks its id (`EXTRA_VEC=<dir>` in `city_frame_data.py`,
     `income_rent_map.py`). The atlas's own buildings stop at x = 436,400: the west of Santa Fe was missing before.
  2. `dem_extend.py <dir>` — the same IGN MDT25 from the IGN WCS for 700 m each side, matched on the seam (`DEM=<dir>/dem_ext.json`
     in `base_plan.py`). (Terrain Tiles were tried first: visibly coarser in the eastern mountains.)
  3. `EXTRA_VEC=… BASE_FROM=ALL.json city_frame_data.py 435127.5 4106200 456152.5 4121050 A1F.json`, then `base_plan.py`.
  4. `a1pdf.save_a1(image, pdf)` writes the page edge to edge (JPEG quality 82, 4:4:4; about 23 MB for a plan sheet).
- **Maps on that page**: `district_outline.py albaicin|realejo` (Realejo = an approximation: built-up part of the barrio north of
  the Genil, without the Alhambra hill — say so); `tourism_map.py` (accommodation projected like the base; the draft's dots were
  10–60 m off; room counts and three visitor figures are the draft's, to be confirmed); `income_rent_map.py` (`A1=1`; income by
  census section, INE ADRH 31025; rent RISE = INE IPVA index 2015 = 100 — not a price; rent LEVEL = Agencia Tributaria IRPF housing
  statistics 2024, €/m², only municipalities over 20,000 residents: none for Churriana, Ogíjares, Alhendín; `AEAT=<json>`);
  `history_growth.py` (`A1=1 BG=… FRAME=…`, `CLIP_MUNI=1 PLACES_PLAIN=1 NO_PLACE_NAMES=1`);
  `map_spain_relief.py` (`PAGE=A1`: Spain about 1:1,852,000, the province about 1:300,000).
- The slide versions (16:9) of the same maps keep their own frames and are unchanged by the A1 modes (checked pixel for pixel for
  the income and rent maps).

### 42.5 Presentation work of 30 Nov – 1 Dec 2026 (16:9 slides, Granada 2076, Zona Norte, an animation)
All in `tools/ex22_pages/`, presentation only (not on the site, not in the tests); outputs, fonts, downloads never committed.
- **16:9 slides (3840 × 2160, no scale bar, no north arrow, key bottom left, English)**: `tourism_map.py` (`SLIDE=1`, `SLIDE_OY`),
  `income_rent_map.py` (`NO_SCALE=1 FRAME=x0,y0,x1,y1`; the income classes always come from the reference frame, so slide and A1
  sheet agree; `DUMP=<file.npz>` writes its layers and stops). A frame wider than the base plan fades to white at the sides: the
  owner rejected that ("fill them, they must not be white") — build a wider plan first (frame `432440 4106200 458840 4121050`:
  `osm_extra.py`, `dem_extend.py`, `city_frame_data.py`, `base_plan.py`, as in §42.4; about 11 GB of RAM, run it alone).
- **Single maps**: `zoom_circle.py` (magnifier on the Albaicín; `FLOORS=1 FLOORS_IN=albaicin`, `ALH_DOT=0 ALH_NAME=0`),
  `river_mark.py` (Genil and Darro in red, the vaulted Darro dashed), `history_growth.py RIVERS_RED=1`,
  `city_decline_map.py` (`FILL_EDGE=1`, or `CITY_POLY=<ring.json>` made by `studio_outline.py` from the owner's Map Studio line).
- **Granada 2076** (five topics + synthesis + board): `g2076_map.py <mobility|plans|base|growth|economy|environment|synthesis>`
  (`ONLY=<key symbol>` draws one legend item alone), `g2076_board.py`. Layers traced from press images or plan sheets carry their
  error in the key (VAU-5 ±300 m, POTAUG ORD-3 ±150 m, Ogíjares PGOM); company and press claims are labelled as such.
- **Zona Norte**: `norte_map.py flood|power` (MITECO SNCZI flood zones and ARPSI; the power map shows only what sources report;
  `KEY_SCALE`, `NO_INFO=1`), `info_block.py` (figures top right).
- **"Where do people go?"**: `emcr_flows.py` counts moves between municipalities in INE's EMCR microdata (2023–2025: 4,343 people
  from the city of Granada to the five towns, 3,401 back; Alhendín is named only from 2023, towns under 10,000 are blanked),
  `van3d.py` renders the low-poly van, `moving_vans.py` the video (ffmpeg; GIF by palettegen). Start and end points inside a
  municipality are schematic and the key says so.

### 42.6 Scenario drawings (1 Dec 2026): five groups on the north edge, and the west corner where the metro arrives
- **North edge, five groups** (farmers, residents, municipality, investor, Defence; programmes ours): `scen_location.py` (where
  the drawings are), `section3d.py` (oblique slice with the rules as planes), `section_persp.py` (one-point section perspective
  along Calle Santa Lucía, which points at Veleta/Mulhacén: 111° against 112°/109°), `scen_axon.py plan|section <group>` (the
  owner's last version: bird's-eye 3D, the strip in full colour, the surroundings faded and never cut away; `sasaki_axon.py` is the
  earlier try). Rules drawn: flight ceiling (RD 118/2019), the view plane to the Sierra Nevada (5.3°), Churriana PGOU 2015 MC1
  (ground + 2) applied to the strip as OUR assumption (its own zoning is unread), street axes continued.
- **Trees**: `tree_sprite.py` — the owner chose the leafy diagram trees of his references in varied greens (after asking for red,
  grey and black only on these sheets); `TREE_TONE=green|red|olive|grey`.
- **West corner** (owner's marks on the location map: a red rectangle over Las Gabias / Los Llanos, an orange shape over the
  base's north-west corner; "deal with the train line and the stations, how people reach them, what could be there; more detail so a
  home, a school and a public place differ; an option that builds on top of existing buildings, with heights; one drawing with
  phases, one with details"):
  `FRAME=440950,4109300,442450,4110900 SEC_A=441500,4110700 STRIP_PTS=441700,4110450 OUT=data/ex22/frame_NW.json` with
  `tools/build_ex22_frame.py` (needs CATASTRO, CP_DIR, KMZ_DIR) → `west_design.py` (data + design geometry + every number; run it
  alone for a check over the PNOA orthophoto) → `axo.py` (drawing kit: façades by use, added floors, market roof, trees, arrows,
  tags) → `west_plan.py detail|phases` (`PALETTE=red`: no blue school, no sand squares).
  What it rests on: the Prolongación Sur's stops La Gloria, Los Chopos, Las Gabias (Junta de Andalucía; the track and the terminus
  from OSM); 500 m around a stop, the Junta's own measure; Catastro parcels without a building, checked on the orthophoto.
  HONESTY, written on the sheets: the Los Chopos stop's position is NOT published (placed where the track meets the Vial del
  Machuchón, ±100 m); "floors added up to the street's own height" is our rule, Las Gabias's ordinance is unread; the row houses are
  denser than the detached villas around them (said in the caption); the school rests only on the atlas's OSM facility layer
  ("nearest school mapped about 1 km away, the map may be incomplete"); the corner quarter is "only if the base opens"; the
  flight ceiling is 74–98 m here and does not bind; trees inside existing parks are schematic.

### 42.7 Planning alternatives on the owner's planning area (2–5 Dec 2026): land-use diagram and schematic masterplan
All in `tools/ex22_pages/`, print only (not on the site, not in the tests), English labels. The earlier work of these days has its
story in the docstrings: `triangle_programme.py` / `triangle_view.py` (the open triangle at the west corner), `base_psd_2500.py`
(layered Photoshop base 1:2,500 of the whole base and the five towns; writes the flat JPEG and `layers_png/` used below),
`owner_scheme_map.py` (the owner's annotated aerial → `owner_scheme_25830.geojson`: boundary, west/east parts, park, train lines,
all traced from a hand sketch, ±15 m).
- **The brief (owner, 5 Dec):** one alternative per interest group (municipalities, farmers, residents, developers), each discussed
  on its own; do not start a graphic stage before he asks. Common to every alternative: a linear river park, the street grid of
  Churriana continued, foot + cycle links between the towns, a buffer to the base, links to farmland, river protection. Housing and
  education are NOT assumed legal (safety, noise and height limits unchecked): every share is labelled a planning hypothesis.
  One colour key, one base and one boundary for all alternatives.
- **The planning area:** only the WEST part of the base (the blue triangle on the owner's map), 1.69 km²; the east (red) part stays
  an active air base. **New base boundary (owner's sketch of 5 Dec): parallel to the runway.** The traced line (5.45° on the grid)
  is turned about its midpoint onto the runway's bearing (2.29°; thresholds from RD 118/2019 art. 3), so the area stays 1.692 km²
  and the line runs 395 m from the runway axis all along. Turning it about the north-east corner would give 1.793 km² (343 m from
  the axis), about the south end 1.593 km² (447 m): the owner has not chosen between them — the midpoint is our reading.
- **Train line (owner's blue dotted line; "make the train pass like this"):** from today's metro terminus (Armilla station,
  `data/vec/south_metro.json`) along the road north of the fence, on a 12 m reserve that widens the north-edge street inside the
  planning area, on the existing road through Las Gabias (no demolition); a branch turns south 36 m inside the new boundary (in the
  buffer), rounds the south tip of the base (the gap between the fence and the river is only 18–21 m: a 40 m curve, light-rail
  geometry, to be engineered) and runs on between the river and the fence, then along the owner's traced line. Schematic, no stations.
  OPEN: the owner has not said whether this replaces OpenStreetMap's planned metro route through Churriana (still drawn thin on
  the A3 sheet, with its own key entry) or adds to it, nor where the stations go.
- **`alt_landuse.py <alternative> <scheme geojson> <A1F.json> <flat 1:2500 jpg> <out>`** (A3 landscape): zones as whole pieces
  (the owner: "gather all the squares"), the river park on the owner's drawn line, his north-east employment outline, the school on
  the vacant Las Gabias plot, the height limit under 30 m (our approximation of the RD 118/2019 surfaces). Its geometry part (up to
  the `# --- sheet` marker) is the single definition of boundary, streets, zones, park, buffer, train and the colour key `KEY`.
- **`alt_masterplan.py <alternative> <scheme geojson> <A1F.json> <bau_solids.json> <out>`** (A1 portrait, 1:5000; `SCALE=0.3` for a
  quick look, `LAYERS=` chooses the four diagrams): executes that geometry part and develops the zones into footprints, gardens,
  streets and trees. What the owner asked for, in order: the page divided like his reference (map left, a column of FOUR one-layer
  diagrams right, key below); NO aerial photo — a drawn base, white ground, existing buildings in grey with a soft shadow
  (today + the 2040 projection `bau_solids.json`: he counts both as the present state); the reference's colours (sage greens,
  pale pink paving, peach sports grounds, blue-white roofs, black type, one red accent, navy dots); the river in blue; NOT the
  language of the old programme sheet (olive roofs, washed-out base, coloured track lines).
  Everything inside the planning area is a design hypothesis and the sheet says so: 154 schematic buildings, about 538,000 m² of
  flats → about 5,100 homes (footprint × assumed 4–5 floors × 0.85 ÷ 90 m²), an estimate.
- **Units (owner, Dec 2026):** m / km and m² / km² only, never hectares (also in CLAUDE.md).
- **Inputs are not in the repo:** `A1F.json` (frame data of the 1:2500 base: buildings, parcels, streets, water, base),
  `bau_solids.json` (`west_plan.py BASELINE=1 DUMP_SOLIDS`), the scheme geojson and the flat base. Outputs are never committed.
  Images sent to the owner in the app must be at most 8000 px on the long side (A1 at 300 dpi is 9933 px: send a PDF and a reduced JPEG).
- **All four alternatives (owner, 6 Dec: "make all the groups: residents, farmers, investors"):** each entry of `ALTS` in
  `alt_landuse.py` has a zoning rule `rule_<alt>(u, v, dB, dc, in_ow)` (block position in the local frame, distance to the new
  boundary and to the alternative's core), its density (`house`: low 2 / mid 4–5 / high 6–7 floors), names, key labels, map-label
  positions (`lab_uv`, `mp_labels`), the public facilities to place (`civic_fns`, each on the largest public plot that holds it;
  plots left over are drawn as "public land kept as park") and the names of the largest work plots (`work_names`). Outputs are
  `alt<n>_<alt>_landuse.png` / `_masterplan.png`. 2 residents: central park on the green link, local facilities round it,
  workshops by the buffer. 3 farmers: all land south of the boulevard back to fields and orchards (crop strips, furrows, hedgerows,
  ditches — schematic), agri-food hub by the train, farm school, low-rise homes. 4 investors: 6–7-floor courtyard blocks, a double
  row of shops, a business park, only the public reserve (legal shares to check). Homes figures are estimates (rounded to 100).
- **Map Studio** (the owner's private artifact) carries the land-use sheet as a built-in map with coordinates (`geo.aff`: z16
  Web-Mercator pixels relative to its tile origin → sheet pixels; fit it from the map frame's corners); the masterplan goes in the same way.
- **Street sketches and masterplans on the owner's own street networks (6 Dec 2026):** the owner drew a street network on each
  alternative (black = streets for cars, blue = on foot) and corrected it several times; `tools/ex22_pages/owner_nets.py` holds the
  four networks, redrawn smooth in the local frame (`owner_net(alt, BUFROAD)`: `main` / `sec` streets for cars, `ped` pedestrian
  streets, `green` car-free paths, roundabouts, plain junctions, stations). One definition for both drawings: `alt_sketch.py`
  (the sketch on the programme base, `OWNERNET=1`; `COMMON=1` the common base, `FADE=<0–1>` in `alt_landuse.py` fades the
  surrounding map) and `alt_masterplan.py` with `NEWNET=1`, which execs `mp_newnet.py` (the masterplan on that network).
  Flags per alternative for the masterplans: residents `NOSCHOOL=1` (no Las Gabias school plot), farmers `OWNERZ=1` (his zone
  markup), investors `NOSPINE=1` (a street where the green link was), municipalities none; `SCALE=0.35` for a quick look,
  `ONLY_MAP=1`, `NN_DEBUG=1` (placements), `DUMP_NN=<pkl>`. The owner then asked (same day) for "movement and ways between the
  buildings, smart and with a reason; different building shapes, each with a reason; on the north shop street one very long
  building that links them all, cut where a street for cars crosses it and open underneath where a way on foot crosses it".
  `mp_newnet.py` draws this as ten design moves, lettered on the map and explained in a "DESIGN MOVES · WHY" box at the map's
  bottom-left (letters go to the best place not covering a name, number or station): A the long building along the train
  (shops below, homes above; cut only by streets for cars), B open passages under it (Churriana's streets, the green link,
  station gates, walks), C numbered main walks (blue dashes; each with a title and a reason in `NN_WALKS`), D car-free lanes on
  Churriana's old street lines (a block can be crossed on foot about every 150 m), E U-shaped courtyards open to the green,
  F point houses by the river park, G L-shaped pairs in the quiet middle, H closed blocks on the busy streets, I halls parallel
  to the base (offices only where a block's side is straight: no wedge buildings), J courtyard farmsteads (farmers).
  Public facilities are placed before the homes, on the public plot nearest the square, with fallbacks (smaller setback, plots
  merged across lanes, then a block of homes — Alt 4's school and sports hall end up there because the new streets cut the
  public land; the run prints it). Zones are converted to the local frame with `ZNL` (`Lc(...).buffer(0)`): the affine
  transform made some zones invalid and their blocks vanished. Carriageways are darker with a kerb; the land-use balance is
  recomputed from the final zones (streets for cars are counted inside each zone; the remaining row is the train reserve);
  zone names are dropped where the zone has gone (Alt 3: no homes zone) and moved off numbers and walks; the walks are drawn
  under the numbers and names. Sheets are A1 portrait as before (map + four layer diagrams on the right + key, numbered places,
  scale, land-use balance, programme, hypothesis below). Homes (estimates): Alt 1 ≈ 5,100, Alt 2 ≈ 8,500, Alt 3 ≈ 900,
  Alt 4 ≈ 14,800. Delivered as JPG (≤ 8000 px) + A1 PDF; outputs, fonts and inputs stay in the scratchpad, not in the repo.
- **Still open:** a section (no line or heights agreed); the owner's questions — the Las Gabias school out of every alternative or
  only Alt 2? the green link in the common base? the white fade on the four alternative sheets too?

### 42.8 The adopted base design in two steps, and the rings (23 Dec 2026)
- **Adopted by the owner (23 Dec 2026):** "Half now, all later" — one design in two steps. Step 1: the base stays, the west half is built
  (metro and shops on the Churriana edge, streets go on, higher when farther from the fence, a green hill with work behind it, river park
  with one walk and bike loop, school and health within 10 minutes). Step 2: the base leaves, the same streets go on to Armilla, the hill
  becomes the middle park, the runway a walk, the old buildings museum / library / town offices. No source says the base will leave:
  step 2 is a scenario.
- **Always (owner, 23 Dec 2026):** every map shows the houses the plans in force allow on Churriana's empty plots (the projection to 2040,
  170 footprints, `west_plan.py BASELINE=1 DUMP_BAU=…`) as part of the present state. Run every board script with `BAU=<bau.json>`
  (`skeleton_45.py`, `skeleton_board.py`, `civic_corridor.py` read it) and give it present layers with the same houses painted in layer_00.
- Scripts in `tools/ex22_pages/` (usage in each header): `bone_all_base.py` → `bone_centres.py` → `bone_blocks.py` (geometry, `HALF=1|2`,
  `CEIL`, `DUMP`), `front_board.py` (whole or half base), `steps_board.py` (the two steps), `board_parts.py` (icons),
  `flight_ceiling.py <kmz dir> <out.npz> [x0,y0,x1,y1]` (RD 118/2019 surfaces; approximate, not the legal value).
- **The rings** (the base stays whole, the city grows round it): `rings_plan.py` (geometry, about 2 min, pickled by the caller) and
  `rings_city.py` (board). Belt 190–250 m from the base only shops, public places and gardens (2 floors); ring 1 3 floors, ring 2 4,
  ring 3 6, always at least 1 m under the ceiling; only on land without buildings and within 640 m of a stop; new metro 7.5 km with 10
  stops closing a ring with the south extension; bike loop 8.6 km. Checked: 0 m² on houses, about 95 % of homes near school and health
  (640 m straight line), about 19,000 homes (estimate, 120 m² gross each).
- Outputs, the KMZ files, `bau.json`, fonts and present layers stay in the scratchpad, not in the repo.

**Train and closed blocks (owner, 23 Dec 2026, on the two steps and the half-base board).** A train line runs where the owner drew it: from the new
metro line along the foot of the hill, over the river, towards Alhendín (the town in that direction; the owner gave no name). Drawn like the new
metro line (blue dashes, same rings), one legend entry "New metro and train". From the fence: hill 46 m, two tracks 10 m, street 12 m, work
buildings (`HLW, TRK, STR` in `front_board.py`, the same numbers in plan and section). 3.1 km on the map, 3 stations (867 and 690 m apart), no house and no new block touched.
Blocks are drawn closed, without the green court (`blocks()` with HALF); the homes estimate is unchanged and still counts courts, and section 1 still
shows a courtyard behind the shops. Older maps keep the open blocks.
Open point: beside the runway the approximate flight ceiling is lower than 7 m on about 780 m of the line (lower than 5.5 m on 440 m, lowest 2.4 m), so while the
base stays a train with wires cannot run there on the ground, and the 4.6 m hill is too high there too. Proposed: the train under the hill on that stretch; the owner answered to leave it
as it is (23 Dec).

**The whole base as one board (23 Dec 2026):** `all_board.py` (run like `steps_board.py`, writes `all.html`) lays step 2 out like the half-base board:
same map as step 2, six principles, the shopping front, the street sections, section 1, and section 2 measured on the plan at y = 4110200 (work 29 m, street 12,
train 10, hill 46, homes 4 floors, shops with homes above 5 floors, runway walk 34 m). It replaces the older one-go plan of `front_board.py` without HALF.
Measured: a school within 640 m of every home, a health centre for 89 % (the south-east corner is farther), so the board speaks of the school only.

**Mentors' feedback and a new start (23 Dec 2026):** the mentors found the boards too generic, "too cute" and plainly AI-made; they want one clear agenda per
alternative, tied to this place, on a present-state map, with pros and cons: two agendas for building on the whole base, two for a part of it. Their examples:
the Tel Aviv strategic plan's "possible future" slides (one line map for all, one idea, one colour, 3 or 4 labels).
The common base map is `present_base_map.py` (frame of `g2076_map.py`): today's metro with line 1 to Granada, base boundary, river, Parque Periurbano,
Catastro parcels, buildings, and the 170 houses of the 2040 projection in west Churriana drawn like the others (owner's request). The inside of the base is left clean.
With `TRAIN=tools/ex22_pages/train_route.json` it draws, over the whole map at 45 %, the owner's new train route (sketch of 23 Dec, laid on the streets: 10.8 km, 14 stops)
and the new base boundary west of the runway (1.54 km2 stays, 2.17 km2 freed). The Armilla stop moves to the start of the new train (owner). In Armilla the route follows Calle Real de Motril and Calle Tierno Galván (owner, 23 Dec), not Calle Granada and Calle Alhamar (5.6 m between buildings at the narrowest). Narrowest place now 9.2 m, by the Armilla stop.
`STEP=1` to `6` draws the sequence the owner asked for (23 Dec): pale map; base divided (2.17 km2 opened, 1.54 km2 stays); train; river;
river and today's park; the park goes on along the river (0.29 km2, 3.5 km of river, `river_park` in `train_route.json`).
`dead_ends.py` marks the 13 dead ends on it and draws each close up with the shortest way to open it. With the base divided only 2 open into the
new neighbourhood (2, 3; at 3 a building is in the way), 3 meet the river park (1, 12, 13) and 8 can only join the road beside the base that stays.
About 12 streets of Churriana already reach the road along the opened part and could go on into it: those are the real seams.
How they open (owner: cars stay cars, walks stay walks; `dead_openmap`, `dead_openzoom`): cars 2 by Camino Chirivi onto the old base track, 3 by Calle Dalias
(its own end has buildings, none goes), both to the middle train stop; 7, 8, 9 joined, out at today's roundabout; 10, 11 out by Calle Nicaragua. Walks 4, 5, 6, 12 join the
bike path of today round the base; 1 and 13 are joined by 3.1 km along the river (2.8 km already has a path of today beside it), which closes the ring.
**Decided (owner, 23 Dec), `dead_short`:** what cannot open now stays closed until the whole-base alternative, and of a group close together only one opens.
Now: 2 (cars), 1, 4, 13 (walk). With the whole base: 5 (walk) and 7 (cars, for the group 6 to 11, opposite the base gate). Closed: 3, 6, 8 to 12.
**Work strip (owner, 23 Dec), `work_strip.py`:** offices with shops on the ground floor in a 121 m strip beside the new train, a new street west of it (3.1 km, over the
Dílar and beside the train to the Alhendín roundabout). Street 3 (straight, by Calle Dalias to the middle stop) replaces street 2, whose bends were those of the old base track.
Approximate flight ceiling: 58 to 73 m on the north six blocks (drawn 5 floors), 7 to 13 m on the south seven (1 to 2 floors). Shops 47,000 m2 + offices 187,000 m2 north, 80,000 m2 south.
**Street layer (owner, 23 Dec), `street_layer.py`** (map, layered SVG, four joints close up): street 2 is back (1.4 km, from Camino Chirivi). Street 3 goes on from Calle Dalias,
the new street from Calle Toril. The new street now ends after 1.9 km with a bridge into the Circunvalación Las Gabias - Alhendín, which already runs beside the train to the
Alhendín roundabout, so the 1.2 km parallel street drawn before is dropped (this replaces the 3.1 km above).
**One layer at a time (owner, 23 Dec), `one_by_one.py`:** 12 maps in one frame, each with one layer in full colour and the others at 20 % opacity (`FADE`), a 13th with all of them, and a layered SVG.
Order fixed by the owner (23 Dec): the map as it is, the same map pale, base divided, train, river, river park, walk and bike, streets today, dead ends, streets we join, new streets, offices and shops, all together. No page for the buildings. The pale map is the ground of every page (`one_by_one.py` takes the two STEP=1 maps, FADE and PALE 1 / .45); no metro page, the metro is on the first two.

**Folded sheet (25 Dec):** `tools/ex22_pages/folded_sheet.py` holds the layout of the course's folded sheet once (47 x 32 cm, 6 x 2 panels a side, Hebrew + English) and writes it as an InDesign IDML, a PDF and an HTML page into a package folder. Order: `sheet_maps.py` (redrawn maps as SVG: five readings, five towns, dead ends, streets) -> `folded_links.py` (pictures cut to print size into `Links/`) -> `folded_sheet.py <package>`. Side 1: 01–05 and the long section; side 2: only 06; the rest stays empty on purpose. Owner's decisions: no programmes (four alternatives, land-use shares), no "Streets that go on" map, and nothing of the proposal (old section 07: title, figures, six layer circles, big map). Metro colours follow the newer maps (Granada line blue, new line to Las Gabias red). The IDML was opened and rendered in Scribus, not in InDesign itself. Pictures, fonts and outputs stay outside the repo. The package goes to the owner's partner with a prompt for their own Claude.

**Unit 03, urban skeleton, whole base: "Fields and labs" (25 Dec, draft):** idea agreed with the owner in chat: the base becomes test fields with labs, because Granada already
has plant and farm research (CSIC Zaidín, IFAPA) and the tutors asked about farming. References: Wageningen (built part kept together, test fields beside it) and Adlershof (one main street from
the station). `tools/ex22_pages/skeleton_fields.py` draws it on A1 at 1:5,000: runway = main street, three centres where a cross street meets a train stop, labs only between train and runway, fields
to the river, hangars = food hall, homes only on the town edges. Opened dead ends follow the decision above (2 and 7 cars; 1, 4, 5, 13 walk). All sizes are measured on the drawing, none is a forecast.
**After Berlin (owner, 25 Dec), `skeleton_berlin.py`, draft:** the owner prefers the layout and buildings of Adlershof, with fields where Berlin has its park. Same frame and same fixed parts (train, river park,
opened dead ends, hangars). Rules read from OSM and the aerial photo of Adlershof: an open heart (0.66 km2 there) with one clear edge, a curved main street from the station, a grid along the railway with blocks of
about 80-160 m, many kinds of building in it, one round landmark. Here the grid follows the Churriana edge and the main street follows the old runway, then bends to the Circunvalación.
3D of the same draft: `DUMP=<json> BAU=<bau.json>` on `skeleton_berlin.py`, then `skeleton_berlin_3d.js` (bundle with three + esbuild from npm, outside the repo). Flat ground; floors of new buildings are a proposal
(front 5, labs 3-4, large halls 2, homes 3-4), heights of hangars and old base buildings are assumed for the picture.
South corner (owner, 25 Dec): farming college at the bend of the main street (court open to the orchards) and six blocks of student homes on the Ogíjares edge, plots for residents kept south of them. Reason found: the
university got no state money for student housing for lack of land (La Gaceta de Granada). To check: that Granada has no farming degree. No new dead end opened there (offered, not decided).
Owner's marks on the plan (25 Dec): green "سكن" = student homes along the whole Ogíjares edge to the south tip; orange "جامعة" = university buildings between the main street, the train and the river, courts open to the river.
The U-shaped farming college was crossed out by the owner (25 Dec): orchards are back in its place, only the university stays.
Map of areas without buildings (owner, 26 Dec): `skeleton_programme.py`, A1 1:10,000, the five towns' plans in force around the base, our uses as merged areas, the skeleton as arrows and signs; one `<g>` per layer, screenshots
of each layer go into a layered PSD (`--psd`). The Diputación layers were fetched again from idegranada.dipgra.es (not in the repo).
White background (owner, 26 Dec): towns as pale grey buildings and streets; the coloured town plans stay in the PSD as a folder that is off.
Same day: all fields are one area in one colour; "Roads outside that we join" follows real streets (shortest way on the street graph) from each joint to the towns.
Same day: `programme_ai.py` turns that map into an Illustrator file (48 real layers, CMYK, words as outlines) and an SVG (exact colours, live words).
Same day: whole layers: the areas run on under streets, train and squares (grown until they meet; the printed km2 are still the net blocks); every line is one group with its white edge and head; closed shapes in the .ai end on their first point (Illustrator bent the corners otherwise).

- `tools/ex22_pages/walk_map.py` (26 Dec 2026): the walk Churriana → Alhendín round the base (5.8 km against 3.9 km straight) in the style of the folded sheet; same arguments as `sheet_maps.py`. Alhambra visitors 2024, official: 2,725,378 (Junta, Red de Espacios Culturales 2024, table by facility); 2,722,161 on the older boards came from the draft and is not confirmed.
- `tools/ex22_pages/section_continue.py` + `section_continue_draw.py` (26 Dec 2026): the section from Armilla exhibition centre to Alhendín, going on from section L1 of B. Espigares Rooney's thesis (UGR 2015, hdl.handle.net/10481/40439) in its style. True scale, or `VEX=2` for heights ×2 (written on the sheet). States: 1931 (IGN map), 1970, 1990 (Catastro periods), today, unit 03 plan. Heights of hangars, base buildings and the shopping centre are assumed (no data); outputs are not committed.
- `tools/ex22_pages/skeleton_programme_v3.py` (26 Dec 2026): the programme map after the owner's own Illustrator edit (replaced by v4): areas written on the map and totalled in the key, old base with straight edges, train on the main street, homes band with one straight edge; `programme_ai.py` now handles turned labels.
- `tools/ex22_pages/skeleton_programme_v4.py` (26 Dec 2026, current version of the programme map): mood-board colours, areas only in the key, university whole on the west side of the main street, main street straight on both sides of its bend, metro of today black and all new rail lines navy, no hatching, no food workshops (owner's decision). Also writes `bare.html`, the same map without streets, walks and stops, for the owner to draw over by hand.
- `tools/ex22_pages/programme_psd.py` + `.js` (26 Dec 2026): Photoshop file of that map in plain pixel layers (live shapes and text opened badly for the owner), the fields lying under the whole base; one layer for each area, street, stop, word, 2040 house and building within 150 m of the base; farther buildings share layers by town (Photoshop's limit is 8,000 layers). npm packages ag-psd and @napi-rs/canvas, kept outside the repo.
- `tools/ex22_pages/skeleton_bubbles.py` (26 Dec 2026): the same map with the areas as flat bubbles, straight sides and round corners (owner's request; streets, colours, background and key areas unchanged); `programme_psd.py <dir> --bubbles` for its Photoshop file.
- `tools/ex22_pages/skeleton_mixed.py` (27 Dec 2026, current programme map): v4 with zebra stripes where two uses share a building (offices + shops, student homes + cafés) and, new, shops below the homes on the north side west of the main street; the north-east corner and the east stay homes only (owner). The second colour (`GROUND`) is the ground floor everywhere; the stripes are layers of their own. The PDF, .ai and .psd come from the same scripts as v4.
- `tools/ex22_pages/skeleton_streets.py` (27 Dec 2026, streets approved by the owner): alternative 2 of the whole base. Owner: no invented streets, say where each one goes on from; keep the river park and the train with its stops. Seven streets and two walks start at a street of today that ends at the base (drawn orange, numbered, named in a list) and the areas are what they cut out: 1 Calle Pío Baroja = main street with the train, ends at the Circunvalación Las Gabias - Alhendín; 2 Camino de Gabia, straight over the third stop to the Carretera de Alhendín in Las Gabias; 3 Calle Toril; 4 Camino de Churriana; 5 Calle Vigo (one bend, to miss an old building); 6 Calle Chile; 7 Calle Uruguay; walks 8 Paseo de la Ermita, 9 Calle Los Pinos (bends round an old building). No building crossed by the cars. The first-edition MTN50 (1931) shows a road close to the main street and paths close to 3 and to the west part of 5; 2 has only its name.
- `tools/ex22_pages/skeleton_centres.py` (27 Dec 2026, draft): alternative 3, same streets, park and train as alternative 2, uses moved by rules: offices and shops only round the three stops, homes go on from the towns towards the stops, university at the third stop, labs along Camino de Gabia facing the fields, student homes across the street, gardens round the old base. Homes within 400 m (straight line) of a main-street stop: 48% against 14% and 12% in alternatives 1 and 2; the cost is more homes (0.89 km² against 0.50 and 0.48) and fewer labs and gardens.
- `tools/ex22_pages/skeleton_compact.py` (27 Dec 2026, draft): alternative 4, the compact one: everything new between Calle Toril, Camino de Gabia and the east side; the west and the south stay fields (1.83 km², 49%). Streets of alternative 2, but Camino de Churriana goes on as a walk, so no road cuts the fields. Least built ground of the four; the same homes as alternative 1 would need a little more height.

- `PLAN.md` (27 Dec 2026): the owner's work plan until Wednesday 30 Dec, with tick boxes. When the owner asks "وين وصلنا؟", read it and go on from the first empty box; tick each one once the owner approves it.

**Data pack for the partner (28 Dec 2026), sources found:** POTAUG maps and rules are PDFs at `juntadeandalucia.es/export/drupaljda/01_08_restricciones_de_uso_0.pdf` (ORD-3, fields protected by productive value, arts. 3.35–3.37), `01_09_vinculacion_de_usos_1.pdf` and `01_12_normativa_0.pdf`; ORD-3 is vector and was fitted on the municipal borders (median error 16 m, 90 % under 76 m): x = 22.3058 u − 0.0760 v + 416094, y = 0.0760 u + 22.3058 v + 4131114, with u, v the rotated page points (v negative down). No protected field lies inside the base. Metropolitan bus timetables: `api.ctan.es/v1/Consorcios/3/` (`lineas`, `lineas/{id}/paradas`, `horarios_lineas?linea={id}`). Soil: WMS `REDIAM_Suelos_Andalucia`. MDT02 (sheet 1026-2) and the UGR repository only allow downloads by a person.

**Building principles (28 Dec 2026):** `tools/ex22_pages/building_principles.py` draws six principles for alternative 1 (the map with the 41 % fields), in English and Hebrew: each a tilted drawing of the base and a close view. New buildings are a schematic massing made by rules in the script (475 buildings; 5 floors on the main street, at most 3 within 45 m of a town building or 50 m of the town edge); the floors around the base are OSM: median 2, highest 5. Input `geo.json` holds the areas of `skeleton_programme_v4.py` as GeoJSON.

**Layers of alternative 1, one by one (28 Dec 2026):** `one_by_one_programme.py` makes the same kind of pages as `one_by_one.py` for alternative 1 (18 maps, one layer in colour, the others pale). Our streets end where they meet a real street; the dead ends of today are marked by their distance to our streets (60 m) or walks (70 m): 2, 4, 7 meet a street, 3 and 13 a green walk, the other eight are not joined.

**The programme map of alternative 1 as separate pictures (28 Dec 2026):** the owner rejected the restyled layer pages (`one_by_one_programme.py`) and wants the map's own graphic language kept. `programme_one_by_one.js` cuts the output of `skeleton_mixed.py` into 18 pictures, one per row of its key, plus the whole map; nothing is redrawn.

**Fields on the principles board (28 Dec 2026, owner request):** `building_principles.py` now draws plots of grain, vegetables, fruit trees, poplars and greenhouses, with trees along the walks, the main street and in the gardens. Rules: greenhouses beside the labs and the university (0.15 km² of plots), poplars within 150 m of the river (0.26), fruit trees beside the homes (0.17), grain (0.44) and vegetables (0.30) in the middle. The plots are schematic, not a survey.
Changed by the owner the same day: the greenhouses only in one place, in the middle of the west fields (0.09 km²), and the south field all trees (fruit trees, poplars by the river). Now grain 0.47, vegetables 0.25, fruit trees 0.25, poplars 0.26 km².
Then halved (28 Dec): 26 greenhouses of 58 × 13 m, 15 m apart in the rows and 32 m between the columns, on 0.07 km².

**Greenhouses on the programme map of alternative 1 (28 Dec 2026):** `skeleton_greenhouses.py` = `skeleton_mixed.py` + the 26 greenhouses of the principles board (0.07 km², inside the fields, a key row of their own; the areas of the key do not change). This is now the current map; `programme_one_by_one.js` cuts it into 19 pictures and the whole.
Then cut to 12 greenhouses (2 columns of 6) inside the square the owner drew, 0.05 km², on both the map and the principles board.

**Building shapes (28 Dec 2026):** the owner found some of the six principles weak and wants to agree on the shapes of the buildings first. `building_shapes.py` draws three shapes for each of five uses on the same 100 × 80 m of land (A = the rows drawn so far, B = proposed, C = another option). After the choice: redraw `building_principles.py` with those shapes and new principles 4 and 5.
The map of alternative 1 (greenhouses, no buildings) is in the owner's Map Studio as `alt1-v1`. The owner stopped the drawing of buildings: do not put buildings on this map until asked.

**Alternative 1, version 2: streets, water, buildings (28 Dec 2026, owner's seven notes in the Map Studio).** The owner now asked for buildings on this map, so the earlier "no buildings on it" no longer holds.
`tools/ex22_pages/town_layout.py` (geometry) + `skeleton_town.py` (the map, on top of `skeleton_greenhouses.py`, same graphic language and arguments) + `street_sections.py` (four street sections).
- Homes: the three blocks the owner drew keep their place and angle; the rest follow, gaps of 27 m, patios with two gates (summer wind W/NW, ERA5 file in `data/climate`; winter noon shadow of 4 floors = 23 m).
- A school in the east homes; in the north block a school is ADDED and the labs stay (owner's words, no kindergarten or clinic); a building on columns over the green walk.
- Water by gravity, checked on MDT25: 1 from the Dilar at the south tip (720 m) along the green walk, 2 branch through the east gardens to a pond, 3 overflow back to the river, 4 along the north homes to the river (671 m), cuts up to 1.7 m. Schematic; the river's flow and water rights are NOT checked.
- Map Studio: `alt1-v2`, beside `alt1-v1`. The Photoshop/Illustrator files are not updated yet.

**Alternative 1, version 3: a different identity for every area (28 Dec 2026, owner: "not all the houses one shape, not a patio in every building").** `town_types.py` = the building types (village of small houses, garden rows, long garden, free houses, open corners, a few patio houses; labs, offices, university types), learned from his aerials of Adlershof and Wageningen, not copied. `town_layout.py` (`build`) gives each area its own; special buildings appear once or twice only. Version 2's all-patio layout is in the git history. `type_board.py` = the nine types in 3D. Studio map `alt1-v3`; v1 and v2 stay.

**Version 4 (28 Dec 2026):** the owner likes the student homes and the north-east homes (keep them as they are) but found the north strip random with too many types. It now has two types only, in straight lines: garden rows along the train, free houses in two staggered lines along the fields. The three outlines he drew earlier are no longer kept as blocks there. Studio map `alt1-v4`.

**3D model of version 4 (28 Dec 2026):** `tools/ex22_pages/town_3d.py` runs `skeleton_town.py` and writes the same streets, water, fields and buildings as `town.json` (metres from 443000, 4109700); `tools/ex22_pages/town_3d.html` (three.js 0.160.0) shows it with seven ready views in three languages. Private artifact of the owner, not part of the atlas site; `town.json` is not committed.
Estimates in it: flat ground; 3.3 m a floor; old buildings that stay 7 m; town buildings without a floor count 2 floors; windows, roofs, crops and garden trees are schematic.

**Version 5 (28 Dec 2026):** the owner asked for big buildings instead of small ones, with fingers, in the middle. The offices and labs along the main street are now combs (`comb` in `town_layout.py`): one long body along the street, fingers 17 m wide every 41 m or so towards the green side, gardens or a glass hall between them; labs in deep blocks have the body in the middle and fingers on both sides. Nothing under 1,700 m² there. Homes, student homes, university, schools and the old base are unchanged. Studio map `alt1-v5`; the 3D page shows version 5.

**Version 6 (28 Dec 2026):** the combs of version 5 were a misreading. The owner wants huge solid buildings, nothing open inside, standing side by side like fingers. Offices and labs are now closed blocks (`thick` in `town_layout.py`), 34 to 50 m wide, across the whole plot from the street, 20 m apart, 4 floors. The rest is unchanged. Studio map `alt1-v6`; the 3D page shows version 6.

**Version 7 (28 Dec 2026):** after his aerial of Wageningen (seven buildings outlined): big buildings, 48 to 125 m, not all thin and small, each its own shape. Offices, labs and most of the university are now closed blocks of seven shapes (`BIG` in `town_types.py`: pentagon, cut square, plinth with two volumes, thick L, cluster, twin, wedge), 2 to 4 floors, 20 m apart (`chunks` in `town_layout.py`). The crescent and the pond house of the university stay. Shapes are learned from the picture, not copied. In 3D the facades and the solar panels are schematic. Studio map `alt1-v7`; the 3D page shows version 7.

**Version 8 (28 Dec 2026):** the owner drew over version 7 in the Map Studio and asked for the buildings like that. `DRAWN8` in `town_layout.py` holds his 14 shapes, straightened, and `CORNER8` one corner made square; they replace the blocks under them. He crossed out the two brick lanes in the university: they now stop at its east edge, and one block of 17,639 m2 stands there. The rest is as in version 7. Studio map `alt1-v8`; the 3D page shows version 8 (`town8.json` online).

**Draft, main street to the south bridge (29 Dec 2026, waiting for approval):** the owner wants the south leg to go down to the tip of the base, not south-west. There is a bridge there today (Carretera de Sierra Nevada, 2 lanes, with a cycle bridge beside it and a roundabout after it, OSM); the old leg crosses the Dilar where there is no bridge. Run `skeleton_town.py` with `SOUTH=1`; without it the map stays version 8. In the draft the green walk takes the old line to the river. A train needs its own bridge there.

**Version 9 (29 Dec 2026):** the south draft is now the map (`SOUTH=0` still gives version 8). The owner drew a park in the south field: 19,545 m2, in place of the green square (24,932 m2). A footpath runs from the cross street through its middle, down over the main street to the river. Merging the street network with the one of the team's site (east-west streets through to the east homes, links to Churriana and Armilla, the old base streets) is proposed, not approved and not drawn. Studio map `alt1-v9`; the 3D page shows version 9 (`town9.json` online).

**Version 10 (29 Dec 2026):** from his drawing on version 9 (`DRAWN10` in `town_layout.py`): one university building (7,234 m2) and one office building (5,440 m2) take the shapes he drew. The footpath through the south park now ends in the student homes (his green line), not at the river. The slanted brick lane in the east homes is straight: it was slanted only to reach dead end 13, an unpaved path; now it runs to the train station by the roundabout of Calle Uruguay.

**Version 11 (29 Dec 2026):** no broken streets. The two kinked cross streets are one soft sloping line each (`TL.curve`), with the same ends and the same crossings of the main street; the bends of the main street and of the field street at the university are round (`TL.fillet`). The buildings beside them were laid out again (three more homes, one lab and one office fewer).

**Version 12 (29 Dec 2026):** the pond house and the small block at the south-west corner of the university are one closed building, in the outline the owner drew on version 11 (third entry of `DRAWN10`).

**Version 13 (29 Dec 2026):** the west side of that university building is one soft curve along the street, as the owner drew on version 12.

**Version 14 (29 Dec 2026):** the north cross street (Churriana to Armilla) has its square corner again, as in version 10; the street through the fields and the bends of the other streets stay soft.

**Version 15 (29 Dec 2026):** channel 3 of the water is gone (its green walk stays). Channel 2 no longer ends in a pond by the labs: it waters the east park and comes back to channel 1 beside the cross street (the pond and the north branch are gone). Old channel 4 is now 3. Total 5.7 km instead of 7.0. Levels from MDT25 (25 m cells, whole metres, so about 1 m either way): channel 1 falls 719.8 to 675.9 m, channel 2 708.1 to 688.0, channel 3 675.9 to 671.1; all by gravity, cut at most 1.7 m. The river at the south tip is about level with or under the bank, so the intake must be some 600 to 800 m upstream (river at 721 to 727 m), outside the base and not drawn. The amount of water is not known.

**Version 16 (29 Dec 2026):** the 12 greenhouses (same size, 58 x 13 m) moved from the middle of the fields to two strips the owner drew: 6 by the labs, 6 by the university. The ground under them is about 22,300 m2 instead of 47,479.

**Version 17 (29 Dec 2026):** 13 more buildings as the owner drew them on version 16 (`DRAWN16` in town_layout.py), the north school as one block, the round corner of the university. The small teeth on the other big blocks are gone. All buildings are white and plain: on the map a white fill with a thin line in the colour of the use (`COLOUR=1` gives the filled colours back), in 3D white blocks without windows, tiles or solar panels. Buildings now: homes 133 (91,657 m2 on the ground), offices 21 (161,720), labs 11 (77,460), students 31 (18,122), university 5 (38,000).

**Version 18 (29 Dec 2026):** 8 buildings and the north school again as the owner drew them on version 17 (`DRAWN17`, `SCH17`); the curved building of the university is gone (crossed out by the owner), so the university has 4. On the ground: offices 21 (166,031 m2), labs 11 (82,240), university 4 (38,246).

**Version 19 (29 Dec 2026):** the building on columns has the L shape the owner drew on version 18 (`BR18`): 16,472 m2, over the green walk and the brick lane, with 80 columns on a grid of about 14 m (schematic), brick ground under it, two floors lifted 8 m in 3D (schematic). The columns show on the map, in the legend and in 3D (its own view button).

**Version 20 (29 Dec 2026):** the columns show only in 3D (owner); on the map the building on columns is a plain white shape with its brick edge, no dots, no legend line.

**3D files (29 Dec 2026):** `town_model_files.py` writes town.json as Rhino (.3dm, 45 layers, every building a closed solid), GLB and DAE (SketchUp). Metres, Z up; 0,0 = 443000, 4109700 in EPSG:25830; the ground is flat (no relief), surfaces lie .06 m over each other.

**Version 21, 3D only (29 Dec 2026):** floors from the owner's Rhino file (not in the repo): one stacked block = one floor (`town_floors.json`). First floor 5 m, the others office 4, lab 4.2, university 4, homes 3.2, school 3.6 m; the columns are 5 m and carry 2 floors. Untouched buildings keep their number of floors. Two offices are joined from the third floor by three floors of homes over the brick lane. Highest: two offices of 16 floors, 65 m. Thin lines mark the floors. The Rhino file now has one solid per floor.

**Version 22, 3D only (29 Dec 2026):** all 12 greenhouses have the gable roof the owner modelled: walls 4 m, ridge along the length at 9.5 m; new view button.

**Plain land-use style (29 Dec 2026):** `town_plain.py` draws the same plan (version 20, nothing moved) with striped mixed uses, 35 numbered areas and a boxed legend, 750 x 750 mm at 1:5,000. Since the evening of 29 Dec the streets and green walks are again the arrows of the main map in their colours; `BUILD=0` leaves the new buildings out; `WIDE=1` draws the whole A1 sheet of the main map (841 x 594 mm, 1:10,000) with the metro of today, the dotted new train and the areas in the legend. Yellow and orange are ours (#C9A050, #E7CF95, #D98C5F). The thin lines in the fields are only a drawing of the rows.

**Building principles, draft on the real 3D model (29 Dec 2026):** `tools/ex22_pages/building_rules.py` + `building_rules.json` draw six principles (Hebrew, A2) on the owner's own buildings (`town_3d.html`, geometry of v21/v22): high near the stops, 5 m ground floor with shops, large work buildings and small homes, dense rows by the train with open homes by the fields, green near every work building, the old base stays. Only what a principle is about has a colour. Numbers are measured on the model (81 % of the floor area within 300 m of a stop; 2 to 4 floors within 100 m of today's buildings). Replaces the six principles of `building_principles.py` once the owner agrees; not approved yet. Needs Python Playwright. `POSTER=1` (texts and places in `building_rules_poster.json`, English) draws one A1 sheet: the whole model in the middle and the six principles in circles around it, each with a line to its place.

**Building principles and concept drawing (29 Dec 2026):** `tools/ex22_pages/concept_axon.py` draws alternative 1 as one tilted concept drawing (A1, English): pale town, streets and walks as arrows on the ground, key buildings in red, tags, icons and people of `flat_people.py` in one dark colour. The owner sent a park diagram as the look; the drawing is ours. Trees and people are symbols, not a count.

**Sun and wind sheet (29 Dec 2026):** `tools/ex22_pages/climate_axon.py` puts the compass, the sun paths of 21 June and 21 December (computed for the base: noon 76° and 29°) and the summer wind on the drawing of `concept_axon.py`; west walls orange (afternoon sun), south walls yellow (winter sun). Wind from `data/climate` (ERA5, 2015–2024, cell of about 25 km, not a station): June to August 12:00–20:00, 73 % from W and NW; 0:00–8:00, 52 % from SE and S. Four round pictures in the corners.

**Building principles with a ring of circles (29 Dec 2026):** `tools/ex22_pages/rules_axon.py` (English, A1, draft): the built part of alternative 1 seen from the south-east side, the six principles of `building_rules_poster.json` as six round pictures on a white ring, one colour each, the same colour on the buildings (6 floors and more red, 5 m shop floor orange, rows by the train terracotta, homes yellow, old base ochre, green). The dashed red line is drawn only on the real edge of the base; other edges are where the picture is cut. `concept_axon.py` now takes an optional `VIEW` (origin, tilt, direction, scale).

**Nine small principle drawings (29 Dec 2026):** `tools/ex22_pages/rules_nine.py` (English, A1, white, draft): 1–6 are the six building principles, 7–9 (green walks, square at every stop, study-work-live) are read from the same plan and not yet approved. Schematic drawings, not pieces of the map; only no. 6 is at one scale (106 m office, 26 m home).

**Nine principles, drawn version (29 Dec 2026, owner: more detail, less mechanical, a little text):** `tools/ex22_pages/rules_drawn.py` with the cells in `rules_drawn_cells.py` (English, A1, white). Eight drawings are real pieces of alternative 1 (footprints, floors, streets, tracks, squares, trees from the model); no. 5 is a section with the street's real 40 m width and a 5 m shop floor (the buildings in it are examples). Loose line: `ink()` bends each side once and runs past the corner. People, cars, windows, roof boxes, parasols and shop goods are drawing only. `ONLY=18` draws chosen cells.

**Layers of alternative 1 (29 Dec 2026):** `tools/ex22_pages/layers_axon.py` (English, A1 upright): buildings, fields and gardens, water, on foot and by bike, streets and train, and under them the whole plan with today's town and the 2040 houses. Uses the loose line of `rules_drawn.py`. Numbers on the sheet: floor area 67 / 24 / 9 % (work, homes, study), fields 1.5 km², gardens and walks 0.6, river park 0.3, channels 5.7 km falling about 49 m (719.8 to 671.1 m, MDT25), 6 walks 5.5 km inside the base, main street 40 m wide, 202 new buildings. "Water in" is drawn at the south tip; the real intake must be 600 to 800 m upstream (see version 15). Needs a 594 x 841 mm print page.

**Page of ideas, building principles of alternative 1 (29 Dec 2026):** `tools/ex22_pages/ideas_page.py` with `ideas_page_cells.py` (English, A1 upright, after a "page of ideas" the owner sent: the look only, own content). Fifteen principles in five rows (Height, Street, Size, Homes, Land); each is a blue-grey square with a cut-out picture on it: pieces of the real plan as a white model, real aerial photos lying on the ground or lifted onto the roofs (PNOA beside the base, AMS flight 1956-57 under the old base; fetched from the IGN WMS into the scratchpad, never committed; their boxes are in `PH` at the top of the script), trees grown by `cutout_trees.py` (no photo needed) and dark people at true scale. Run `FONT_DIR=.. python3 -I ideas_page.py TOWN_JSON GEO_PKL OUT_HTML PHOTO_DIR TREE_DIR` (`ONLY=3,7` draws chosen ideas), print at 594 x 841 mm. Numbers on the sheet, measured on `town21.json`: 81 % of floor area within 300 m of a stop, highest 16 floors; within 100 m of today's houses nothing above 4 floors (95 % of those houses have 1 to 3); ground floors 5 m, offices 4 m, homes 3.2 m; main street 40 m; three squares of 3,800 m2; six walks 5.5 km; median office 106 x 77 m and 7,831 m2, median house 527 m2; floor area 67 / 24 / 9 %; north rows 27 m apart facade to facade (23 m is only corner to corner); winter noon sun (29.4 degrees) reaches the ground floor of 158 of 164 homes; every work building under 70 m from a garden or field (farthest 67.4 m); buildings 12 % of the base, fields 40 % = 1.5 km2; 31 old buildings. Drawing, not plan: the street trees in "Shops on the main street" and "A square at every stop" (the plan gives the main street none), windows and awnings, town houses lifted 3.1 m per cadastre floor, old base buildings 8 m high (assumed).

**Alternative 1 in five layers, one above the other (29 Dec 2026):** `tools/ex22_pages/layers_stack.py` (English, A1 upright, after a stacked layer diagram the owner sent: the look only, own content). It reuses the head of `ideas_page.py` (that file now also runs without the photo and tree folders) and draws, in one view from the south-south-west: the buildings by use as blocks without ground; water; green and on foot; streets and train; and under them the whole plan as a white model on the town around it, with the 159 houses of 2040 in Churriana. Thin upright lines tie the three stops, four outer building corners and five water points through the layers. Colours and words are those of the land-use map (`town_plain.py`): offices and student homes striped (shops or cafés below), labs blue, university ochre, schools orange, homes pink, north homes brick with stripes, old base light yellow; main street red arrow, cross streets our orange, new streets our yellow, brick lanes, field lanes, green walks dashed, new train navy dotted with ring stops. Every length and area in the lists is measured in the script from the shapes it draws (canals 5.7 km, walks 5.5 km, brick lanes 3.8 km, field lanes 6.7 km, main street 2.7 km, cross streets 4.4 km, new streets 6.4 km, all inside the base except the canals; fields 1.54 km², park 0.63 km², river park 0.30 km² outside the base). Water levels are the MDT25 ones of version 15 (720 m in at the south tip, 708, 688, pool 676, 671 m out at the river); the intake itself is outside the base and not drawn. Assumed, as in `town_3d.html`: old buildings 7 m high, greenhouses 4 m to the eaves, the 2040 houses 2 floors; tree tops are drawing. **Correction:** the line along the north edge is the owner's NEW train (`train_route.json`, a proposal), not today's railway. This sheet names it "New train along the edge" and also draws its east branch where it runs beside the base (3 edge stops); the earlier layers sheet (`layers_axon.py`) still says "Today’s railway stays" and must be corrected before it is used again. The floor-area shares printed on earlier sheets (67 / 24 / 9 %) leave out the building on columns; with it they are 68 / 24 / 9 % (work 67.8, homes 23.5, study 8.7 % of 1,901,019 m²). This sheet prints no shares. Outputs stay in the scratchpad (`Granada_alternative1_layers_stack.pdf/.jpg`).

**Principles tree and the four alternatives on a scale of agendas (30 Dec 2026, draft):** `tools/ex22_pages/futures_chart.py` (English, seven pages of 1920 x 1080 px, after slides of the Tel Aviv strategic plan the owner sent: the look only, own content, our red). Page 1: the planning principles of alternative 1 as a tree (urban skeleton 1.1 to 1.3, built space 2.1 to 2.4, open space 3.1 to 3.4). Pages 2 to 7: five agendas as upright scales (fields, park, work, homes, homes near a stop), each alternative a line from what leads it to its name; one page empty, one for each alternative with its values, one with all four. Values measured on the zone shapes (alternative 1: `town21.json`; 2, 3, 4: the dumps of `skeleton_streets.py`, `skeleton_centres.py`, `skeleton_compact.py` in the scratchpad), in the order alternative 1, 2, 3, 4: fields 1.54 / 1.44 / 1.39 / 1.83 km2; park 0.63 / 0.62 / 0.47 / 0.50; work (offices + labs) 0.62 / 0.73 / 0.50 / 0.53; homes with student homes 0.59 / 0.60 / 1.02 / 0.52; homes ground within 400 m, straight line, of a main-street stop 15 / 13 / 49 / 49 %. A level is the value as a share of the highest of the four (++ from 90 %, + 75, +- 60, - 45, -- less). Not approved yet: the short names (Fields and labs, The streets go on, Centres at the stops, The compact town), what leads each one (farm research, streets of the towns, the train, fields of the Vega), the choice of agendas and the wording of the tree. An agenda "links between the towns" is missing: the streets of today that go on into the plan are counted only for alternative 2 (nine). No Hebrew version yet. Outputs stay in the scratchpad.

**Both alternatives as one 3D page inside Claude (30 Dec 2026):** `tools/ex22_pages/viewer3d.html` (three.js 0.160 from jsdelivr, no build) with the data from `tools/ex22_pages/viewer3d_data.py` (run with `python3 -I`; reads the team's Rhino model and the fields-and-labs data). Alternative 1 = the team's plan, alternative 2 = fields and labs (the owner's numbering). From above: turn, zoom, ready places. In the street: eye at 1.7 m, drag to look, tap the ground to walk there, arrow buttons or keys, key map to go down elsewhere, buildings stop the walker. Switching the alternative keeps the camera or the walking place. Arabic, Hebrew, English; `#alternative-2` opens the second. Decided by the owner before and kept here: white buildings without details, the Rhino layers' colours on flat ground. The data differs from the two Rhino files on purpose in four things: streets and today's bridges are painted over the water, a 3 m slit in the team's main street at (515, -613) is closed, 39 trees that stood in water, on a carriageway or in a house are left out (32 and 7), and there are 4 trams in each. Checked 30 Dec against both Rhino files: every storey, roof, column, greenhouse and ground layer is there. It replaced the old one-alternative viewer on the same private artifact link; the page with its `towns.json`, `alternative1.json`, `alternative2.json` lives there and in the scratchpad, **never in this public repo** (they hold the team's model).

**Folded sheet, side 2 made new (31 Dec 2026, owner: "only about the research, in the graphic language of side 1, with what is missing"):** `tools/ex22_pages/side2/` (work folder in `SIDE2_WORK`; pictures, fonts, the owner's PDFs and all output stay outside the repo). Order: `geo.py` (cache of the atlas data) -> `pics.py plane|m31|f56` (cut-outs and old maps in black, white and one red) -> `axes_read.py`, `axes_fit1.py`, `axes_fit2.py` (read the owner's axes map from its PDF and place it in EPSG:25830, 0.7 m) -> `page2.py out.html all` -> `pdf.js`. Page 470.24 x 320.3 mm, columns of 68.4 mm; side 1 is joined unchanged. From 31 Dec the owner builds the sheet again from empty, one row at a time: `page3.py` holds only the agreed sections (so far: 06 top right with a map of the land before the base, 1895 to 1920, left of it, the axes map under both with its own sentence; 07 in the two columns left of it, its photo now shows only the homes of 1956 in red (owner's wish; `homes56.py` traced by eye on the IGN WMS pnoa-historico layer AMS_1956-1957, `pic56.py`; hangars and barracks of the base and lone farms are not marked); 08 in the first two columns: `links10.py`, only the ten busiest links (Plan de Transporte Metropolitano, table 2, all to the city) drawn on the real roads, zoomed on the base and Granada: `routes10.py` = fastest way by car on the atlas streets with assumed speeds per road class, not a counted route) and the borders of the five towns (IGN unidades administrativas WFS, read by `muni.py`)); `page2.py` keeps the full earlier version. One story in five short titles: 06 Before, 07 Up to, 08 Around, 09 Inside, 10 Above the fence; the red panel ends it (no street crosses the fence; what the regional plan of 1999 wants). New on the sheet: the axes map with today's base on it, roads inside today's base on the land as it was before the airfield (owner: "a map from before 1931 and from before the base was built, and check the roads"): `map95.py` joins the first survey sheets 1:25,000 (IGN, CC BY 4.0: Alhendín 1895, Gabia la Chica 1896, Armilla and Ogíjares 1895 to 1897) with the land register plans of Gabia la Grande (1910, polygons 1 to 3) and Churriana (1920, polygons 2 and 3; Archivo Histórico Provincial de Granada), from the IECA map library (records ieca1989002999, ieca1989003769, ieca1988106585, 106586, 106587, 106160, 106155); every sheet is bent on to corners of the town borders, places that have not moved and old tracks still seen on the aerial photo of 1956 (before that the lines lay up to 87 m off in the middle of the base), red ink added to the sheets later is left out; `roads95.py` = 19 lines traced by eye in the middle of the drawn roads, 13.5 km inside the fence counted from 15 m in (14.4 km from the fence itself; the sheet says "about 14"), 3.65 km per km2 against 3.71 outside on the same sheets and a middle of 4.0 of field tracks in open fields within 2.5 km today (57 squares of 1 km2, OpenStreetMap, 1.8 to 8.0); the plan of 1920 was brought up to date later (a note on it says the town gave land for the airfield, opened in June 1922): two old roads are rubbed out on it, the last 0.5 km of the Camino de los Ladrilleros to Armilla and the end of the road Gabia Chica to Granada, both are drawn here from the band left on the paper, and the new way round the airfield with its short link is left out (`LATER`), so the plan is no proof that the land was set aside before 1922; about 4 km of these roads are still seen inside the base on the photo of 1956; two readers for each part checked the lines blind against the original sheets (31 Dec 2026): every line follows a drawn road or track, two short pieces without ink (0.15 km) were taken out after that; owner: thin red without white edge, carried on to the edge of the map, base only a light black line under the roads, no fill; the land register plans state no licence, so their pictures stay out of the repo and the archive has to be named in the sources line; the 1931 draft used before (`pic31.py`, `roads31.py`, 10.4 km) is off the sheet, 1956 photo with everything built since in red, homes by decade, trips a day (one line = 1,000; Plan de Transporte Metropolitano, mean of 18 to 20 February 2020, not 2019 as on the red page of 30 Dec), shares of the base by town, the fence laid out straight, section C-D at true heights (flight limit from RD 118/2019, own reading, about 20 m at the north fence only in front of the runway, about 75 m along most of it), the walk Churriana to Alhendín round the fence (5.8 km against 3.9 km straight). Typeface: Figtree and Rubik stand in for LieblingPro, whose files the owner has. The Granada to Las Gabias metro line runs beside the fence only near Armilla, then through Churriana.
**Folded sheet, side 2, fifth version (1 Jan 2027, the partner's list of changes):** `tools/ex22_pages/side2/build4.sh <package>` builds the whole page (`page4.py`: the order of the fourth version with the newer drawings of 06, 07, 08), its PDF, the pictures without words (`shots4.js`) and the InDesign package (`idml4.py`: every word is live text, simple drawings are InDesign shapes, maps are 600 dpi pictures in `Links/`; all layers, colours and styles are called "Side 2 …" so that merging with side 1 changes nothing there). Written for Liebling Pro TRIAL + Almarai (the team has the files, we do not: the PDF uses Figtree and Rubik); opened and rendered in Scribus and compared with files written by InDesign, not opened in InDesign itself. Three separate readers checked the page, the package and the words before it went out. The old map in 06 is cleaned first (`clean95.py` makes `out/m95n.png` from `out/m95.png`): the plan of 1920 carries later marks of the airfield (the word Aerodromo twice, a small aeroplane, a road round it), and the map shows the land before the base. New titles without the word fence: Before the base, The towns come closer, The long way round, Whose land is it?, A fence and a ceiling. No word stands on a fold.
**The five lines were turned (found 1 Jan 2027):** the figure of the thesis (B. Espigares Rooney, Universidad de Granada 2015, p. 156, fig. 192) is printed with north leaning 26 degrees to the right; the team's axes map had copied the angles as if north were up. Checked in four ways: the north arrow on the figure, its red buildings laid on the real ones (`lines_turn.py`: best fit at −26.0 degrees, score 0.56 against about 0.44 at every other angle), the end points printed in the thesis, the key plans of its sections. `lines_fit.py` gives the true directions, `axes4.py` draws the map with them (clockwise from north: Albaicín 23.1, Sabika 79.5, Mauror 94.7, Alixares 117.0, Santo Sepulcro 141.5; crossing at 446803, 4114558 in EPSG:25830; a second reader measured the same within 1 degree). The study ends the Albaicín line at the fair ground in Armilla; carried straight on it passes 70 to 290 m east of the south tip of the base and does not enter it. The map with the old angles is kept on a hidden layer of the InDesign file. Older sheets and slides that show the axes still have the old angles.
**Sources found for the partner:** the 1999 plan wants the base removed: POTAUG rules, art. 4.27.1, printed p. 249, sheet 79 of the PDF (one plan for all the land: art. 4.28 on the same page; protected fields: map ORD-3, arts. 3.35 to 3.39, pp. 241 to 243; edition of 2005; first printed in BOJA 37 of 28 March 2000, p. 4.723; not changed in 2004 or 2022). No protected field lies inside the base (0 km², nearest 0.26 km away); the base does hold fields that the plan does not protect, so the sheet says "no protected field". Trips a day: Plan de Transporte Metropolitano del Área de Granada, Diagnóstico preliminar, April 2021, table 3.1, p. 9: mean of 18, 19 and 20 February 2020, both directions added (there and back = two trips), all means of transport, from mobile phones; the approved plan of May 2025 (volume I, table 9.87, printed p. 145) has other figures for the same links, never mix the two. Both tables are called "the ten largest", but volume II of the approved plan (printed p. 30) gives about 38,000 trips between Peligros with its industrial estate and the city, and Peligros is in neither table: the sheet therefore never says "the ten busiest", only "the busiest links lead to the city" and "none of the ten on this map joins two towns". Residents: INE table 2871, 1 May 1996 and 1 January 2025 (newest: 92,157 on 1 January 2026). Homes: Catastro, November 2026, homes standing today; 21,492 of 43,115 dated 2000 to 2009; homes dated before 1950 (1,258) are not on the chart. The plane photo: no caption, year, place or author could be proved (the aeroplane looks like a DH.4, a type flown in Spain from about 1919 until the second half of the 1920s), so "1922" is off the sheet; one lead not opened: the Air Force's own gallery for the centenary of Armilla lists a photo of 20 June 1922.
**Folded sheet, side 2, sixth version (1 Jan 2027, owner: "use this [the sheet of page3.py, built row by row] but with the new text, its titles and its lines"):** `tools/ex22_pages/side2/build5.sh <package>`. `page5.py` keeps the order of `page3.py` (06 top right with the map of 1895–1920 and the five lines under it, 07 in the middle with the large 1956 photo without names, 08 left with the large travel map) and takes titles, texts and the true five lines from `page4.py`; the text of 06 is cut in two, each half beside its own map. The travel map moved 6 mm so that ARMILLA is off the fold. The lower half was empty in the owner's sheet: what stands there now is only a PROPOSAL (`red6.py`: red map at 1:50,000 under the big sentence, 09, 10, the plan of 1999, fence strip and section), on three InDesign layers called "Side 2 lower half …" that can be switched off (`idml5.py`). Wait for the owner's word on it.
**Folded sheet, side 2, seventh version (1 Jan 2027, owner: "make the same section on the left, but without the big map"):** `tools/ex22_pages/side2/build6.sh <package>` (`page6.py`, `SHEET=7 idml5.py`). The red column of `page4.py` stands alone in column 1 (plane, big sentence, plan of 1999, facts, sources); the large red map is out. 08 is in column 2 with the one-column travel map, 07 in columns 3-4, 06 in columns 5-6; below them 09, 10 with the fence strip, and the section. The shares of the five towns and the line C-D were only on the large map, so a small drawing held them under 09. After the owner's notes in the Map Studio (1 Jan 2027, `sheet-side2-v1`): that drawing stands white on the red column above the plane; column 6 holds the old map, 06 under it, then the five lines map in one column (`axes_true(small=)`) with its text; the red lines of 08 are half as thick (`L10.LW`). Then the owner drew 07 one column to the right (columns 4-5, `sheet-side2-v3`); after that 08 went under 07 (its map shorter, in column 4, the text in column 5) and 09 to the top of columns 2-3 (`sheet-side2-v4`). Then (`sheet-side2-v5`) the English of 09 went on top of the red column with the shares drawing under it, the Hebrew and Arabic into column 2, and the map of 08 kept only the four towns of the base that the study has a number for (`ONLY` in `links10.py`); its text now says "lead to the city, not from town to town". Alhendín has no number: table 3.1 holds the ten largest links only, and the ministry's open data site (opendata-movilidad.mitma.es) refuses this sandbox with its own firewall, and zenodo.org (a possible copy) answers 429. Then (`sheet-side2-v6`) 08 went to column 3 (text at the top, its map under it down to the foot of the 1956 photo), and the owner had the five lines replaced by their own map (`axes4.axes_owner`: every line of their PDF, only the words set again larger). That map has the turned angles (26 degrees off, see above) and no air base on it, so its text now ends "We extended one of them ourselves, towards Churriana de la Vega"; the owner was told. Then (`sheet-side2-v7`) the map of section 10 came back in a new form (`fence10.py`, 1 Jan 2027): the fence today under the 1956 photo, same width and same scale (41.7 m to a millimetre), first drawn with red buildings and the protected fields, then on the owner's word the team's black and white plan of today from the presentation (`base_plan.py`, drawn again at this scale; the line that runs it is in the head of `fence10.py`), nothing green, the homes of today red like those of 1956 (OSM: tagged as homes, or untagged on residential land), 276 possible homes in a lighter red with the key "Possible homes, not built" (the owner asked for the 2040 houses on this map of today too, then for every gap inside a ring to be filled: `fill_gaps.py` sets 11 x 10 m houses on bare town land of the PNOA photo, not on fields, streets, parks or gardens; none is built and the added ones come from no plan; the map stands right under the photo of 1956 again (columns 4 and 5) and text 10, longer than before, over columns 2 and 3 to its left; the trips map of 08 covers columns 2 and 3 at 92 m per mm, and there are no words inside the base on the fence map, the black beads are explained under it), the thirteen ends as black beads on the fence; the protected fields the partner had asked for (POTAUG 1999, map ORD-3) are pink on the trips map of 08, with VEGA written on them and a key (beige in `v13`); `TODAY=left` builds the other layout (map of today in columns 2 and 3, text 10 in columns 4 and 5): both were given to the owner as PDF, not yet chosen; the partner then said the maps do not speak one language, so a draft `page7.py` + `series1.py` (frame and data in `series.py`) puts three maps under each other in columns 4 and 5 (1956, trips 2020, today) on one frame and scale (56 m to a mm), drawn as the maps of side 1 on the owner's word: white ground, thin grey streets of today, the subject in solid red, the base light grey; `series.py` also holds the version on grey aerial photos, 07, 08 with 09, and 10 beside them in columns 2 and 3, the sentence and the plane at the top of the red column: PDF only; the owner then asked for the old order with the maps in that style: `page6.py` now draws it (order of `v13`, trips map, 1956 and today as on side 1; `PHOTO=1` keeps the aerial photo of 1956), both given as PDF; the owner went on with the drawn 1956, and the old map of 06 now shows only the roads from town to town (`roads95.MAIN`, 6.6 of the 14 km inside the base); no column is empty any more (proposed before: the base from inside today).
**The long section at the foot of side 2 (1 Jan 2027, owner: "instead of the strip and the section, one long nice section that shows the flight line and the height, across the whole sheet, up to the red"):** `longsec.py`, used by `page6.py`. Line: the axis of the runway (10 m west of it), from 3,210 m south of its north end (Alhendín) to 1,540 m north of it (Churriana), looking west. The ground has its true slope (84 m over 4.75 km; owner: "correct it or make a slight tilt"), heights above the ground × 5 (written on the sheet). Ground MDT25, houses from the atlas tiles (3.2 m a floor, 2 floors where the number is missing), flight limit from `flight_ceiling.py` (our approximation of RD 118/2019: 21, 15, 20, 37, 54 m). The ground is pale grey with a thin red line under the towns (owner: "take the red out of the section, it is too much red"). The sheet is in the owner's Map Studio as `sheet-side2-v13`, first in the list (`v1` to `v12` = before, pictures at quality 62 because the studio is at its 256 MiB limit, with the owner's notes of 1 Jan 2027). Farther south the computed limit drops to about 12 m at −3,350 m and houses of 6 floors stand there: the line stops before it, check the real surfaces before drawing that part. The fence strip and section C–D are off the sheet; 09 moved to columns 3-4 with the small drawing of the shares, 10 to column 2.

**Red page of four numbers about work (30 Dec 2026):** `tools/ex22_pages/work_page.py`, a pair to the team's page "Today: a fence between the towns" (Open Sans, 800 x 450 mm): 27,594 / 63,317 / 7,592 / 16% against 10%. Sources in the file head. The 27,594 is the whole first ring of towns around Granada in 2016, not only the five towns, and it is a gap between jobs and working residents, not a count of people without work. The 43,993 (city) and the 1.5% (farming) were taken out on the user's word.

**One long section through the whole base (30 Dec 2026, draft):** `tools/ex22_pages/base_section.py`: the same line (Churriana to the south-east edge, 2,155 m of it in the base) for today, alternative 1 (the team's) and alternative 2 (fields and labs). One page with the three under each other (heights x 3) and one page each in two rows (heights x 2). Ground MDT25; floors from the models and OSM (2 where OSM has none). Today no building of the base lies on the line. The line does not reach the old base or the river.

**A section for each type of street (30 Dec 2026, draft):** On these pages the team's alternative is number 1 and the fields-and-labs plan is number 2 (owner, 30 Dec); older sheets still call the latter "Alternative 1". `tools/ex22_pages/street_types.py` draws three pages of 800 x 450 mm (`today`, `alt1`, `team`), six panels each: view into the street above its cut, widths, the same street from above. Look after a sheet the owner sent. Widths: team = their Rhino model, lengths as on their sheet (main street 3.5 km is the whole street, 2.7 km inside the base); alternative 1 = `town_layout.py`, the split of the 17 m and the 13 m is a proposal; today = OSM faces and PNOA aerials, about half a metre either way, six real streets. Trees, people, floors and windows are drawn, not measured.

**The team's alternative on the big A1 sheet (30 Dec 2026, draft):** (`SLIDE=1` with `WIDE=1`, here and in `town_plain.py`, draws the page of the presentation instead: 800 x 450 mm, 1:11,000, same area numbers.) `tools/ex22_pages/town_plain_model.py` draws it as `town_plain.py` with `WIDE=1` (841 x 594 mm, 1:10,000): streets as arrows, colours of alternative 1, plan unchanged. Ground from the Rhino model; the river park, the farming school's ground and the numbers and words are read from the team's map (`MAP`, private, not committed). Areas are measured on this drawing, so fields are 1.66 km2 and park 0.32 km2 here, against 1.76 and 0.24 on the sheets drawn from the model alone (their map draws the river park wider than their model).

**The team's alternative, layer by layer (30 Dec 2026, draft):** `tools/ex22_pages/one_by_one_model.py` makes the set of `one_by_one.py` again for the team's own alternative: 16 pages, each with one layer in colour on the pale map of today and the base boundary (owner: only the layers, not the alternative under them; `PLAN=1` brings back the rest of the plan pale and the page "All together"). Plan geometry from the Rhino model (`MODEL`), colours and words from their land-use map, areas from the print of `layers_stack_model.py` (`AREAS`, JSON in m2). "Base divided" became "The whole base opens" (3.71 km2, 31 old buildings that stay). The light rail and its stops outside the main street are the owner's sketch of 23 Dec (`train_route.json`), because their map shows the line without stops. The 13 dead ends are measured again: 2, 4, 12 open to a new street (under 60 m), 1, 3, 6, 7 to a new walk (under 70 m), 8 to 11 and 13 lie beside a walk that is there today, 5 is not joined. Page 5 shows all rail lines together, each in its own colour (Granada line navy, new line to Las Gabias red, light rail olive, main street orange). Outputs stay in the scratchpad.

**The team's own alternative, from their Rhino model: five layers, principles tree, agendas (30 Dec 2026, draft):** the owner sent their model `Granada_our_alternative_SOFE.3dm` (the owner's file: stays in the scratchpad, never commit) and its land-use map, and asked for the same three things as for alternative 1. `tools/ex22_pages/model_from_rhino.py` (needs `rhino3dm`; run it with `python3 -I`) reads the model into one JSON: every ground layer as polygons (the union of its mesh triangles), every run of floors of one use and one outline as a block with its levels, the tree crowns as points. The model is laid out like our own files: metres, 0,0 = 443000, 4109700. `tools/ex22_pages/layers_stack_model.py` (`MODEL=model.json`, title from `NAME`, default "Our alternative") draws the sheet of `layers_stack.py` from that JSON, in the words and colours of their map; the pale town around the base with the 159 houses of 2040 is still `town21.json`. Read from the map, because the model does not hold them: the three stops (y = 774, 81, -612 on the middle line of the main street), the use of each of the 31 old buildings (the colour at its place: 11 school, 11 public, 9 workshops), the words Theatre and Market, the bridge of today. The map lies on the model with x = 1.802 px - 1627.5, y = 1231.5 - 1.802 px (found by laying the 31 old outlines on the map, then checked on the stops and on the six crossing marks, all within 4 m). Homes that stand on a shop floor (224 blocks, on all 224 shop floors) have the striped roof; 158 upper home blocks have an open ground floor in the model (gateways) and are drawn as modelled. Measured on the model: base 3.71 km2; main street 2.69 km inside the base, 27 m wide; pool 12,100 m2; river park 0.24 km2, 93 % of it outside the base; the light-rail strip is crossed by 4 streets and 2 walks (the six marks of the map); floor area 1.84 million m2 with the old buildings as one floor (homes 34 %, shops 5 %, offices 52 %, public, schools and workshops 9 %); highest building 50.7 m, 15 floors. No water levels and no flow arrows on this sheet: they are not known for this plan. Areas: the model's blocks leave out their streets (the eight kinds of ground sum to 3.26 of 3.71 km2), so for the legend and the chart every piece of ground of the base is counted with the nearest use, and the main street with the blocks along it (not with the 13 m green strips beside it: in the zone shapes of the four alternatives only 12 to 15 % of the main street lies in the park): fields 1.76 km2 (blocks alone 1.65), park and gardens 0.24 (0.19), offices and public services 0.44 (0.35), homes with the homes over shops 0.76 (0.62). The model holds the light rail of the north edge only; the one along the east edge down to the bridge is line 3 of `train_route.json`, which lies on the black line of their map. What the model calls lanes for people and bikes is drawn as small streets on the map; the sheet follows the model. `futures_chart.py OUT_HTML our` writes three pages: the tree of this alternative (13 lines, only what map and model show), its line on the five agendas with its values, and the same beside the four earlier ones (their levels do not move: the highest values stay theirs). In both decks the level signs now stand on the axis above their circles, where no line hides them, and dots on one level are stacked by value. Its levels: fields ++ (96 % of the highest), park -- (39 %), work +- (61 %, just over the 60 % line), homes +- (74.9 %, just under the 75 % line), homes near a stop -- (8.7 %): the homes lie in the west and the three stops on the main street in the east, and the light rail along the north edge has no stops on the map. With the three stops of the owner's sketch of 23 Dec on the north edge (`train_route.json`) the share would be about 67 % (measured, told to the owner, not drawn). Checked by three independent reviewers (numbers from the 3dm, sheet, slides); their findings are worked in. Not approved yet: the short name "Town and fields", "The town edge" as what leads it, the wording of the tree, and the name "Our alternative". Outputs stay in the scratchpad.

**Clean A1 map of today (30 Dec 2026):** `tools/ex22_pages/clean_map.py` (A1 on its side, 1:10,000, vector PDF): only the light rail with its stops (southern line red, line 1 blue), Río Dílar and Río Monachil, the riverside park at the north-west corner of the base (two OSM pieces, 0.03 km2), fields and orchards (OSM land use, 10.4 and 5.5 km2 on the page), base boundary, buildings very pale with the 2040 houses. `NOWORDS=1` gives it without words and legend. `BW=<dir>` (29 Dec 2026) draws the same subjects in the presentation's black and white style with textures, at 1:7,500 (the stored PNOA photo covers only x 440100 to 446500, y 4106400 to 4112000; ign.es now answers Python's client with Cloudflare error 1010, not worked around). `base_plan.py` got `ROADS_K` (road width factor, .4 here; default unchanged).
