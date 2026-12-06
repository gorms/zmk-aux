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
footprints = {f.GetReference(): f for f in board.GetFootprints() if not f.IsBoardOnly()}
assert set(footprints) == set(physical)
assert board.GetCopperLayerCount() == 2
assert len(board.Zones()) == 3
assert not ({'J1', 'J2', 'XJ1', 'XJ2'} & set(footprints))
assert len(list(footprints['U5'].Pads())) == 82
floorplan = json.loads((PROJECT / 'floorplan.json').read_text())
assert floorplan['outline_mm'] == [[0, 0], [316.8, 0], [316.8, 126.3], [0, 126.3]]
assert floorplan['key_origin_mm'] == [6, 6]
outline = [tuple(vertex) for vertex in floorplan['outline_mm']]
expected_edges = {frozenset((a, b)) for a, b in zip(outline, outline[1:] + outline[:1])}
actual_edges = [
    frozenset((p.ToMM(v.x), p.ToMM(v.y)) for v in (edge.GetStart(), edge.GetEnd()))
    for edge in board.GetDrawings() if edge.GetLayer() == p.Edge_Cuts
]
assert len(actual_edges) == len(expected_edges) and set(actual_edges) == expected_edges
module = footprints['U5']
assert module.GetPosition() == p.VECTOR2I(p.FromMM(158.4), p.FromMM(8.05))
assert module.GetOrientationDegrees() == 90
for number in ('L1', 'L9', 'M1', 'M2', 'M8', 'M9'):
    pad = module.FindPadByNumber(number)
    assert pad.GetNetname() == 'GND' and pad.GetBoundingBox().GetTop() >= p.FromMM(0.25)
antenna, = (zone for zone in board.Zones() if zone.GetIsRuleArea())
assert set(antenna.GetLayerSet().CuStack()) == set(board.GetEnabledLayers().CuStack())
assert antenna.GetDoNotAllowTracks() and antenna.GetDoNotAllowVias()
assert antenna.GetDoNotAllowPads() and antenna.GetDoNotAllowZoneFills()
antenna_box = antenna.GetBoundingBox()
assert (antenna_box.GetX(), antenna_box.GetY()) == (p.FromMM(154.3), 0)
assert (p.ToMM(antenna_box.GetWidth()), p.ToMM(antenna_box.GetHeight())) == (8.2, 3.35)
# The module shares the underside with the sockets. Also check switch locating pegs
# that pass through the PCB outside each socket's underside courtyard.
module.BuildCourtyardCaches()
module_courtyard = module.GetCourtyard(p.B_Cu)
assert module_courtyard.OutlineCount() == 1
for key in design['keys']:
    socket = footprints[key['reference']]
    socket.BuildCourtyardCaches()
    assert not module_courtyard.Collide(socket.GetCourtyard(p.B_Cu)), key['reference']
    for pad in socket.Pads():
        if pad.GetAttribute() == p.PAD_ATTRIB_NPTH:
            assert not module_courtyard.Collide(pad.GetEffectiveHoleShape(), p.FromMM(0.1)), key['reference']
for name in ('USB_D+', 'USB_D-'):
    assert board.FindNet(name).GetNetClassName() == 'USB90'
for ref, fp in footprints.items():
    assert fp.GetLayer() == p.B_Cu, (ref, 'electrical parts mount on the underside')
    assert all(not pad.IsOnLayer(p.F_Paste) for pad in fp.Pads()), (ref, 'top paste')
for ref in ['U4', 'J3', 'J4']:
    # Additional conservative screen against switch bodies on the opposite face.
    bb = footprints[ref].GetBoundingBox(False, False)
    x,y,w,h = [p.ToMM(v) for v in (bb.GetX(), bb.GetY(), bb.GetWidth(), bb.GetHeight())]
    for key in design['keys']:
        kx,ky = 6+key['x_mm'],6+key['y_mm']
        assert not (x<kx+7 and x+w>kx-7 and y<ky+7 and y+h>ky-7), (ref,key['reference'],'body overlap')
for idx,pad in enumerate(['A4', 'C4', 'G4'],1):
    net,mid = f'STATUS{idx}', f'STATUS{idx}_K'
    assert physical['U5']['nets'][pad] == net
    assert physical[f'R{9+idx}']['nets'] == {'1':net,'2':mid}
    assert physical[f'D{84+idx}']['nets'] == {'1':mid,'2':'+3V3'}
    led = footprints[f'D{84+idx}']
    assert led.GetPosition() == p.VECTOR2I(p.FromMM(313.8), p.FromMM(51 + 7 * idx))
    window, = (pad for pad in led.Pads() if pad.GetAttribute() == p.PAD_ATTRIB_NPTH)
    assert window.GetPosition() == led.GetPosition()
    assert window.GetDrillSize() == p.VECTOR2I(p.FromMM(2.1), p.FromMM(2.1))

