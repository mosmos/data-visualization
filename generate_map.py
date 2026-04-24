import pandas as pd
import numpy as np
import json

df = pd.read_csv("traffic_bigdata.csv", index_col="hour")

np.random.seed(7)

# 21 waypoints → 20 connected segments forming a curved highway
t = np.linspace(0, 1, 21)
base_lat, base_lon = 43.302, 5.347   # near Marseille

lats = base_lat + t * 0.28 + 0.04 * np.sin(t * np.pi * 1.8)
lons = base_lon + t * 0.38 + 0.018 * np.cos(t * np.pi * 2.5)

waypoints = [[round(float(lats[i]), 6), round(float(lons[i]), 6)] for i in range(21)]

traffic_data = {}
for hour in df.index:
    traffic_data[int(hour)] = [int(v) for v in df.loc[hour].tolist()]

wp_json  = json.dumps(waypoints)
td_json  = json.dumps(traffic_data)
clat     = round(float(lats[10]), 6)
clon     = round(float(lons[10]), 6)

# ── HTML ──────────────────────────────────────────────────────────────────────
html = (
"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Traffic Highway Map</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet"
      href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body   { background: #0f0f1a; font-family: 'Segoe UI', sans-serif; color: #eee; }
  #map   { width: 100vw; height: 100vh; }

  /* ── bottom slider panel ── */
  #panel {
    position: absolute; bottom: 28px; left: 50%;
    transform: translateX(-50%); z-index: 1000;
    background: rgba(12,12,28,.92); border-radius: 14px;
    padding: 14px 28px 16px; text-align: center;
    box-shadow: 0 6px 28px rgba(0,0,0,.6); min-width: 360px;
  }
  #time-label {
    font-size: 1.35em; font-weight: 700;
    color: #f8c94a; letter-spacing: 2px; margin-bottom: 10px;
  }
  #slider {
    -webkit-appearance: none; width: 100%; height: 6px;
    border-radius: 3px; outline: none; cursor: pointer;
    background: linear-gradient(to right,
      #f8c94a 0%, #f8c94a calc(var(--pct)*1%), #444 calc(var(--pct)*1%), #444 100%);
  }
  #slider::-webkit-slider-thumb {
    -webkit-appearance: none; width: 18px; height: 18px;
    border-radius: 50%; background: #f8c94a; cursor: pointer;
    border: 2px solid #1a1a2e;
  }
  #slider::-moz-range-thumb {
    width: 18px; height: 18px; border-radius: 50%;
    background: #f8c94a; cursor: pointer; border: 2px solid #1a1a2e;
  }
  .tick-row {
    display: flex; justify-content: space-between;
    font-size: .68em; color: #888; margin-top: 5px; padding: 0 2px;
  }

  /* ── legend ── */
  #legend {
    position: absolute; top: 18px; right: 18px; z-index: 1000;
    background: rgba(12,12,28,.92); border-radius: 12px;
    padding: 14px 18px; box-shadow: 0 6px 28px rgba(0,0,0,.6);
    min-width: 170px;
  }
  #legend h4 { font-size: .8em; color: #f8c94a; margin-bottom: 9px; text-transform: uppercase; letter-spacing: 1px; }
  .legend-bar {
    width: 100%; height: 13px; border-radius: 4px;
    background: linear-gradient(to right,
      #FFFFE5, #FEE391, #FEC44F, #FE9929, #EC7014, #CC4C02, #662506);
    margin-bottom: 4px;
  }
  .legend-labels { display: flex; justify-content: space-between; font-size: .7em; color: #aaa; }

  /* ── hover tooltip ── */
  #tip {
    position: absolute; top: 18px; left: 18px; z-index: 1000;
    background: rgba(12,12,28,.92); border-radius: 10px;
    padding: 11px 16px; font-size: .85em; display: none;
    box-shadow: 0 6px 28px rgba(0,0,0,.5); pointer-events: none;
    border-left: 3px solid #f8c94a;
  }
  #tip b { color: #f8c94a; }
</style>
</head>
<body>

<div id="map"></div>

<div id="panel">
  <div id="time-label">&#128340; 08:00</div>
  <input type="range" id="slider" min="1" max="23" value="8"
         style="--pct: 30.4">
  <div class="tick-row">
    <span>01h</span><span>06h</span><span>12h</span><span>18h</span><span>23h</span>
  </div>
</div>

<div id="legend">
  <h4>Cars / hour</h4>
  <div class="legend-bar"></div>
  <div class="legend-labels"><span>10</span><span>2 500</span><span>5 000</span></div>
</div>

<div id="tip"></div>

<script>
const WAYPOINTS    = """ + wp_json  + """;
const TRAFFIC_DATA = """ + td_json  + """;
const CENTER       = [""" + str(clat) + ", " + str(clon) + """];

/* ── map ── */
const map = L.map('map', { zoomControl: true }).setView(CENTER, 12);
L.tileLayer(
  'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
  { attribution: '&copy; OpenStreetMap &copy; CARTO', maxZoom: 19 }
).addTo(map);

/* ── YlOrRd colour ramp ── */
const RAMP = [
  [255,255,229],[255,247,188],[254,227,145],[254,196,79],
  [254,153,41],[236,112,20],[204,76,2],[153,52,4],[102,37,6]
];
function countToColor(v) {
  const t   = Math.max(0, Math.min(1, (v - 10) / (5000 - 10)));
  const pos = t * (RAMP.length - 1);
  const i   = Math.min(Math.floor(pos), RAMP.length - 2);
  const f   = pos - i;
  const r   = Math.round(RAMP[i][0] + f*(RAMP[i+1][0]-RAMP[i][0]));
  const g   = Math.round(RAMP[i][1] + f*(RAMP[i+1][1]-RAMP[i][1]));
  const b   = Math.round(RAMP[i][2] + f*(RAMP[i+1][2]-RAMP[i][2]));
  return `rgb(${r},${g},${b})`;
}

/* ── draw segments ── */
const tip = document.getElementById('tip');
const segments = [];

for (let i = 0; i < 20; i++) {
  const seg = L.polyline([WAYPOINTS[i], WAYPOINTS[i+1]], {
    color: '#fff', weight: 10, opacity: .92,
    lineJoin: 'round', lineCap: 'round'
  }).addTo(map);

  /* thin dark border for road feel */
  L.polyline([WAYPOINTS[i], WAYPOINTS[i+1]], {
    color: '#111', weight: 14, opacity: .35,
    lineJoin: 'round', lineCap: 'round'
  }).addTo(map);

  seg.on('mouseover', () => {
    const h = +document.getElementById('slider').value;
    const c = TRAFFIC_DATA[h][i];
    tip.style.display = 'block';
    tip.innerHTML =
      `<b>Segment ${i+1}</b><br>` +
      `Hour&nbsp;&nbsp;: <b>${String(h).padStart(2,'0')}:00</b><br>` +
      `Cars&nbsp;&nbsp;: <b style="color:#f8c94a">${c.toLocaleString()}</b>`;
    seg.setStyle({ weight: 13 });
  });
  seg.on('mouseout', () => {
    tip.style.display = 'none';
    seg.setStyle({ weight: 10 });
  });

  segments.push(seg);
}

/* ── segment labels (numbers) ── */
for (let i = 0; i < 20; i++) {
  const midLat = (WAYPOINTS[i][0] + WAYPOINTS[i+1][0]) / 2;
  const midLon = (WAYPOINTS[i][1] + WAYPOINTS[i+1][1]) / 2;
  L.marker([midLat, midLon], {
    icon: L.divIcon({
      className: '',
      html: `<div style="
        background:rgba(0,0,0,.55);color:#fff;font-size:10px;font-weight:700;
        border-radius:50%;width:18px;height:18px;line-height:18px;
        text-align:center;">${i+1}</div>`,
      iconSize: [18, 18], iconAnchor: [9, 9]
    }),
    interactive: false
  }).addTo(map);
}

/* ── update colours ── */
function update(hour) {
  const counts = TRAFFIC_DATA[hour];
  segments.forEach((seg, i) => seg.setStyle({ color: countToColor(counts[i]) }));
  document.getElementById('time-label').textContent =
    '\\u{1F550} ' + String(hour).padStart(2,'0') + ':00';
}

/* ── slider ── */
const slider = document.getElementById('slider');
function syncSlider() {
  const pct = ((+slider.value - 1) / 22) * 100;
  slider.style.setProperty('--pct', pct.toFixed(1));
  update(+slider.value);
}
slider.addEventListener('input', syncSlider);
syncSlider();
</script>
</body>
</html>
""")

with open("traffic_map.html", "w") as f:
    f.write(html)

print("Saved: traffic_map.html")
