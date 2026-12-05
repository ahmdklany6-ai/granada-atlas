"""Exercise 2.2 · the open triangle — the owner's marks on the programme plan (Map Studio, 5 Dec 2026), converted from the
sheet's pixels to UTM 30N (EPSG:25830). Our reading of the note: "where I drew in orange, make the buildings complete and put a
building on top of them, with the passages underneath; the red is the street and the roundabout, not where you put them; the
school's shape as I drew it in green; the blue — add it to the park, part of it, with a small café".
  ROAD        the red line: the road moved to the river's west bank (north end first), proposal
  ROUNDABOUT  the red circle: centre x, y and radius (m), on the Carretera de Granada a Alhama west of the bridge
  TIP         the blue mark (its hull): the west tip of the band, now part of the river park
  SCHOOL_LINE the green strokes: the school building follows them (a bar along the plot's north side, one along its west side,
              a short base and a small wing on the yard)
Second round (Map Studio notes on "2.2 — programme, plan", 5 Dec): SCHOOL_SHAPE the school building as the owner drew it
("make the school's shape more harmonious"); GABIA_LINK the Carretera de Gabia carried through the park to the roundabout ("cut the
park here and let the street through", the two blue lines).
Not part of the site or of the tests."""
ROAD = [[441430.9, 4110763.1], [441419.6, 4110735.4], [441407.0, 4110677.7], [441390.8, 4110634.8], [441389.0, 4110586.9], [441377.8, 4110558.2], [441375.8, 4110437.2], [441368.7, 4110409.1], [441369.1, 4110393.4], [441371.9, 4110377.1], [441382.2, 4110363.8], [441405.2, 4110319.9], [441398.9, 4110308.8], [441395.3, 4110290.4], [441395.1, 4110274.6], [441395.8, 4110256.4], [441402.2, 4110220.0], [441410.1, 4110189.5], [441424.8, 4110145.5], [441446.8, 4110098.7], [441456.7, 4110084.6], [441501.2, 4110044.7], [441582.2, 4109997.7], [441641.1, 4109954.7], [441660.3, 4109937.2], [441688.6, 4109919.1], [441751.1, 4109855.4], [441776.9, 4109834.8], [441806.4, 4109815.8], [441839.1, 4109786.9], [441877.7, 4109759.5], [441907.8, 4109728.0], [441973.5, 4109686.3], [442064.0, 4109641.7], [442126.6, 4109595.0], [442143.5, 4109586.7], [442196.8, 4109551.6], [442245.7, 4109525.4], [442258.4, 4109508.1], [442272.0, 4109496.6], [442321.5, 4109463.6], [442350.9, 4109425.3], [442387.1, 4109398.2]]
ROUNDABOUT = [441406.0, 4110343.5, 14.0]
TIP = [[441485.2, 4110114.4], [441476.4, 4110118.8], [441467.6, 4110126.2], [441448.5, 4110145.2], [441438.3, 4110162.8], [441432.4, 4110183.4], [441413.3, 4110319.7], [441433.9, 4110338.8], [441450.0, 4110341.7], [441545.3, 4110344.6], [441596.6, 4110271.3], [441601.0, 4110250.8], [441602.5, 4110227.3], [441601.0, 4110218.5], [441593.7, 4110195.1], [441580.5, 4110167.2], [441562.9, 4110143.8], [441543.8, 4110126.2], [441529.2, 4110118.8], [441516.0, 4110114.4], [441485.2, 4110114.4]]
SCHOOL_LINE = [[441358.1, 4110448.3], [441316.6, 4110447.0], [441262.8, 4110432.4], [441277.5, 4110409.2], [441304.3, 4110379.8], [441321.5, 4110343.2], [441350.8, 4110349.3], [441347.1, 4110382.3]]
SCHOOL_SHAPE = [[441255.8, 4110435.1], [441348.7, 4110455.0], [441348.4, 4110440.8], [441292.7, 4110425.0], [441324.0, 4110364.4], [441341.8, 4110369.3], [441341.8, 4110381.1], [441350.9, 4110381.9], [441348.7, 4110346.4], [441324.8, 4110342.4]]
GABIA_LINK = [[441499.4, 4110366.0], [441346.7, 4110327.7]]
