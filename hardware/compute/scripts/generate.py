#!/usr/bin/env python3
"""Generate the initial native KiCad compute-board design.

Native KiCad files are authoritative after generation. Use --out with a fresh
directory to compare a regenerated draft; existing designs are never overwritten.
Requires KiCad's pcbnew Python bindings (Arch: /usr/bin/python).
"""
from pathlib import Path
import argparse
import csv
import json
import math
import shutil
import uuid

HERE = Path(__file__).resolve().parent
HW = HERE.parents[1]
PINS = json.loads((HERE / 'nora-b106-pins.json').read_text())['pins']
Q = lambda s: json.dumps(str(s), ensure_ascii=False)
NS = uuid.UUID('ad8542b9-7286-4679-b451-1d71520206b9')
U = lambda s: str(uuid.uuid5(NS, str(s)))
ROOT = U('compute-root')
DS = 'https://content.u-blox.com/sites/default/files/NORA-B1_DataSheet_UBX-20027119.pdf'


def gpio_net(n):
    return {'P1.12':'P1.12_I2S_BCLK', 'P1.13':'P1.13_I2S_LRCK',
            'P1.14':'P1.14_I2S_DOUT', 'P1.15':'P1.15_I2S_DIN',
            'P1.11':'P1.11_I2S_MCLK', 'P1.02':'P1.02_I2C_SDA',
            'P1.03':'P1.03_I2C_SCL'}.get(n,n)


def module_net(p):
    n=PINS[p].split('/')[0]
    if n.startswith('P'):
        return {'P0.00':'XL1','P0.01':'XL2'}.get(n,gpio_net(n))
    return {'VSS':'GND','VDD':'+3V3','VDDH':'+3V3','VBUS':'USB_VBUS',
            'USB_DP':'USB_DP','USB_DM':'USB_DM','SWDIO':'SWDIO',
            'SWDCLK':'SWDCLK','RESET_N':'RESET_N'}.get(n)


J1=['+3V3','GND','USB_VBUS','GND','USB_DP','USB_DM'] + [gpio_net(f'P0.{i:02}') for i in range(2,26)] + ['GND','GND']
J2=['+3V3','GND'] + [gpio_net(f'P0.{i:02}') for i in range(26,32)] + [gpio_net(f'P1.{i:02}') for i in range(16)] + ['SWDIO','SWDCLK','RESET_N'] + ['GND']*5
assert len(J1)==len(J2)==32


def effects(size=1.0, hide=False, justify=''):
    return f'(effects (font (size {size} {size}))'+(' (justify '+justify+')' if justify else '')+(' (hide yes)' if hide else '')+')'


def prop(name,value,x=0,y=0,hidden=True,size=1.0,justify=''):
    return f'(property {Q(name)} {Q(value)} (at {x} {y} 0) {effects(size,hidden,justify)})'


def pin(num,name,x,y,angle,typ='passive',length=2.54):
    return f'(pin {typ} line (at {x} {y} {angle}) (length {length}) (name {Q(name)} {effects(.9)}) (number {Q(num)} {effects(.8)}))'


def rect(x1,y1,x2,y2):
    return f'(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width .254) (type default)) (fill (type background)))'


def symbol(name,units,ref='U',footprint='',datasheet='',on_board=True):
    return (f'(symbol {Q(name)} (pin_names (offset .8)) (exclude_from_sim no) (in_bom {"yes" if on_board else "no"}) (on_board {"yes" if on_board else "no"}) '
            +prop('Reference',ref,0,3,False)+prop('Value',name,0,-3,False)
            +prop('Footprint',footprint)+prop('Datasheet',datasheet)
            +''.join(f'(symbol {Q(name+"_"+str(i)+"_1")} {body})' for i,body in enumerate(units,1))+')')


