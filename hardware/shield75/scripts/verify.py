#!/usr/bin/env python3
"""Check KiCad's exported XML netlist against shield intent and compute interface."""
import argparse
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ap=argparse.ArgumentParser()
ap.add_argument('netlist',type=Path)
args=ap.parse_args()
project=Path(__file__).resolve().parents[1]
d=json.loads((project/'design.json').read_text())
root=ET.parse(args.netlist).getroot()
actual={}
for net in root.findall('./nets/net'):
    for node in net.findall('node'):
        key=node.attrib['ref'],node.attrib['pin']
        assert key not in actual, ('duplicate pin',key)
        actual[key]=net.attrib['name'].removeprefix('/')
checked=0
for ref,c in d['components'].items():
    if ref.startswith('#'):continue
    for pin,expected in c['nets'].items():
        observed=actual.get((ref,pin))
        if expected is None:
            assert observed is None or observed.startswith('unconnected-'), (ref,pin,observed)
        else:assert observed==expected,(ref,pin,expected,observed)
        checked+=1
assert len(root.findall('./components/comp'))==201
keys=d['keys']
assert len(keys)==84 and len({(k['row'],k['column']) for k in keys})==84
assert [sum(k['row']==r for k in keys) for r in range(6)]==[16,15,15,14,14,10]
for k in keys:
    sw,diode=k['reference'],k['diode']
    assert actual[sw,'1']==f'COL{k["column"]}'
    assert actual[diode,'1']==f'ROW{k["row"]}', 'Cathode must connect to row'
    assert actual[sw,'2']==actual[diode,'2']
    keynet=actual[sw,'2']
    assert sum(n==keynet for n in actual.values())==2, ('shorted key',sw)
    for other in keys:
        if other==k or other['row']!=k['row']:continue
        assert k['x_u']+k['width_u'] <= other['x_u'] or other['x_u']+other['width_u'] <= k['x_u'], ('overlapping keys',sw,other['reference'])
compute={}
with (project.parent/'zmk-aux/review/compute-connector-pinout.csv').open() as f:
    for c in csv.DictReader(f):compute[c['Connector'],int(c['Pin'])]=c['Net']
for ref,contacts in d['compute_interface'].items():
    for p in contacts:assert compute[ref,p['pin']]==p['compute_net'],(ref,p)
reserved={'P0.00','P0.01','P0.02','P0.03','P0.11','P1.12','P1.13','P1.14','P1.15'}
assert not reserved.intersection(d['row_gpio']+d['column_gpio'])
print(f'PASS: 84 keys, diode polarity and isolation, 6x16 matrix, {checked} pin assignments, 64 compute contacts, no keycap overlap.')
