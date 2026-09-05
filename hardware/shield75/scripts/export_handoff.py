#!/usr/bin/env python3
"""Export review BOM and GPIO mapping from the validated design manifest."""
import csv
import json
from pathlib import Path

project=Path(__file__).resolve().parents[1]
d=json.loads((project/'design.json').read_text())
with (project/'review/bom.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['Reference','Value','Footprint','MPN','LCSC','Sheet','Status'])
    for ref,c in d['components'].items():
        if ref.startswith('#'):continue
        fields=c['fields']
        status=fields.get('Status',fields.get('Footprint status',''))
        if not fields.get('MPN'):status+='; select exact supplier part'
        w.writerow([ref,c['value'],c['footprint'],fields.get('MPN',''),fields.get('LCSC',''),c['sheet'],status.strip('; ')])
with (project/'review/compute-interface.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['Connector','Pin','Compute net','Shield net'])
    for ref,contacts in d['compute_interface'].items():
        for p in contacts:w.writerow([ref,p['pin'],p['compute_net'],p['shield_net'] or 'NC'])
with (project/'review/gpio-map.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['Function','GPIO','Scan configuration'])
    for i,gpio in enumerate(d['row_gpio']):w.writerow([f'ROW{i}',gpio,'input; active high; pull-down'])
    for i,gpio in enumerate(d['column_gpio']):w.writerow([f'COL{i}',gpio,'output; active high'])
    for function,gpio in [('I2S_BCLK','P1.12'),('I2S_LRCK','P1.13'),('I2S_DOUT','P1.14'),('AUDIO_EN','P1.06'),('DAC_XSMT','P1.07')]:
        w.writerow([function,gpio,'output'])
print('Exported BOM, compute interface and GPIO map.')
