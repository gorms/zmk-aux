#!/usr/bin/env python3
"""Compare exported schematic connectivity, manifest and native PCB."""
import csv
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import pcbnew as p

PROJECT = Path(__file__).resolve().parents[1]
design = json.loads((PROJECT / 'design.json').read_text())
physical = {ref: c for ref, c in design['components'].items() if not ref.startswith('#')}
board = p.LoadBoard(str(PROJECT / 'keyboard75.kicad_pcb'))
footprints = {f.GetReference(): f for f in board.GetFootprints() if not f.GetReference().startswith('H')}
assert set(footprints) == set(physical)
assert board.GetCopperLayerCount() == 4
assert len(board.Zones()) == 3
assert not ({'J1', 'J2', 'XJ1', 'XJ2'} & set(footprints))
assert len(list(footprints['U5'].Pads())) == 82

with tempfile.TemporaryDirectory(prefix='keyboard75-verify-') as tmp:
    output = Path(tmp) / 'netlist.xml'
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', str(PROJECT / 'keyboard75.kicad_sch'),
                    '--format', 'kicadxml', '-o', str(output)], check=True)
    xml = ET.parse(output).getroot()
components = xml.findall('./components/comp')
assert len(components) == len(physical)
assert {c.attrib['ref'] for c in components} == set(physical)
actual = {}
for net in xml.findall('./nets/net'):
    for node in net.findall('node'):
        actual[node.attrib['ref'], node.attrib['pin']] = net.attrib['name']
checked = 0
for ref, c in physical.items():
    for number, expected in c['nets'].items():
        if expected:
            assert actual.get((ref, number)) == expected, (ref, number, expected, actual.get((ref, number)))
            checked += 1
    for (other_ref, number), net in actual.items():
        if other_ref == ref and not net.startswith('unconnected-'):
            assert c['nets'].get(number) == net, (ref, number, 'unexpected schematic net', net)

pad_checks = 0
missing = []
paths = {c.attrib['ref']: {c.find('sheetpath').attrib['tstamps'] + stamp
                          for stamp in c.findtext('tstamps').split()} for c in components}
for ref, fp in footprints.items():
    assert fp.GetPath().AsString() in paths[ref], (ref, 'schematic UUID path')
    pads = list(fp.Pads())
    if not pads:
        missing.append(ref)
        continue
    for pad in pads:
        number = pad.GetNumber()
        if not number:
            continue
        expected = physical[ref]['nets'].get(number) or ''
        assert pad.GetNetname() == expected, (ref, number, 'PCB net', pad.GetNetname(), expected)
        pad_checks += 1
assert set(missing) == {f'SW{i}' for i in range(1, 85)} | {'J4'}
for key in design['keys']:
    ref, diode = key['reference'], key['diode']
    assert physical[ref]['nets']['1'] == f'COL{key["column"]}'
    assert physical[diode]['nets']['1'] == f'ROW{key["row"]}'
    assert physical[ref]['nets']['2'] == physical[diode]['nets']['2']
    pos = footprints[ref].GetPosition()
    assert abs(p.ToMM(pos.x) - (6 + key['x_mm'])) < 1e-5
    assert abs(p.ToMM(pos.y) - (50 + key['y_mm'])) < 1e-5

review = PROJECT / 'review'
with (review / 'bom.csv').open('w') as file:
    writer = csv.writer(file)
    writer.writerow(['Reference', 'Value', 'Footprint', 'MPN', 'LCSC', 'Sheet'])
    for c in components:
        ref = c.attrib['ref']
        fields = {f.attrib['name']: f.text or '' for f in c.findall('./fields/field')}
        writer.writerow([ref, c.findtext('value'), c.findtext('footprint') or '',
                         fields.get('MPN', ''), fields.get('LCSC', ''), physical[ref]['sheet']])
result = {'physical_components': len(physical), 'schematic_pin_assignments_checked': checked,
          'pcb_pad_assignments_checked': pad_checks, 'missing_footprints': sorted(missing),
          'matrix_keys': len(design['keys']), 'layers': 4, 'routing_complete': False}
(review / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(f'PASS: {len(physical)} components; {checked} schematic pin assignments; '
      f'{pad_checks} PCB pad assignments; 84 key positions; four layers. 85 footprints pending.')
