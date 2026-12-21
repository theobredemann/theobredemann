#!/usr/bin/env python3
"""Builds assets/header.svg: name, role and one day of a solar plant as a thin line.
Data: public Kaggle solar plant dataset (Plant 1), see data/plant1_15min.csv. Stdlib only."""
import csv, datetime as dt, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
import collections
allp = [(dt.datetime.fromisoformat(r["t"]), float(r["dc_kw"])) for r in csv.DictReader(open(ROOT / "data/plant1_15min.csv"))]
days = collections.defaultdict(list)
for t, v in allp: days[t.date()].append((t, v))
# smoothest full day = clearest sky
full = {d: p for d, p in days.items() if len(p) >= 94}
roughness = lambda p: sum(abs(a[1] - b[1]) for a, b in zip(p, p[1:])) / max(v for _, v in p)
DAY = min(full, key=lambda d: roughness(full[d]))
pts = full[DAY]
print("day", DAY)
vmax = max(v for _, v in pts)
W, H, X0, X1, Y0, Y1 = 900, 230, 40, 860, 205, 150
secs = lambda t: t.hour * 3600 + t.minute * 60
xy = [(X0 + secs(t) / 86400 * (X1 - X0), Y0 - v / vmax * (Y0 - Y1)) for t, v in pts]
d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in xy)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="-apple-system,'Segoe UI',Helvetica,Arial,sans-serif">
<style>
:root{{--fg:#1f2328;--mut:#656d76;--acc:#1a7f37;--ln:#d0d7de}}
@media (prefers-color-scheme:dark){{:root{{--fg:#f0f6fc;--mut:#8b949e;--acc:#3fb950;--ln:#30363d}}}}
.curve{{stroke-dasharray:2400;stroke-dashoffset:2400;animation:draw 3.2s ease-out .2s forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.curve{{animation:none;stroke-dashoffset:0}}}}
</style>
<text x="40" y="68" font-size="40" font-weight="600" fill="var(--fg)" letter-spacing="-0.5">Théo Bredemann</text>
<text x="40" y="100" font-size="17" fill="var(--mut)">Technical Lead · IoT, Edge &amp; Connected Products</text>
<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="var(--ln)"/>
<path class="curve" d="{d}" fill="none" stroke="var(--acc)" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/>
</svg>'''
(ROOT / "assets/header.svg").write_text(svg)
print(len(svg))