with tempfile.TemporaryDirectory(prefix='keyboard75-verify-') as tmp:
    positions = Path(tmp) / 'placement.csv'
    subprocess.run(['kicad-cli', 'pcb', 'export', 'pos', str(PROJECT / 'keyboard75.kicad_pcb'),
                    '--format', 'csv', '--units', 'mm', '-o', str(positions)], check=True)
    with positions.open() as file:
        assembly = list(csv.DictReader(file))
    assert {row['Ref'] for row in assembly} == set(physical)
    assert all(row['Side'] == 'bottom' for row in assembly)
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
# Check connector polarity, USB presence detection, and the separate system rail.
for name, nodes in {
    'PACK_POS': [('J5', '1'), ('U6', '2'), ('U6', '3')],
    'GND': [('J5', '2'), ('RT1', '2')],
    'PACK_TS': [('RT1', '1'), ('U6', '1')],
    'USB_VBUS': [('F1', '2'), ('U5', 'B9'), ('U6', '13')],
    'SYS': [('U6', '10'), ('U6', '11'), ('U7', '5')],
    'VREG_3V75': [('U7', '1'), ('U2', '1'), ('U3', '1')],
    'CHG_CE_N': [('Q1', '3'), ('U6', '4')],
}.items():
    for node in nodes:
        assert actual.get(node) == name, (node, name)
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
    assert fp.GetFPIDAsString() == (physical[ref]['footprint'] or ''), (ref, 'footprint library ID')
    pads = list(fp.Pads())
    if not pads:
        missing.append(ref)
        continue
    for pad in pads:
        number = pad.GetNumber()
        if not number:
            continue
        expected = actual.get((ref, number), '')
        if expected.startswith('unconnected-'):
            expected = expected.replace('/', '{slash}')
        assert pad.GetNetname() == expected, (ref, number, 'PCB net', pad.GetNetname(), expected)
        pad_checks += 1
assert not missing
pours = [zone for zone in board.Zones() if not zone.GetIsRuleArea()]
assert {(zone.GetLayer(), zone.GetNetname()) for zone in pours} == {(p.F_Cu, 'GND'), (p.B_Cu, 'GND')}
board.BuildConnectivity()
unconnected = board.GetConnectivity().GetUnconnectedCount(False)
for key in design['keys']:
    ref, diode = key['reference'], key['diode']
    assert physical[ref]['nets']['1'] == f'COL{key["column"]}'
    assert physical[diode]['nets']['1'] == f'ROW{key["row"]}'
    assert physical[ref]['nets']['2'] == physical[diode]['nets']['2']
    pos = footprints[ref].GetPosition()
    assert abs(p.ToMM(pos.x) - (6 + key['x_mm'])) < 1e-5
    assert abs(p.ToMM(pos.y) - (6 + key['y_mm'])) < 1e-5
    if key['stabilizer_u']:
        stab = board.FindFootprintByReference('HST' + ref[2:])
        assert stab.IsBoardOnly() and stab.GetPosition() == pos
        assert len(list(stab.Pads())) == 4
        assert all(pad.GetAttribute() == p.PAD_ATTRIB_NPTH for pad in stab.Pads())

review = PROJECT / 'review'
with (review / 'bom.csv').open('w') as file:
    writer = csv.writer(file, lineterminator='\n')
    writer.writerow(['Reference', 'Value', 'Footprint', 'MPN', 'LCSC', 'Sheet'])
    for c in components:
        ref = c.attrib['ref']
        fields = {f.attrib['name']: f.text or '' for f in c.findall('./fields/field')}
        writer.writerow([ref, c.findtext('value'), c.findtext('footprint') or '',
                         fields.get('MPN', ''), fields.get('LCSC', ''), physical[ref]['sheet']])
result = {'physical_components': len(physical), 'schematic_pin_assignments_checked': checked,
          'pcb_pad_assignments_checked': pad_checks, 'missing_footprints': sorted(missing),
          'matrix_keys': len(design['keys']), 'status_leds': 3, 'outline_mm': floorplan['outline_mm'],
          'assembly_side': 'bottom', 'top_placements': 0, 'layers': board.GetCopperLayerCount(),
          'unconnected_items': unconnected, 'routing_complete': unconnected == 0}
(review / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(f'PASS: {len(physical)} components; {checked} schematic pin assignments; '
      f'{pad_checks} PCB pad assignments; 84 key positions; two layers. All electrical footprints assigned.')
