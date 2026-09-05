#!/usr/bin/env python3
"""Generate a fresh 84-key ANSI shield schematic and physical-layout manifest.

Native KiCad files become authoritative after generation. Existing schematics
are never overwritten. No external downloads or additional packages required.
"""
import argparse
import csv
import html
import importlib.util
import json
import math
from pathlib import Path
import uuid

HW = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('compute', HW / 'compute/scripts/generate.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
Q, effects, prop, pin, rect = g.Q, g.effects, g.prop, g.pin, g.rect
NS = uuid.UUID('460c89cb-c89e-48c1-99d3-7f45f2a6771b')
U = lambda s: str(uuid.uuid5(NS, s))
ROOT = U('shield75')
LIBS, META, COMPONENTS = {}, {}, {}


def definition(name, body, coords, ref, footprint='', height=5.08):
    LIBS[name] = g.symbol(name, [body], ref, footprint, on_board=name != 'PWR_FLAG')
    META[name] = (coords, footprint, height)


def block(name, pins, ref='U', footprint='', width=17.78):
    body, coords, height = g.block_pins(pins, width)
    definition(name, body, coords, ref, footprint, height)


def symbols():
    hdr = [(str(i), str(i), 'passive') for i in range(1, 33, 2)] + [(str(i), str(i), 'passive') for i in range(2, 33, 2)]
    block('ComputeSocket', hdr, 'J', 'Compute:Header_2x16_P2mm', 5.08)
    ends = {'1': (-5.08, 0, 0), '2': (5.08, 0, 1)}
    terminals = pin('1', '~', -5.08, 0, 0) + pin('2', '~', 5.08, 0, 180)
    line = lambda pts: '(polyline (pts ' + ' '.join(f'(xy {x} {y})' for x, y in pts) + ') (stroke (width .254) (type default)) (fill (type none)))'
    definition('R', rect(-2.54, 1, 2.54, -1) + terminals, ends, 'R', 'PCM_JLCPCB:R_0603')
    definition('Fuse', rect(-2.54, 1, 2.54, -1) + line([(-2.54, 0), (2.54, 0)]) + terminals, ends, 'F', 'PCM_JLCPCB:R_1206')
    sw = line([(-2.54, 0), (2.54, 1.5)]) + terminals
    definition('MX_Hotswap', sw, ends, 'SW')
    definition('Reset', sw, ends, 'SW', 'PCM_JLCPCB:SW_TS-1088-AR02016')
    # Pin 1 is cathode (left); pin 2 is anode (right).
    diode = line([(-1.27, -1.27), (-1.27, 1.27)]) + line([(-1.27, 0), (1.27, -1.27), (1.27, 1.27), (-1.27, 0)])
    definition('D', diode + pin('1','K',-5.08,0,0,length=3.81) + pin('2','A',5.08,0,180,length=3.81), ends, 'D', 'PCM_JLCPCB:D_SOD-123')
    cap = line([(-.635, -1.8), (-.635, 1.8)]) + line([(.635, -1.8), (.635, 1.8)])
    definition('C', cap + pin('1','~',-5.08,0,0,length=4.445) + pin('2','~',5.08,0,180,length=4.445), ends, 'C', 'PCM_JLCPCB:C_0603')
    usb = [('A5', 'CC1', 'passive'), ('B5', 'CC2', 'passive'), ('A6', 'D+', 'passive'), ('B6', 'D+', 'passive'),
           ('A7', 'D-', 'passive'), ('B7', 'D-', 'passive'), ('A8', 'SBU1', 'passive'), ('B8', 'SBU2', 'passive'),
           ('A9B4', 'VBUS', 'passive'), ('B9A4', 'VBUS', 'passive'), ('A12B1', 'GND', 'passive'), ('B12A1', 'GND', 'passive'), ('S1', 'SHIELD', 'passive')]
    block('USB_C_16', usb, 'J', 'PCM_JLCPCB:TYPE-C-SMD_HX-TYPE-C-16PIN', 10.16)
    block('AP2112K_3V3', [('1', 'VIN', 'power_in'), ('2', 'GND', 'power_in'), ('3', 'EN', 'input'), ('4', 'NC', 'no_connect'), ('5', 'VOUT', 'power_out')], footprint='PCM_JLCPCB:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BL', width=10.16)
    block('USBLC6_2SC6', [('1', 'IO1', 'passive'), ('2', 'GND', 'power_in'), ('3', 'IO2', 'passive'), ('6', 'IO1', 'passive'), ('5', 'VBUS', 'power_in'), ('4', 'IO2', 'passive')], footprint='PCM_JLCPCB:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL', width=10.16)
    dac = [('1','CPVDD','power_in'),('2','CAPP','output'),('3','CPGND','power_in'),('4','CAPM','output'),('5','VNEG','output'),
           ('6','OUTL','output'),('7','OUTR','output'),('8','AVDD','power_in'),('9','AGND','power_in'),('10','DEMP','input'),
           ('20','DVDD','power_in'),('19','DGND','power_in'),('18','LDOO','power_out'),('17','XSMT','input'),('16','FMT','input'),
           ('15','LRCK','input'),('14','DIN','input'),('13','BCK','input'),('12','SCK','input'),('11','FLT','input')]
    block('PCM5102A', dac, footprint='PCM_JLCPCB:TSSOP-20_4.4x6.5mm_P0.65mm')
    block('SJ1_3533NG', [('1','SLEEVE','passive'),('2','TIP_L','passive'),('3','RING_R','passive')], ref='J', width=10.16)
    definition('PWR_FLAG', pin('1','pwr',0,0,90,'power_out',0) + line([(0,0),(0,2),(-1,2),(0,3),(1,2),(0,2)]), {'1':(0,0,1)}, '#FLG')


class Sheet:
    def __init__(self, name, page, size='A3'):
        self.name, self.page, self.size = name, page, size
        self.uuid = ROOT if page == 1 else U(name)
        self.path = '/' + ROOT if page == 1 else '/' + ROOT + '/' + U('sheet-' + name)
        self.items, self.instances, self.used = [], [], set()
        self.key_ends = {}
        self.serial = 0

    def ident(self):
        self.serial += 1
        return U(self.name + ':' + str(self.serial))

    def text(self, text, x, y, size=1.27):
        self.items.append(f'(text {Q(text)} (at {x} {y} 0) {effects(size,justify="left")} (uuid "{self.ident()}"))')

    def wire(self, x, y, ex, ey):
        self.items.append(f'(wire (pts (xy {x} {y}) (xy {ex} {ey})) (stroke (width 0) (type default)) (uuid "{self.ident()}"))')

    def label(self, net, x, y, side):
        angle = 180 if side == 0 else 0
        justify = 'right' if side == 0 else 'left'
        self.items.append(f'(global_label {Q(net)} (shape bidirectional) (at {x} {y} {angle}) {effects(.9,justify=justify)} (uuid "{self.ident()}") {prop("Intersheetrefs", "${INTERSHEET_REFS}", x, y)})')

    def add(self, key, ref, value, x, y, nets, fields=None):
        self.used.add(key)
        coords, fp, height = META[key]
        props = prop('Reference', ref, x, y-height-3.81, False, 1.27) + prop('Value', value, x, y-height-1.27, False, .95)
        props += prop('Footprint', fp, x, y) + prop('Datasheet', (fields or {}).get('Datasheet',''), x, y)
        props += ''.join(prop(k,v,x,y) for k,v in (fields or {}).items() if k != 'Datasheet')
        onboard = key != 'PWR_FLAG'
        self.instances.append(f'(symbol (lib_id "Shield:{key}") (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom {"yes" if onboard else "no"}) (on_board {"yes" if onboard else "no"}) (dnp no) (uuid "{U(ref)}") {props} (instances (project "shield75" (path "{self.path}" (reference "{ref}") (unit 1)))))')
        assert ref not in COMPONENTS, ref
        COMPONENTS[ref] = {'value':value, 'symbol':key, 'footprint':fp, 'nets':nets, 'fields':fields or {}, 'sheet':self.name}
        for pad,(px,py,side) in coords.items():
            sx,sy = round(x+px,4),round(y-py,4)
            net = nets.get(pad)
            if net is None:
                self.items.append(f'(no_connect (at {sx} {sy}) (uuid "{self.ident()}"))')
            else:
                if self.name == 'matrix' and net.startswith('K'):
                    ends = self.key_ends.setdefault(net, [])
                    ends.append((sx, sy))
                    if len(ends) == 2:
                        (ax, ay), (bx, by) = ends
                        elbow = round(max(ax, bx) + 2.54, 4)
                        self.wire(ax, ay, elbow, ay)
                        self.wire(elbow, ay, elbow, by)
                        self.wire(elbow, by, bx, by)
                        self.label(net, elbow, round((ay+by)/2,4), 1)
                    continue
                ex = round(sx+(-3.81 if side==0 else 3.81),4)
                self.wire(sx,sy,ex,sy)
                self.label(net,ex,sy,side)

    def child(self, name, title, x, y):
        self.items.append(f'(sheet (at {x} {y}) (size 71.12 15.24) (stroke (width .254) (type default)) (fill (color 0 0 0 0)) (uuid "{U("sheet-"+name)}") {prop("Sheetname",title,x,y-1.27,False)} {prop("Sheetfile",name+".kicad_sch",x,y+17.78,False)} (instances (project "shield75" (path "/{ROOT}" (page "{2 if name=="matrix" else 3}")))))')

    def write(self, out):
        embedded = ''.join(LIBS[k].replace('(symbol '+Q(k), '(symbol '+Q('Shield:'+k),1) for k in sorted(self.used))
        sheet_instances = '(sheet_instances (path "/" (page "1")))' if self.page == 1 else ''
        data = f'(kicad_sch (version 20250114) (generator "shield75_generator") (uuid "{self.uuid}") (paper "{self.size}") (title_block (title "ZMK AUX - 75% US ANSI - {self.name}") (date "2026-09-05") (rev "A-draft")) (lib_symbols {embedded}) '+''.join(self.items+self.instances)+sheet_instances+' (embedded_fonts no))\n'
        (out / (self.name+'.kicad_sch')).write_text(data)


def layout():
    rows = [
        [('Esc',1)]+[(f'F{i}',1) for i in range(1,13)]+[('PrtSc',1),('Ins',1),('Del',1)],
        [('` ~',1)]+[(v,1) for v in ['1 !','2 @','3 #','4 $','5 %','6 ^','7 &','8 *','9 (','0 )','- _','= +']]+[('Backspace',2),('Home',1)],
        [('Tab',1.5)]+[(v,1) for v in ['Q','W','E','R','T','Y','U','I','O','P','[ {','] }']]+[('\\ |',1.5),('PgUp',1)],
        [('Caps',1.75)]+[(v,1) for v in ['A','S','D','F','G','H','J','K','L','; :',"' \""]]+[('Enter',2.25),('PgDn',1)],
        [('LShift',2.25)]+[(v,1) for v in ['Z','X','C','V','B','N','M',', <','. >','/ ?']]+[('RShift',1.75),('Up',1),('End',1)],
        [('LCtrl',1.25),('LWin',1.25),('LAlt',1.25),('Space',6.25),('RAlt',1),('Fn',1),('RCtrl',1),('Left',1),('Down',1),('Right',1)]
    ]
    keys=[]
    for r,row in enumerate(rows):
        x=0
        for legend,w in row:
            i=len(keys)+1
            keys.append({'reference':f'SW{i}','diode':f'D{i}','legend':legend,'x_u':x,'y_u':r,'width_u':w,'x_mm':round((x+w/2)*19.05,4),'y_mm':round((r+.5)*19.05,4),'row':r,'column':int(x+w/2),'stabilizer_u':6.25 if w==6.25 else 2 if w>=2 else None})
            x+=w
        assert x==16,(r,x)
    assert len(keys)==84
    assert len({(k['row'],k['column']) for k in keys})==84
    return keys


def physical_artifacts(out, keys):
    (out/'layout.json').write_text(json.dumps({'units_mm':19.05,'width_u':16,'height_u':6,'keys':keys},indent=2)+'\n')
    with (out/'matrix.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=keys[0].keys());w.writeheader();w.writerows(keys)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1056 480"><rect width="1056" height="480" fill="#17202a"/>', '<text x="24" y="32" fill="white" font-family="sans-serif" font-size="22">ZMK AUX · 75% US ANSI · 84 keys</text>']
    for k in keys:
        x,y,w=24+k['x_u']*63,60+k['y_u']*63,k['width_u']*63-4
        colour='#446476' if k['width_u']>1 or k['legend'] in ['Up','Left','Down','Right'] else '#ecf0f1'
        ink='white' if colour=='#446476' else '#17202a'
        svg += [f'<rect x="{x}" y="{y}" width="{w}" height="59" rx="5" fill="{colour}"/>',f'<text x="{x+w/2}" y="{y+27}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="{ink}">{html.escape(k["legend"])}</text>',f'<text x="{x+w/2}" y="{y+46}" text-anchor="middle" font-family="sans-serif" font-size="9" fill="{ink}">{k["reference"]} · R{k["row"]} C{k["column"]}</text>']
    svg.append('<text x="24" y="462" fill="#ccd6de" font-family="sans-serif" font-size="13">19.05 mm pitch · 304.8 × 114.3 mm key field · Case, plate and PCB outline remain to be designed</text></svg>')
    (out/'layout.svg').write_text(''.join(svg))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    assert not (out/'shield75.kicad_sch').exists(), 'Refusing to overwrite existing schematic'
    symbols();keys=layout();physical_artifacts(out,keys)
    for filename in ['sym-lib-table','fp-lib-table']:
        text=(HW/'zmk-aux'/filename).read_text().replace('${KIPRJMOD}/Compute', '${KIPRJMOD}/../zmk-aux/Compute')
        if filename=='sym-lib-table':
            text=text.rstrip()[:-1]+' (lib (name "Shield") (type "KiCad") (uri "${KIPRJMOD}/Shield.kicad_sym") (options "") (descr "Shield schematic symbols")))\n'
        (out/filename).write_text(text)
    (out/'Shield.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "shield75_generator") '+''.join(LIBS.values())+')\n')
    project=json.loads((HW/'zmk-aux/zmk-aux.kicad_pro').read_text());project['meta']['filename']='shield75.kicad_pro'
    (out/'shield75.kicad_pro').write_text(json.dumps(project,indent=2)+'\n')

    s=Sheet('shield75',1)
    s.text('75% US ANSI SHIELD — COMPUTE INTERFACE / USB / POWER',15.24,17.78,2)
    s.text('J1/J2 mate pin-for-pin to the compute board. Connector selection and stack height are provisional.',15.24,25.4)
    rowpins=[f'P0.{i:02}' for i in range(4,10)]
    colpins=[f'P0.{i:02}' for i in range(12,28)]
    used={n:f'ROW{i}' for i,n in enumerate(rowpins)}|{n:f'COL{i}' for i,n in enumerate(colpins)}
    used.update({'+3V3':'+3V3','GND':'GND','USB_VBUS':'USB_VBUS','USB_DP':'USB_DP','USB_DM':'USB_DM','RESET_N':'RESET_N',
                 'P1.12_I2S_BCLK':'I2S_BCLK','P1.13_I2S_LRCK':'I2S_LRCK','P1.14_I2S_DOUT':'I2S_DOUT','P1.06':'AUDIO_EN','P1.07':'DAC_XSMT'})
    pinout={}
    for ref,nets,x in [('J1',g.J1,60.96),('J2',g.J2,139.7)]:
        mapped={str(i):used.get(n) for i,n in enumerate(nets,1)}
        s.add('ComputeSocket',ref,'2x16 / 2mm SOCKET',x,68.58,mapped,{'MPN':'TBD mating socket','Status':'Check orientation and mating height'})
        pinout[ref]=[{'pin':i,'compute_net':n,'shield_net':mapped[str(i)]} for i,n in enumerate(nets,1)]
    s.add('USB_C_16','J3','USB-C USB2 DEVICE',236.22,63.5,{'A5':'CC1','B5':'CC2','A6':'USB_DP','B6':'USB_DP','A7':'USB_DM','B7':'USB_DM','A8':None,'B8':None,'A9B4':'VBUS_RAW','B9A4':'VBUS_RAW','A12B1':'GND','B12A1':'GND','S1':'GND'},{'MPN':'HX-TYPE-C-16PIN','Status':'Verify exact connector drawing before PCB release'})
    s.add('USBLC6_2SC6','U1','USBLC6-2SC6',340.36,55.88,{'1':'USB_DP','6':'USB_DP','3':'USB_DM','4':'USB_DM','2':'GND','5':'VBUS_RAW'},{'MPN':'USBLC6-2SC6','Datasheet':'https://www.st.com/resource/en/datasheet/usblc6-2.pdf'})
    s.add('R','R1','5.1k 1%',213.36,104.14,{'1':'CC1','2':'GND'})
    s.add('R','R2','5.1k 1%',279.4,104.14,{'1':'CC2','2':'GND'})
    s.add('C','C1','100nF 16V',350.52,96.52,{'1':'VBUS_RAW','2':'GND'})
    s.add('Fuse','F1','PTC 500mA >=6V',43.18,139.7,{'1':'VBUS_RAW','2':'USB_VBUS'},{'Status':'1206 PTC supplier / trip curve pending'})
    s.add('AP2112K_3V3','U2','AP2112K-3.3TRG1',139.7,139.7,{'1':'USB_VBUS','2':'GND','3':'USB_VBUS','4':None,'5':'+3V3'},{'MPN':'AP2112K-3.3TRG1','Datasheet':'https://www.diodes.com/datasheet/download/AP2112.pdf'})
    s.add('C','C2','4.7uF 10V',43.18,170.18,{'1':'USB_VBUS','2':'GND'})
    s.add('C','C3','1uF 10V',109.22,170.18,{'1':'USB_VBUS','2':'GND'})
    s.add('C','C4','4.7uF 10V',175.26,170.18,{'1':'+3V3','2':'GND'})
    s.add('Reset','SW85','RESET',251.46,139.7,{'1':'RESET_N','2':'GND'})
    for i,net in enumerate(['VBUS_RAW','USB_VBUS','GND']):
        s.add('PWR_FLAG',f'#FLG0{i+1}','PWR_FLAG',279.4+i*38.1,175.26,{'1':net})
    s.child('matrix','84-key matrix',20.32,210.82);s.child('audio','Stereo AUX output',127,210.82)
    s.text('USB-powered revision; no battery / RGB / encoder.\nUSB data: 90-ohm differential, ESD close to connector.\nUSB current and suspend behaviour require firmware validation.',238.76,215.9,1.05)
    s.text('Rows: P0.04..09. Columns: P0.12..27. COL2ROW: diode cathodes at rows.\nUnused compute contacts are intentionally open. SWD stays accessible on compute.\nRegulator is rated 600mA electrically; thermal / USB budgets are lower and must be checked.',15.24,251.46,1.05)

    m=Sheet('matrix',2,'A2')
    m.text('84-KEY MATRIX — 6 ROWS x 16 COLUMNS — COL2ROW',20.32,17.78,2)
    m.text('One normally-open MX switch and one 1N4148W diode per key. Cathode = diode pin 1 = ROW. See layout.svg for physical staggering.',20.32,27.94,1.2)
    for k in keys:
        x,y=35.56+k['column']*33.02,58.42+k['row']*48.26
        mid='K'+k['reference'][2:]
        m.add('MX_Hotswap',k['reference'],k['legend'],x,y,{'1':f'COL{k["column"]}','2':mid},{'MPN':'CPG151101S11','Assembly':'Hot-swap socket; MX switch installed manually','Footprint status':'Socket footprint must be selected and verified before layout'})
        m.add('D',k['diode'],'1N4148W',x,y+20.32,{'1':f'ROW{k["row"]}','2':mid},{'MPN':'1N4148W','LCSC':'C81598'})
    m.text('Input rows: GPIO_ACTIVE_HIGH | GPIO_PULL_DOWN. Output columns: GPIO_ACTIVE_HIGH.\n84 populated positions; 12 unused matrix positions. Ghost prevention is provided by the individual diodes.\nMechanical: 19.05mm pitch, ANSI Enter, 6.25u Space, 1.75u right Shift. Stabilizers: Backspace, Enter, left Shift and Space.',20.32,370.84,1.2)

    a=Sheet('audio',3)
    a.text('STEREO AUX LINE OUTPUT — PCM5102A',15.24,17.78,2)
    a.text('3-wire I2S, BCLK-derived PLL; SCK tied low. 3.5mm TRS line output for a high-impedance input, not headphones.',15.24,27.94,1.2)
    a.add('AP2112K_3V3','U3','AP2112K-3.3TRG1',55.88,55.88,{'1':'USB_VBUS','2':'GND','3':'AUDIO_EN','4':None,'5':'+3V3_A'},{'MPN':'AP2112K-3.3TRG1'})
    a.add('R','R3','100k',43.18,93.98,{'1':'AUDIO_EN','2':'GND'})
    a.add('C','C5','1uF 10V',43.18,121.92,{'1':'USB_VBUS','2':'GND'})
    a.add('C','C6','10uF 10V',43.18,149.86,{'1':'+3V3_A','2':'GND'})
    a.add('PCM5102A','U4','PCM5102APWR',180.34,68.58,{'1':'+3V3_A','2':'CAPP','3':'GND','4':'CAPM','5':'VNEG','6':'DAC_L','7':'DAC_R','8':'+3V3_A','9':'GND','10':'GND','20':'+3V3_A','19':'GND','18':'LDOO','17':'DAC_XSMT','16':'GND','15':'DAC_LRCK','14':'DAC_DIN','13':'DAC_BCLK','12':'GND','11':'GND'},{'MPN':'PCM5102APWR','Datasheet':'https://www.ti.com/lit/ds/symlink/pcm5102a.pdf'})
    for i,(signal,dest) in enumerate([('I2S_BCLK','DAC_BCLK'),('I2S_LRCK','DAC_LRCK'),('I2S_DOUT','DAC_DIN')],4):
        a.add('R',f'R{i}','33R',302.26,43.18+(i-4)*25.4,{'1':signal,'2':dest})
    a.add('R','R7','100k',302.26,119.38,{'1':'DAC_XSMT','2':'GND'})
    for i,(value,n1,n2,x,y) in enumerate([
        ('2.2uF 10V','CAPP','CAPM',129.54,124.46),('2.2uF 10V','VNEG','GND',198.12,124.46),('100nF 10V','LDOO','GND',129.54,152.4),
        ('100nF 10V','+3V3_A','GND',198.12,152.4),('100nF 10V','+3V3_A','GND',129.54,180.34),('100nF 10V','+3V3_A','GND',198.12,180.34)],7):
        a.add('C',f'C{i}',value,x,y,{'1':n1,'2':n2})
    a.add('R','R8','470R',43.18,203.2,{'1':'DAC_L','2':'LINE_L'})
    a.add('R','R9','470R',129.54,203.2,{'1':'DAC_R','2':'LINE_R'})
    a.add('C','C13','2.2nF C0G',43.18,233.68,{'1':'LINE_L','2':'GND'})
    a.add('C','C14','2.2nF C0G',129.54,233.68,{'1':'LINE_R','2':'GND'})
    a.add('SJ1_3533NG','J4','3.5mm TRS AUX',302.26,190.5,{'1':'GND','2':'LINE_L','3':'LINE_R'},{'MPN':'SJ1-3533NG','Footprint status':'Author/verify from manufacturer drawing before layout','Assembly':'Through-hole / procurement pending','Datasheet':'https://www.sameskydevices.com/product/resource/sj1-353xng.pdf'})
    a.text('P1.06 = AUDIO_EN, default OFF. P1.07 = DAC_XSMT, default MUTED.\nFirmware: I2S and XSMT low before enabling supply; start clocks, then unmute.\nMute and wait >=3ms before stopping clocks / powering down.\nKeep all I2S outputs low while DAC is unpowered to prevent back-powering.\nPower down audio for USB suspend. No MCLK or I2C codec driver required.',238.76,236.22,1.05)
    a.text('C10/C11/C12: one at each DVDD/AVDD/CPVDD pin. Common GND plane.\nPlace flying / VNEG capacitors next to DAC; keep charge-pump loop away from outputs.\nThe 470R / 2.2nF filters follow the TI reference. Jack ESD protection remains a layout/release review item.',15.24,259.08,.95)
    for sheet in [s,m,a]:sheet.write(out)
    (out/'design.json').write_text(json.dumps({'components':COMPONENTS,'compute_interface':pinout,'row_gpio':rowpins,'column_gpio':colpins,'keys':keys},indent=2)+'\n')
    print(f'Generated 3 schematic sheets; {len(keys)} keys; {len(COMPONENTS)-3} physical components in {out}')


if __name__=='__main__':main()