def block_pins(items,width=17.78):
    # Equal columns; items = (pad, name, electrical type).
    n=(len(items)+1)//2
    height=(n+1)*2.54/2
    body=rect(-width,height,width,-height)
    coords={}
    for i,(pad,name,typ) in enumerate(items):
        side=0 if i<n else 1;row=i if i<n else i-n
        x=(-1 if side==0 else 1)*(width+2.54)
        y=(n-1)*1.27-row*2.54
        body+=pin(pad,name,x,y,0 if side==0 else 180,typ)
        coords[pad]=(x,y,side)
    return body,coords,height


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--schematic-only', action='store_true', help='Generate schematic and local libraries without a PCB layout')
    args=ap.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    for name in ['compute.kicad_sch','compute.kicad_pcb','compute.kicad_pro']:
        if (out/name).exists():raise SystemExit(f'Refusing to overwrite {out/name}; generate into a fresh directory.')
    pretty=out/'Compute.pretty';pretty.mkdir(exist_ok=True)
    # Module is represented in three units: infrastructure, port 0, port 1.
    groups=[[],[],[]]
    for pad,name in PINS.items():
        base=name.split('/')[0]
        unit=1 if base.startswith('P0.') and base not in ['P0.00','P0.01'] else 2 if base.startswith('P1.') else 0
        typ='bidirectional' if base.startswith('P') or base in ['USB_DP','USB_DM','SWDIO'] else 'input' if base in ['SWDCLK','RESET_N'] else 'power_in' if base in ['VSS','VDD','VDDH','VBUS'] else 'no_connect'
        groups[unit].append((pad,name,typ))
    blocks=[block_pins(g,20.32) for g in groups]
    libs={'NORA-B106':symbol('NORA-B106',[b[0] for b in blocks],footprint='Compute:NORA-B106',datasheet=DS)}
    hdr_items=[(str(i),str(i),'passive') for i in range(1,33,2)]+[(str(i),str(i),'passive') for i in range(2,33,2)]
    hb,hcoords,hh=block_pins(hdr_items,5.08)
    libs['Header_2x16']=symbol('Header_2x16',[hb],ref='J',footprint='Compute:Header_2x16_P2mm')
    cb=(f'(polyline (pts (xy -1.8 .65) (xy 1.8 .65)) (stroke (width .3) (type default)) (fill (type none)))'
        f'(polyline (pts (xy -1.8 -.65) (xy 1.8 -.65)) (stroke (width .3) (type default)) (fill (type none)))'
        +pin('1','~',0,3.81,270,length=3.16)+pin('2','~',0,-3.81,90,length=3.16))
    libs['C']=symbol('C',[cb],ref='C',footprint='Compute:C_0603')
    xb=rect(-1.27,2,1.27,-2)+pin('1','~',-5.08,0,0,length=3.81)+pin('2','~',5.08,0,180,length=3.81)
    libs['Crystal']=symbol('Crystal',[xb],ref='Y',footprint='Compute:FC-135R_L3.2-W1.5')
    # Exposed pads provide both debug and a simple reset contact pair.
    tb='(circle (center 0 0) (radius .7) (stroke (width .2) (type default)) (fill (type none)))'+pin('1','~',0,-2.54,90,length=1.84)
    libs['TestPoint']=symbol('TestPoint',[tb],ref='TP',footprint='Compute:TestPoint_1.5mm')
    fb=pin('1','pwr',0,0,90,'power_out',0)+'(polyline (pts (xy 0 0) (xy 0 2) (xy -1 2) (xy 0 3) (xy 1 2) (xy 0 2)) (stroke (width .2) (type default)) (fill (type none)))'
    libs['PWR_FLAG']=symbol('PWR_FLAG',[fb],ref='#FLG',on_board=False)
    (out/'Compute.kicad_sym').write_text('(kicad_symbol_lib (version 20241209) (generator "compute_generator") '+''.join(libs.values())+')\n')
    inherited=(HW/'zmk-aux/sym-lib-table').read_text().rstrip()
    (out/'sym-lib-table').write_text(inherited[:-1]+'  (lib (name "Compute") (type "KiCad") (uri "${KIPRJMOD}/Compute.kicad_sym") (options "") (descr "Compute board local symbols"))\n)\n')
    inherited=(HW/'zmk-aux/fp-lib-table').read_text().rstrip()
    (out/'fp-lib-table').write_text(inherited[:-1]+'  (lib (name "Compute") (type "KiCad") (uri "${KIPRJMOD}/Compute.pretty") (options "") (descr "Compute board local footprints"))\n)\n')

    instances=[];items=[];components={}
    def label(net,x,y,side=0,ident=''):
        items.append(f'(label {Q(net)} (at {x} {y} 0) {effects(1.0,justify="right bottom" if side==0 else "left bottom")} (uuid {Q(U("label"+ident))}))')
    def wire(x,y,ex,ey,ident):
        items.append(f'(wire (pts (xy {x} {y}) (xy {ex} {ey})) (stroke (width 0) (type default)) (uuid {Q(U("wire"+ident))}))')
    def connect(coords,nets,cx,cy,ident):
        for pad,(px,py,side) in coords.items():
            x=round(cx+px,4);y=round(cy-py,4);net=nets.get(pad)
            if net is None:
                items.append(f'(no_connect (at {x} {y}) (uuid {Q(U("nc"+ident+pad))}))')
            else:
                ex=round(x+(-5.08 if side==0 else 5.08),4)
                wire(x,y,ex,y,ident+pad);label(net,ex,y,side,ident+pad)
    def inst(key,ref,value,x,y,unit=1,footprint=None,extra=None,dnp=False):
        ident=U(ref+':'+str(unit)); onboard=key!='PWR_FLAG'
        fp=footprint or {'NORA-B106':'Compute:NORA-B106','Header_2x16':'Compute:Header_2x16_P2mm','C':'Compute:C_0603','Crystal':'Compute:FC-135R_L3.2-W1.5','TestPoint':'Compute:TestPoint_1.5mm'}.get(key,'')
        h=blocks[unit-1][2] if key=='NORA-B106' else hh if key=='Header_2x16' else 5.08
        display=value if key not in ['NORA-B106','Header_2x16'] else ('NORA-B106-00B' if key=='NORA-B106' else '2x16 / 2.00 mm')
        fields=prop('Reference',ref,x,y-h-3,False,1.27)+prop('Value',display,x,y-h-.5,False,1.0)+prop('Footprint',fp,x,y)+prop('Datasheet',DS if key=='NORA-B106' else (extra or {}).get('Datasheet',''),x,y)
        if key=='C':
            fields=prop('Reference',ref,x+3.81,y-1.27,False,1.27,'left')+prop('Value',display,x+3.81,y+1.27,False,.9,'left')+prop('Footprint',fp,x,y)+prop('Datasheet',(extra or {}).get('Datasheet',''),x,y)
        elif key=='PWR_FLAG':
            fields=prop('Reference',ref,x,y,True)+prop('Value',display,x,y-5.08,False,1.0)+prop('Footprint','',x,y)+prop('Datasheet','',x,y)
        for k,v in (extra or {}).items():
            if k!='Datasheet':fields+=prop(k,v,x,y)
        instances.append(f'(symbol (lib_id "Compute:{key}") (at {x} {y} 0) (unit {unit}) (exclude_from_sim no) (in_bom {"yes" if onboard else "no"}) (on_board {"yes" if onboard else "no"}) (dnp {"yes" if dnp else "no"}) (uuid {Q(ident)}) {fields} (instances (project "compute" (path "/{ROOT}" (reference {Q(ref)}) (unit {unit})))))')
        if onboard and ref not in components:components[ref]={'value':value,'footprint':fp,'uuid':ident,'fields':extra or {},'nets':{}}
    def text(s,x,y,size=1.27):
        items.append(f'(text {Q(s)} (at {x} {y} 0) {effects(size,justify="left")} (uuid {Q(U(s))}))')
    for unit,(x,y) in enumerate([(60.96,66.04),(60.96,162.56),(167.64,162.56)],1):
        inst('NORA-B106','U1','NORA-B106-00B',x,y,unit,extra={'LCSC':'C5438434','Manufacturer':'u-blox','MPN':'NORA-B106-00B'})
        connect(blocks[unit-1][1],{p:module_net(p) for p,_,_ in groups[unit-1]},x,y,'U1'+str(unit))
    components['U1']['nets']={p:module_net(p) for p in PINS}
    for ref,nets,x in [('J1',J1,269.24),('J2',J2,360.68)]:
        inst('Header_2x16',ref,'2x16 2mm bottom-facing header',x,68.58,extra={'MPN':'TBD low-profile 2mm mating pair','Assembly':'THT; fit after SMT','Status':'Mating height and supplier pending'})
        mapping={str(i):n for i,n in enumerate(nets,1)}
        components[ref]['nets']=mapping;connect(hcoords,mapping,x,68.58,ref)
    cap_specs=[('C1','4.7uF / 10V','+3V3',137.16,53.34,'C19666','CL10A475KP8NNNC'),
               ('C2','100nF / 16V','+3V3',162.56,53.34,'C14663','CC0603KRX7R7BB104'),
               ('C3','100nF / 16V','USB_VBUS',187.96,53.34,'C14663','CC0603KRX7R7BB104'),
               ('C4','22pF / 50V / C0G','XL1',137.16,99.06,'C1653','0603CG220J500NT'),
               ('C5','22pF / 50V / C0G','XL2',187.96,99.06,'C1653','0603CG220J500NT')]
    for ref,value,net,x,y,lcsc,mpn in cap_specs:
        inst('C',ref,value,x,y,extra={'LCSC':lcsc,'MPN':mpn})
        mapping={'1':net,'2':'GND'};components[ref]['nets']=mapping
        for pad,dy in [('1',-3.81),('2',3.81)]:
            ey=y+dy+(-2.54 if pad=='1' else 2.54);wire(x,y+dy,x,ey,ref+pad);label(mapping[pad],x,ey,1,ref+pad)
    inst('Crystal','Y1','32.768kHz / CL=12.5pF',162.56,86.36,extra={'LCSC':'C32346','MPN':'Q13FC13500004','Manufacturer':'Seiko Epson'})
    components['Y1']['nets']={'1':'XL1','2':'XL2'}
    connect({'1':(-5.08,0,0),'2':(5.08,0,1)},components['Y1']['nets'],162.56,86.36,'Y1')
    for i,net in enumerate(['+3V3','GND','SWDIO','SWDCLK','RESET_N','P0.11'],1):
        ref=f'TP{i}';x=243.84+(i-1)*25.4;y=160.02
        inst('TestPoint',ref,net,x,y);components[ref]['nets']={'1':net}
        wire(x,y+2.54,x,y+5.08,ref);label(net,x,y+5.08,1,ref)
    for i,net in enumerate(['+3V3','USB_VBUS','GND'],1):
        x=137.16+25.4*(i-1);y=119.38
        inst('PWR_FLAG',f'#FLG0{i}','PWR_FLAG',x,y)
        label(net,x,y,1,'flag'+net)
    text('COMPUTE REV A — SCHEMATIC DRAFT',15.24,17.78,2)
    text('01  MODULE POWER, CLOCK AND DEBUG',15.24,22.86,1.5)
    text('02  LOCAL DECOUPLING AND LF CRYSTAL',124.46,22.86,1.5)
    text('03  SHIELD INTERFACE — BOTTOM-FACING HEADERS',238.76,22.86,1.5)
    text('04  PORT 0 BREAKOUT',15.24,129.54,1.5)
    text('05  PORT 1 / AUDIO BREAKOUT',121.92,129.54,1.5)
    text('06  TOP-SIDE DEBUG TEST PADS',238.76,134.62,1.5)
    text('Regulated 3.3 V supplied by shield. VDDH tied to VDD.\nUSB_VBUS is the USB supply/sense input only; do not power GPIO from 5 V.\nShield owns USB-C, ESD protection, regulator, battery and audio codec.',238.76,109.22,1.15)
    text('External 22 pF loads are an initial value for CL=12.5 pF.\nDisable internal LF crystal capacitors; verify effective load on prototype.',124.46,74.93,.95)
    text('PWR_FLAG describes external shield power; no on-board regulator.',124.46,127,.85)
    text('46 GPIO are exposed. XL1/XL2 are reserved for the LF crystal.\nI2S BCLK/LRCK/DOUT/DIN retain existing firmware P1.12/13/14/15.\nP1.11 MCLK and P1.02/03 I2C are proposed assignments, not firmware changes.',15.24,220.98,1.2)
    text('Debug: connect reference voltage, GND, SWDIO and SWDCLK.\nRESET_N and SWO (P0.11) are optional debug signals.\nReset: momentarily connect TP5 to TP2; no fitted reset switch.\nNot hot-pluggable. Connectors are unkeyed; follow pin-1 marks.',238.76,187.96,1.15)
    text('Antenna at PCB edge: apply the manufacturer keepout to compute board,\nshield and enclosure. Header mating height and shield mechanics are\nprovisional. PCB routing, fabrication and assembly review remain.',15.24,246.38,1.2)
    # Rename library symbol roots to qualified names only in embedded copy.
    embedded=''.join(v.replace('(symbol '+Q(k), '(symbol '+Q('Compute:'+k),1) for k,v in libs.items())
    sch=f'(kicad_sch (version 20250114) (generator "compute_generator") (uuid "{ROOT}") (paper "A3") (title_block (title "ZMK AUX — nRF5340 Compute Board") (date "2026-09-05") (rev "A-draft") (comment 1 "Regulated 3.3 V from shield; 46 GPIO; native KiCad")) (lib_symbols {embedded}) '+''.join(items)+''.join(instances)+f'(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n'
    (out/'compute.kicad_sch').write_text(sch)
    (out/'design.json').write_text(json.dumps({'module_pins':PINS,'components':components,'connector_pinout':{'J1':J1,'J2':J2},'board_mm':[36,40]},indent=2)+'\n')
    with (out/'connector-pinout.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['Connector','Pin','Net'])
        for ref,nets in [('J1',J1),('J2',J2)]:w.writerows((ref,i,n) for i,n in enumerate(nets,1))
    project=json.loads((HW/'zmk-aux/zmk-aux.kicad_pro').read_text())
    project['meta']['filename']='compute.kicad_pro'
    (out/'compute.kicad_pro').write_text(json.dumps(project,indent=2)+'\n')
    build_board(out,pretty,components,footprints_only=args.schematic_only)
    print(f'Generated schematic with {len(components)} components in {out}')


def build_board(out,pretty,components,footprints_only=False):
    import pcbnew as p
    io=p.PCB_IO_KICAD_SEXPR()
    def layers(*ids):
        result=p.LSET()
        for layer in ids:result.AddLayer(layer)
        return result
    mm=p.FromMM;v=lambda x,y:p.VECTOR2I(mm(x),mm(y))
    def line(fp,x1,y1,x2,y2,layer,width=.12):
        s=p.PCB_SHAPE(fp);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(x1,y1));s.SetEnd(v(x2,y2));s.SetLayer(layer);s.SetWidth(mm(width));fp.Add(s)
    def box(fp,x1,y1,x2,y2,layer,width=.12):
        for a,b,c,d in [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]:line(fp,a,b,c,d,layer,width)
    def pad(fp,num,x,y,sx,sy,drill=0,rectangular=True):
        d=p.PAD(fp);d.SetNumber(num);d.SetPosition(v(x,y));d.SetSize(v(sx,sy))
        d.SetShape(p.PAD_SHAPE_RECT if rectangular else p.PAD_SHAPE_CIRCLE)
        if drill:d.SetAttribute(p.PAD_ATTRIB_PTH);d.SetDrillSize(v(drill,drill));d.SetLayerSet(layers(p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu,p.F_Mask,p.B_Mask))
        else:d.SetAttribute(p.PAD_ATTRIB_SMD);d.SetLayerSet(layers(p.F_Cu,p.F_Paste,p.F_Mask))
        fp.Add(d)
    def newfp(name):
        fp=p.FOOTPRINT(None);fp.SetFPID(p.LIB_ID('Compute',name));fp.SetValue(name);fp.SetAttributes(p.FP_SMD)
        fp.Reference().SetTextSize(v(.8,.8));fp.Reference().SetTextThickness(mm(.12));fp.Reference().SetPosition(v(0,-6))
        fp.Value().SetVisible(False);return fp
    fp=newfp('NORA-B106');fp.SetLibDescription('NORA-B106-00B; UBX-20027119 R13 Fig 3/10, top view. All 82 pads incl. six antenna grounds. RF keepout is on board.')
    xs={c:-5.5+i*1.1 for i,c in enumerate('ABCDEFGHJK')};xs.update(L=5.9,M=7.4)
    for num in PINS:
        col=num[0];row=int(num[1]);y=(5-row)*1.1
        if col in 'EFGJ' and row in [4,5]:y=.55 if row==4 else -.55
        pad(fp,num,xs[col],y,.6,.6)
    box(fp,-6.25,-5.2,8.05,5.2,p.F_Fab)
    # Silk follows body but is offset from edge ground pads.
    box(fp,-6.45,-5.4,8.25,5.4,p.F_CrtYd,.05)
    line(fp,-6.45,4.0,-6.45,5.4,p.F_SilkS);line(fp,-6.45,5.4,-5.3,5.4,p.F_SilkS)
    # The antenna-side pad column crosses this body outline; use Fab only.
    io.FootprintSave(str(pretty),fp)
    fp=newfp('Header_2x16_P2mm');fp.SetAttributes(p.FP_THROUGH_HOLE)
    fp.SetLibDescription('Generic 2x16 2mm male header; 0.8mm finished holes for 0.5mm square pins. Verify selected supplier drawing before release.')
    for row in range(16):
        for col in range(2):pad(fp,str(2*row+col+1),2*col,2*row,1.4,1.4,.8,2*row+col==0)
    box(fp,-1,-1,3,31,p.F_Fab);box(fp,-1.25,-1.25,3.25,31.25,p.F_CrtYd,.05)
    box(fp,-1.05,-1.05,3.05,31.05,p.F_SilkS)
    line(fp,-1.05,-1.05,0,-1.05,p.F_SilkS,.3)
    io.FootprintSave(str(pretty),fp)
    # Existing vetted passive land patterns from the project's JLC library.
    upstream=HW/'libraries/JLCPCB/footprints/JLCPCB.pretty'
    for name in ['C_0603','FC-135R_L3.2-W1.5']:
        shutil.copy2(upstream/(name+'.kicad_mod'),pretty/(name+'.kicad_mod'))
    fp=newfp('TestPoint_1.5mm');pad(fp,'1',0,0,1.5,1.5,rectangular=False)
    for d in fp.Pads():d.SetLayerSet(layers(p.F_Cu,p.F_Mask))
    box(fp,-1,-1,1,1,p.F_CrtYd,.05);io.FootprintSave(str(pretty),fp)
    fp=newfp('MountingHole_M2');fp.SetAttributes(p.FP_EXCLUDE_FROM_BOM | p.FP_EXCLUDE_FROM_POS_FILES)
    d=p.PAD(fp);d.SetNumber('');d.SetAttribute(p.PAD_ATTRIB_NPTH);d.SetShape(p.PAD_SHAPE_CIRCLE);d.SetSize(v(2.2,2.2));d.SetDrillSize(v(2.2,2.2));d.SetLayerSet(layers(p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu,p.F_Mask,p.B_Mask));fp.Add(d)
    box(fp,-2.2,-2.2,2.2,2.2,p.F_CrtYd,.05);io.FootprintSave(str(pretty),fp)
    if footprints_only:
        return
    board=p.BOARD();board.SetCopperLayerCount(4);board.GetDesignSettings().SetBoardThickness(mm(1.6))
    netobjs={}
    for name in sorted({n for c in components.values() for n in c['nets'].values() if n}):
        net=p.NETINFO_ITEM(board,name);board.Add(net);netobjs[name]=net
    # Local board origin (100,100); antenna points toward the top edge.
    positions={'U1':(18,8.05,90),'J1':(5,6,0),'J2':(33,6,0),
               'C1':(10.5,15.5,90),'C2':(10.5,12,90),'C3':(10.5,8.5,90),
               'Y1':(16,18.5,0),'C4':(12.5,19,90),'C5':(20,19,90)}
    for i in range(1,7):positions[f'TP{i}']=(10.5+(i-1)*3,30,0)
    for ref,c in components.items():
        f=io.FootprintLoad(str(pretty),c['footprint'].split(':')[1]);assert f,ref
        f.SetReference(ref);f.SetValue(c['value'])
        f.SetPath(p.KIID_PATH('/'+ROOT+'/'+c['uuid']))
        x,y,a=positions[ref];f.SetPosition(v(100+x,100+y));f.SetOrientationDegrees(a)
        board.Add(f)
        if ref in ['J1','J2']:f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
        for d in f.Pads():
            net=c['nets'].get(d.GetNumber())
            if net:d.SetNet(netobjs[net])
        f.Reference().SetVisible(True);f.Reference().SetTextSize(v(.8,.8));f.Reference().SetTextThickness(mm(.12))
        rx,ry=x,y+2.5
        if ref.startswith('TP'):ry=y-2
        elif ref in ['J1','J2']:rx=x-1;ry=3
        elif ref=='U1':rx=18;ry=15.5
        elif ref in ['C1','C2','C3']:rx=x-2;ry=y
        f.Reference().SetPosition(v(100+rx,100+ry));f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
    for i,(x,y) in enumerate([(8,22),(28,22),(18,36)],1):
        f=io.FootprintLoad(str(pretty),'MountingHole_M2');f.SetReference('H'+str(i));f.SetPosition(v(100+x,100+y));f.Reference().SetVisible(False);board.Add(f)
    for x1,y1,x2,y2 in [(0,0,36,0),(36,0,36,40),(36,40,0,40),(0,40,0,0)]:
        s=p.PCB_SHAPE();s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(100+x1,100+y1));s.SetEnd(v(100+x2,100+y2));s.SetLayer(p.Edge_Cuts);s.SetWidth(mm(.05));board.Add(s)
    # Manufacturer RF keepout: Figure 11, transformed with module rotation.
    poly=[(4.7,-4.1),(7.1,-4.1),(7.1,-3),(8.05,-3),(8.05,3),(7.1,3),(7.1,4.1),(4.7,4.1)]
    z=p.ZONE(board);z.SetIsRuleArea(True);z.SetLayerSet(p.LSET.AllCuMask());z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowPads(True);z.SetDoNotAllowFootprints(False);z.SetZoneName('NORA-B106 antenna RF keepout - all copper layers')
    outline=z.Outline();outline.NewOutline()
    for x,y in poly:outline.Append(mm(118+y),mm(108.05-x))
    board.Add(z)
    # Ground pours are defined for review; fill after routing and verify RF void.
    for layer in [p.F_Cu,p.In1_Cu,p.B_Cu]:
        z=p.ZONE(board);z.SetLayer(layer);z.SetNet(netobjs['GND']);z.SetLocalClearance(mm(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetThermalReliefGap(mm(.25));z.SetThermalReliefSpokeWidth(mm(.25));z.SetZoneName('GND')
        o=z.Outline();o.NewOutline()
        for x,y in [(100.25,100.25),(135.75,100.25),(135.75,139.75),(100.25,139.75)]:o.Append(mm(x),mm(y))
        board.Add(z)
    def pcbtext(txt,x,y,size=.8,layer=p.F_SilkS):
        t=p.PCB_TEXT(board);t.SetText(txt);t.SetPosition(v(100+x,100+y));t.SetTextSize(v(size,size));t.SetTextThickness(mm(.12));t.SetLayer(layer);board.Add(t)
    pcbtext('ZMK AUX / COMPUTE A',18,25,1)
    pcbtext('NORA-B106  |  3V3',18,26.5)
    pcbtext('3V3 GND DIO CLK RST SWO',18,32,.8)
    pcbtext('DRAFT - UNROUTED',18,38,.8)
    pcbtext('ANTENNA CLEARANCE',18,5,.7,p.Dwgs_User)
    pcbtext('Header posts face shield / BOTTOM',18,34,.65,p.Dwgs_User)
    board.BuildConnectivity();p.SaveBoard(str(out/'compute.kicad_pcb'),board)
    project=json.loads((HW/'zmk-aux/zmk-aux.kicad_pro').read_text())
    project['meta']['filename']='compute.kicad_pro'
    project['board']['design_settings']['rules']['min_copper_edge_clearance']=.25
    project['net_settings']={'classes':[{'name':'Default','clearance':.15,'track_width':.2,'via_diameter':.6,'via_drill':.3,'microvia_diameter':.3,'microvia_drill':.1,'diff_pair_width':.2,'diff_pair_gap':.15,'diff_pair_via_gap':.25,'pcb_color':'rgba(0, 0, 0, 0)','schematic_color':'rgba(0, 0, 0, 0)','wire_width':6,'bus_width':12,'line_style':0}],'meta':{'version':4},'net_colors':None,'netclass_assignments':None,'netclass_patterns':[]}
    (out/'compute.kicad_pro').write_text(json.dumps(project,indent=2)+'\n')
    print(f'Generated {len(components)} components, 82 module pads, 64 shield contacts in {out}')


if __name__=='__main__':main()
