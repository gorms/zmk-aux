#!/usr/bin/env python3
"""Check the staged boards' physical and electrical mating interface."""
import json
from pathlib import Path
import pcbnew as p

HW = Path(__file__).resolve().parents[2]
compute = p.LoadBoard(str(HW / 'zmk-aux/pcb-review/zmk-aux.kicad_pcb'))
shield = p.LoadBoard(str(HW / 'shield75/pcb-review/shield75.kicad_pcb'))
manifest = json.loads((HW / 'shield75/design.json').read_text())
cf = {f.GetReference(): f for f in compute.GetFootprints()}
sf = {f.GetReference(): f for f in shield.GetFootprints()}
checked = 0
for ref, contacts in manifest['compute_interface'].items():
    cp = {a.GetNumber(): a for a in cf[ref].Pads()}
    sp = {a.GetNumber(): a for a in sf[ref].Pads()}
    assert len(cp) == len(sp) == 32
    for entry in contacts:
        n = str(entry['pin'])
        c, s = cp[n], sp[n]
        x = p.ToMM(c.GetPosition().x) - 100 + 276.8
        y = p.ToMM(c.GetPosition().y) - 100
        assert abs(x - p.ToMM(s.GetPosition().x)) < 1e-5, (ref, n, 'x')
        assert abs(y - p.ToMM(s.GetPosition().y)) < 1e-5, (ref, n, 'y')
        assert c.GetNetname() == entry['compute_net'], (ref, n, 'compute net')
        assert s.GetNetname() == (entry['shield_net'] or ''), (ref, n, 'shield net')
        checked += 1
assert checked == 64
assert compute.GetCopperLayerCount() == 4
assert shield.GetCopperLayerCount() == 2
for ref in ['H1', 'H2', 'H3']:
    c = cf[ref].GetPosition()
    expected = (p.ToMM(c.x) - 100 + 276.8, p.ToMM(c.y) - 100)
    assert any(
        f.GetReference().startswith('H')
        and abs(p.ToMM(f.GetPosition().x) - expected[0]) < 1e-5
        and abs(p.ToMM(f.GetPosition().y) - expected[1]) < 1e-5
        for f in sf.values()
    ), (ref, 'mounting hole')
print('PASS: 64 contacts align and match the schematic interface; 3 mounting holes align; shield 2 layers, compute 4 layers.')
