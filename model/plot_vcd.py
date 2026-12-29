#!/usr/bin/env python3
"""Render the actual Icarus VCD trace as a portable SVG; no Vivado UI imitation."""
from pathlib import Path
from html import escape

root = Path(__file__).resolve().parents[1]
source = root / "results/demo.vcd"
target = root / "docs/assets/rtl-demo.svg"
symbols, widths, values = {}, {}, {}
time_ps = 0
end_ps = 0

for raw in source.read_text().splitlines():
    line = raw.strip()
    if line.startswith("$var "):
        _, kind, length, symbol, name, *_ = line.split()
        symbols[symbol] = name
        widths[name] = int(length)
        values[name] = []
    elif line.startswith("#"):
        time_ps = int(line[1:])
        end_ps = max(end_ps, time_ps)
    elif line and line[0] in "01xzXZ" and line[1:] in symbols:
        values[symbols[line[1:]]].append((time_ps, line[0].lower()))
    elif line.startswith("b") and len(line.split()) == 2:
        value, symbol = line[1:].split()
        if symbol in symbols:
            values[symbols[symbol]].append((time_ps, value.lower()))

assert end_ps == 126000, f"Unexpected demo duration: {end_ps}"
signals = [
    ("clk", "#88a2c1"), ("rst", "#88a2c1"), ("write_en", "#7dd3fc"),
    ("read_en", "#7dd3fc"), ("inject_en", "#c4b5fd"),
    ("fault_mask", "#c4b5fd"), ("read_valid", "#7dd3fc"),
    ("read_data", "#6ee7b7"), ("single_error", "#facc15"),
    ("double_error", "#fca5a5"), ("syndrome", "#a5b4fc"),
]
width, height = 1240, 625
x0, x1, y0, pitch = 175, 1215, 142, 38
def xpos(ps):
    return x0 + (x1-x0) * ps / end_ps
def label_bits(value, length):
    if any(c not in "01" for c in value):
        return "X"
    number = int(value, 2)
    return str(number) if length == 4 else f"0x{number:0{(length+3)//4}X}"
svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Actual SiliconShield Lite Icarus RTL waveform from the VCD capture">
<rect width="{width}" height="{height}" rx="18" fill="#0b1320"/>
<text x="24" y="34" font-family="Arial,sans-serif" font-size="22" font-weight="700" fill="#f2f7ff">SiliconShield Lite | Captured RTL waveform</text>
<text x="24" y="56" font-family="Arial,sans-serif" font-size="13" fill="#a3b6d1">Icarus Verilog 12.0 · actual GitHub Actions simulation data · no Vivado UI / no hardware measurement</text>
<text x="24" y="90" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#d4e3f7">Time (ns)</text>
''']
for ns in range(0, 127, 10):
    x = xpos(ns*1000)
    svg.append(f'<path d="M{x:.2f} 96 V558" stroke="#23344b" stroke-width="1"/>')
    svg.append(f'<text x="{x:.2f}" y="90" text-anchor="middle" fill="#a3b6d1" font-family="monospace" font-size="12">{ns}</text>')
for ns, txt, color in [(45,"Clean","#6ee7b7"),(65,"Corrected","#facc15"),(75,"Scrubbed","#6ee7b7"),(95,"DBE","#fca5a5"),(115,"Recovered","#6ee7b7")]:
    x = xpos(ns*1000)
    svg.append(f'<path d="M{x:.2f} 114 V558" stroke="{color}" stroke-opacity=".38" stroke-dasharray="4 4"/>')
    svg.append(f'<text x="{x:.2f}" y="107" text-anchor="middle" fill="{color}" font-family="Arial,sans-serif" font-size="12" font-weight="700">{txt}</text>')
for i,(name,color) in enumerate(signals):
    y=y0+i*pitch
    svg.append(f'<rect x="15" y="{y-16}" width="1200" height="32" rx="3" fill="#142033" fill-opacity="{0.6 if i%2==0 else 0.25}"/>')
    svg.append(f'<text x="24" y="{y+4}" font-family="monospace" font-size="13" fill="{color}">{name}</text>')
    entries=values[name]
    if not entries or entries[0][0]!=0:
        entries=[(0,"x")]+entries
    last_y=None
    for j,(t,v) in enumerate(entries):
        t2=entries[j+1][0] if j+1<len(entries) else end_ps
        a,b=xpos(t),xpos(t2)
        if b<=a:
            continue
        if widths[name]==1:
            yy=y-9 if v=="1" else y+9 if v=="0" else y
            if last_y is not None and last_y!=yy:
                svg.append(f'<path d="M{a:.2f} {last_y} V{yy}" stroke="{color}" stroke-width="1.8"/>')
            svg.append(f'<path d="M{a:.2f} {yy} H{b:.2f}" stroke="{color}" stroke-width="1.8"'+(' stroke-dasharray="3 3"' if v not in ('0','1') else '')+'/>')
            last_y=yy
        else:
            dx=min(4,(b-a)/3)
            svg.append(f'<path d="M{a:.2f} {y} L{a+dx:.2f} {y-10} H{b-dx:.2f} L{b:.2f} {y} L{b-dx:.2f} {y+10} H{a+dx:.2f} Z" fill="{color}" fill-opacity=".055" stroke="{color}" stroke-width="1.2"/>')
            if b-a>24:
                value=label_bits(v,widths[name])
                svg.append(f'<text x="{(a+b)/2:.2f}" y="{y+4}" fill="{color}" font-family="monospace" font-size="11" text-anchor="middle">{escape(value)}</text>')
svg.append('''<path d="M24 570 H1215" stroke="#34445c"/>
<text x="24" y="592" fill="#d7e4f5" font-family="Arial,sans-serif" font-size="12">A5 is restored at 65 ns; the next read has no error. At 95 ns the double-error flag marks the zero payload invalid.</text>
<text x="24" y="610" fill="#91a5bf" font-family="Arial,sans-serif" font-size="11">Data source: results/demo.vcd · trace contains actual signal transitions; generated graphic, not an AMD Vivado screenshot.</text>
</svg>''')
target.write_text("\n".join(svg)+"\n")
print(f"Rendered {target} from {source}")
