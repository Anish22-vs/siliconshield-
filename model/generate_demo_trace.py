#!/usr/bin/env python3
"""Visualize actual Python model responses (not a simulator waveform)."""
from pathlib import Path
from reference_model import ProtectedMemory

mem = ProtectedMemory()
addr = 3
mem.write(addr, 0xA5)
steps = [("Clean read", mem.read(addr))]
mem.inject(addr, 0x004)
steps.append(("1-bit fault", mem.read(addr)))
steps.append(("After scrub", mem.read(addr)))
mem.inject(addr, 0x014)
steps.append(("2-bit fault", mem.read(addr)))
mem.write(addr, 0xA5)
steps.append(("After rewrite", mem.read(addr)))

parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1010" height="382" viewBox="0 0 1010 382" role="img" aria-label="SiliconShield Lite Python reference model response sequence">
<rect width="1010" height="382" rx="20" fill="#0d1523"/>
<text x="30" y="42" font-family="Arial,sans-serif" font-size="23" font-weight="700" fill="#f2f7ff">SiliconShield Lite | Reference model trace</text>
<text x="30" y="67" font-family="Arial,sans-serif" font-size="13" fill="#9fb0ca">Executed Python model · Address 3 · Data 0xA5 · Not a Vivado waveform</text>
<path d="M30 87 H980" stroke="#34445c"/>
''']
labels = [("Read response", 154), ("Single error", 213), ("Double error", 265), ("Syndrome", 317)]
for name, y in labels:
    parts.append(f'<text x="30" y="{y}" dominant-baseline="middle" font-family="Arial,sans-serif" font-size="14" fill="#d7e4f5">{name}</text>')
for i,(label,r) in enumerate(steps):
    x=202+i*155
    accent = "#fca5a5" if r.double_error else "#facc15" if r.single_error else "#6ee7b7"
    parts.append(f'<rect x="{x}" y="105" width="145" height="232" rx="10" fill="#152236" stroke="#3b4e68"/>')
    parts.append(f'<text x="{x+72.5}" y="124" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#c5d6ee">{label}</text>')
    vals = [(f"0x{r.data:02X}",154,accent,22), (str(int(r.single_error)),213,"#facc15" if r.single_error else "#99abc4",17), (str(int(r.double_error)),265,"#fca5a5" if r.double_error else "#99abc4",17), (str(r.syndrome),317,"#c5d6ee",17)]
    for v,y,color,size in vals:
        parts.append(f'<text x="{x+72.5}" y="{y}" dominant-baseline="middle" text-anchor="middle" font-family="monospace" font-size="{size}" font-weight="700" fill="{color}">{v}</text>')
    for y in [180,239,291]:
        parts.append(f'<path d="M{x+12} {y} H{x+133}" stroke="#2d405a"/>')
parts.append('<text x="30" y="360" font-family="Arial,sans-serif" font-size="12" fill="#9fb0ca">Green: clean read · Yellow: corrected and scrubbed · Red: invalid payload flagged as uncorrectable</text></svg>')
output=Path(__file__).resolve().parents[1]/"docs/assets/reference-demo.svg"
output.write_text("\n".join(parts)+"\n", encoding="utf-8")
print(output)
