#!/usr/bin/env python3
"""Builds assets/panel.svg: an 'edge node status' card for the profile README.

Data: public Kaggle "Solar Power Generation Data" (Plant 1, 15 May - 17 Jun 2020),
aggregated per timestamp in data/plant1_15min.csv (plant DC power, irradiation, module temp).
Baseline: expected = a * irradiation * (1 + b * (T_module - 25)), least squares. Stdlib only.
"""
import csv, datetime as dt, collections, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = []
for r in csv.DictReader(open(ROOT / "data/plant1_15min.csv")):
    rows.append((dt.datetime.fromisoformat(r["t"]), float(r["irr"]), float(r["temp"]), float(r["dc_kw"])))

# fit
act = [x for x in rows if x[1] > 0.05]
best = None
for k in range(-10, 3):
    b = k / 1000
    num = sum(g * i * (1 + b * (T - 25)) for _, i, T, g in act)
    den = sum((i * (1 + b * (T - 25))) ** 2 for _, i, T, g in act)
    a = num / den
    sse = sum((g - a * i * (1 + b * (T - 25))) ** 2 for _, i, T, g in act)
    if best is None or sse < best[0]:
        best = (sse, a, b)
_, A, B = best
exp = lambda i, T: A * i * (1 + B * (T - 25))

byday = collections.defaultdict(list)
for t, i, T, g in rows:
    byday[t.date()].append((t, i, T, g, exp(i, T)))
days = sorted(byday)
pr = {d: sum(r[3] for r in byday[d]) / sum(r[4] for r in byday[d]) for d in days}
low = min(pr, key=pr.get)

# window: 3 days centred on the lowest-PR day
li = days.index(low)
win = days[max(0, li - 1): max(0, li - 1) + 3]
pts = [r for d in win for r in byday[d]]
t0 = pts[0][0]; span = (pts[-1][0] - t0).total_seconds()
ymax = max(max(p[3], p[4]) for p in pts) * 1.08

W, H = 900, 450
BG, FG, MUT, ACC, WARN, LINE = "#0d1117", "#e6edf3", "#7d8590", "#3fb950", "#f0883e", "#30363d"
o = []
add = o.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">')
add(f'<rect width="{W}" height="{H}" rx="12" fill="{BG}" stroke="{LINE}"/>')
add(f'<rect x="0" y="0" width="{W}" height="40" rx="12" fill="#161b22"/><rect x="0" y="28" width="{W}" height="12" fill="#161b22"/>')
for n, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    add(f'<circle cx="{24 + n * 20}" cy="20" r="6" fill="{c}"/>')
add(f'<text x="100" y="25" fill="{MUT}" font-size="13">theo@edge-node-01 ~ status</text>')
add(f'<circle cx="{W-110}" cy="20" r="5" fill="{ACC}"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>')
add(f'<text x="{W-98}" y="25" fill="{ACC}" font-size="13">ONLINE</text>')

# left: key/values
kv = [("name", "Théo Bredemann"), ("role", "Technical Lead @ Reckon.ai"), ("base", "Porto, PT"),
      ("focus", "IoT · Edge · Computer Vision"), ("stack", "Python · Kafka · MQTT · C"),
      ("hw", "PCB · NuttX · ESP32"), ("domain", "Energy tech, solar, ESG"), ("edu", "MBA AI (USP) · B.E. Electronics"),
      ("langs", "PT · EN · ES")]
y = 76
for k, v in kv:
    add(f'<text x="28" y="{y}" fill="{MUT}" font-size="13">{k:<7}</text><text x="100" y="{y}" fill="{FG}" font-size="13">{html.escape(v)}</text>')
    y += 24
add(f'<text x="28" y="{y+10}" fill="{ACC}" font-size="13">$ <tspan fill="{FG}">tail -f /var/log/curiosity</tspan><tspan fill="{ACC}">_<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></tspan></text>')

# chart
cx, cy, cw, ch = 440, 84, 430, 190
add(f'<text x="{cx}" y="60" fill="{FG}" font-size="13">output vs weather-aware baseline</text>')

for f in (0, .5, 1):
    yy = cy + ch - f * ch / 1.08 * (ymax / ymax)
add(f'<line x1="{cx}" y1="{cy+ch}" x2="{cx+cw}" y2="{cy+ch}" stroke="{LINE}"/>')
for f in (.25, .5, .75):
    yy = cy + ch - f * ch
    add(f'<line x1="{cx}" y1="{yy:.1f}" x2="{cx+cw}" y2="{yy:.1f}" stroke="{LINE}" stroke-dasharray="2 4"/>')
    add(f'<text x="{cx-6}" y="{yy+4:.1f}" fill="{MUT}" font-size="10" text-anchor="end">{round(f*ymax/1000)}k</text>')
X = lambda t: cx + (t - t0).total_seconds() / span * cw
Y = lambda v: cy + ch - v / ymax * ch
def path(idx):
    return " ".join(("M" if n == 0 else "L") + f"{X(p[0]):.1f},{Y(p[idx]):.1f}" for n, p in enumerate(pts))
# gap fill between actual and expected where actual < expected
add(f'<path d="{path(4)}" fill="none" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 3"/>')
add(f'<path d="{path(3)}" fill="none" stroke="{ACC}" stroke-width="2"/>')
for d in win:
    t = dt.datetime.combine(d, dt.time(0))
    add(f'<text x="{X(t)+4:.1f}" y="{cy+ch+16}" fill="{MUT}" font-size="10">{d:%b %d}</text>')
add(f'<line x1="{cx}" y1="{cy+ch+26}" x2="{cx+22}" y2="{cy+ch+26}" stroke="{ACC}" stroke-width="2"/><text x="{cx+28}" y="{cy+ch+30}" fill="{MUT}" font-size="11">measured</text>')
add(f'<line x1="{cx+100}" y1="{cy+ch+26}" x2="{cx+122}" y2="{cy+ch+26}" stroke="{MUT}" stroke-width="1.5" stroke-dasharray="4 3"/><text x="{cx+128}" y="{cy+ch+30}" fill="{MUT}" font-size="11">expected (irradiation, temp)</text>')

# bottom: daily performance ratio strip
by = 354
add(f'<text x="28" y="{by-12}" fill="{FG}" font-size="13">daily performance ratio · {days[0]:%d %b} – {days[-1]:%d %b %Y} · {len(days)} days</text>')
bw = (W - 56) / len(days)
for n, d in enumerate(days):
    v = pr[d]
    hgt = max(4, (v - 0.90) / 0.20 * 44)
    col = WARN if d == low else ACC
    op = 1 if d == low else 0.55 + 0.4 * min(1, abs(v - 1) / 0.05)
    add(f'<rect x="{28 + n*bw + 1:.1f}" y="{by + 46 - hgt:.1f}" width="{bw-2:.1f}" height="{hgt:.1f}" rx="1.5" fill="{col}" opacity="{op:.2f}"/>')
add(f'<text x="28" y="{by+66}" fill="{MUT}" font-size="11">lowest: {low:%b %d} at {pr[low]*100:.1f}% of baseline (a trigger to look, not proof of a fault)</text>')
add(f'<text x="{W-28}" y="{H-14}" fill="{MUT}" font-size="10" text-anchor="end">public Kaggle solar dataset, Plant 1 · DC power, dataset units</text>')
add('</svg>')
(ROOT / "assets/panel.svg").write_text("\n".join(o))
print("low", low, round(pr[low], 4), "fit", round(A, 1), B, "window", win, "days", len(days))
