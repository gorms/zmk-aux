#!/usr/bin/env python3
"""Create an integrated four-layer PCB floorplan without overwriting a board.

Unapproved external footprints are visibly marked mechanical placeholders.
This script does not claim to produce a routed or fabrication-ready board.
"""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
import re
from kicad_sexpr import expressions

PROJECT=Path(__file__).resolve().parents[1]
HW=PROJECT.parent
MM=p.FromMM
V=lambda x,y:p.VECTOR2I(MM(x),MM(y))

def through_layers():
    layers=p.LSET.AllCuMask();layers.AddLayer(p.F_Mask);layers.AddLayer(p.B_Mask)
    return layers


def text(board,value,x,y,size=1,layer=p.Dwgs_User):
    t=p.PCB_TEXT(board);t.SetText(value);t.SetPosition(V(x,y));t.SetTextSize(V(size,size));t.SetTextThickness(MM(.15));t.SetLayer(layer);board.Add(t)


def line(parent,a,b,layer=p.Dwgs_User,width=.15):
    s=p.PCB_SHAPE(parent);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*b));s.SetLayer(layer);s.SetWidth(MM(width));parent.Add(s)


def box(parent,x1,y1,x2,y2,layer=p.Dwgs_User):
    for a,b in [((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))]:line(parent,a,b,layer)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--netlist',type=Path,required=True);args=ap.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    assert not (out/'keyboard75.kicad_pcb').exists(), 'Refusing to overwrite PCB'
    d=json.loads((PROJECT/'design.json').read_text());xml=ET.parse(args.netlist).getroot()
    paths={}
    unit_one = set()
    for sheet in PROJECT.glob('*.kicad_sch'):
        for item in expressions(sheet.read_text()):
            if item.startswith('(symbol ') and '(unit 1)' in item:
                match = re.search(r'\(uuid "([^"]+)"\)', item)
                if match:
                    unit_one.add(match[1])
    for c in xml.findall('./components/comp'):
        candidates = set(c.findtext('tstamps').split()) & unit_one
        assert len(candidates) == 1, (c.attrib['ref'], candidates)
        paths[c.attrib['ref']]=c.find('sheetpath').attrib['tstamps']+candidates.pop()
    board=p.BOARD();board.SetCopperLayerCount(4);board.GetDesignSettings().SetBoardThickness(MM(1.6))
    nets={}
    for name in sorted({n for c in d['components'].values() for n in c['nets'].values() if n}):
        net=p.NETINFO_ITEM(board,name);board.Add(net);nets[name]=net
    # Main key field has a 6 mm border. The top-right bay alone extends upward.
    width,height=316.8,170.3
    boundary=[(0,44),(254.8,44),(254.8,0),(width,0),(width,height),(0,height)]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):line(board,a,b,p.Edge_Cuts,.05)
    compute=(267.8,0)
    io=p.PCB_IO_KICAD_SEXPR()
    library={'PCM_JLCPCB':HW/'libraries/JLCPCB/footprints/JLCPCB.pretty','Compute':PROJECT/'Compute.pretty'}
    positions={'J3':(270,5,0,False),'J4':(261,8,0,False),
        'U1':(270,13,0,True),'F1':(278,15,90,True),'U2':(285,28,0,True),
        'R1':(265,13,0,True),'R2':(265,16,0,True),'C1':(274,13,0,True),
        'C2':(286,18,90,True),'C3':(289,24,90,True),'C4':(289,28,90,True),'SW85':(265,40,0,False),
        'U3':(259,25,0,True),'U4':(269,28,0,True),'R3':(259,29,90,True),
        'C5':(258,21,0,True),'C6':(259,32,0,True),'C7':(268,22,0,True),'C8':(271,22,0,True),
        'C9':(274,30,90,True),'C10':(274,26,90,True),'C11':(264,30,90,True),'C12':(264,26,90,True),
        'R4':(276,23,90,True),'R5':(278,23,90,True),'R6':(276,20,90,True),'R7':(274,34,0,True),
        'R8':(264,35,90,True),'R9':(267,35,90,True),'C13':(258,35,0,True),'C14':(261,35,0,True),
        'U5':(285.8,8.05,90,False),'C15':(278.3,15.5,90,False),'C16':(278.3,12,90,False),
        'C17':(278.3,8.5,90,False),'Y1':(283.8,18.5,0,False),'C18':(280.3,19,90,False),
        'C19':(287.8,19,90,False)}
    for i in range(1,7):positions[f'TP{i}']=(278.3+(i-1)*3,30,0,False)
    key_by_ref={k['reference']:k for k in d['keys']}
    for k in d['keys']:
        x,y=6+k['x_mm'],50+k['y_mm']
        positions[k['reference']]=(x,y,0,False)
        positions[k['diode']]=(x+7.5,y+5.5,90,True)
        box(board,6+k['x_u']*19.05+.5,50+k['y_u']*19.05+.5,6+(k['x_u']+k['width_u'])*19.05-.5,50+(k['y_u']+1)*19.05-.5)
        text(board,k['legend'],x,y-2,1.1)
        text(board,k['reference'],x,y+2,.8)
        if k['stabilizer_u']:
            # Alignment markers only, not an invented stabilizer drill pattern.
            spacing=100 if k['stabilizer_u']==6.25 else 23.8
            for xx in [x-spacing/2,x+spacing/2]:box(board,xx-3,y-7,xx+3,y+7)
    missing=[]
    for ref,c in d['components'].items():
        if ref.startswith('#'):continue
        fpname=c['footprint']
        if fpname:
            lib,name=fpname.split(':');f=io.FootprintLoad(str(library[lib]),name)
            assert f,fpname
        else:
            missing.append(ref)
            f=p.FOOTPRINT(None);f.SetAttributes(p.FP_EXCLUDE_FROM_POS_FILES)
            f.SetLibDescription('MECHANICAL PLACEHOLDER - NO COPPER PADS - footprint approval pending')
            if ref in key_by_ref:box(f,-7,-7,7,7)
            else:box(f,-4.1,-9,4.1,9)
        f.SetReference(ref);f.SetValue(c['value']);f.SetPath(p.KIID_PATH(paths[ref]))
        board.Add(f)
        x,y,angle,back=positions[ref]
        f.SetPosition(V(x,y));f.SetOrientationDegrees(angle)
        if back:f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
        for pad in f.Pads():
            net=c['nets'].get(pad.GetNumber())
            if net:pad.SetNet(nets[net])
        f.Value().SetVisible(False)
        f.Reference().SetVisible(False)  # Labels live on drawing layer until final placement.
        f.SetLocked(ref in key_by_ref or ref=='U5')
    # Perimeter fixing points; daughterboard mounting hardware is eliminated.
    holes=[(3,47,2.2),(157,47,2.2),(313.8,47,2.2),(3,167.3,2.2),(157,167.3,2.2),(313.8,167.3,2.2)]
    for i,(x,y,diam) in enumerate(holes,1):
        f=p.FOOTPRINT(board);f.SetReference('H'+str(i));f.SetAttributes(p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
        pad=p.PAD(f);pad.SetNumber('');pad.SetAttribute(p.PAD_ATTRIB_NPTH);pad.SetShape(p.PAD_SHAPE_CIRCLE);pad.SetSize(V(diam,diam));pad.SetDrillSize(V(diam,diam));pad.SetLayerSet(through_layers());f.Add(pad)
        board.Add(f);f.SetPosition(V(x,y));f.Reference().SetVisible(False);f.Value().SetVisible(False)
    # Match the compute board's antenna keepout at the assembly origin.
    poly=[(4.7,-4.1),(7.1,-4.1),(7.1,-3),(8.05,-3),(8.05,3),(7.1,3),(7.1,4.1),(4.7,4.1)]
    zone=p.ZONE(board);zone.SetIsRuleArea(True);zone.SetLayerSet(p.LSET.AllCuMask());zone.SetDoNotAllowTracks(True);zone.SetDoNotAllowVias(True);zone.SetDoNotAllowZoneFills(True);zone.SetDoNotAllowPads(True);zone.SetZoneName('NORA antenna keepout - all four copper layers')
    o=zone.Outline();o.NewOutline()
    for x,y in poly:o.Append(MM(compute[0]+18+y),MM(8.05-x))
    board.Add(zone)
    box(board,275.8,0,295.8,13,p.Cmts_User)
    text(board,'ANTENNA - NO METAL / CASE CLEARANCE',285.8,-3,.9)
    # Both component sides have an adjacent ground reference. Fill after routing.
    for layer in [p.In1_Cu,p.In2_Cu]:
        fill=p.ZONE(board);fill.SetLayer(layer);fill.SetNet(nets['GND']);fill.SetZoneName('GND reference plane')
        outline=fill.Outline();outline.NewOutline()
        for x,y in boundary:outline.Append(MM(x),MM(y))
        board.Add(fill)
    text(board,'INTEGRATED FOUR-LAYER FLOORPLAN - UNROUTED',130,46,1.1)
    text(board,'85 FOOTPRINTS PENDING APPROVED SOURCES - NOT FOR FABRICATION',160,168,1)
    board.BuildConnectivity();p.SaveBoard(str(out/'keyboard75.kicad_pcb'),board)
    config=json.loads((PROJECT/'keyboard75.kicad_pro').read_text())
    rules=config['board']['design_settings']['rules'];rules['min_copper_edge_clearance']=.25
    config['net_settings']={'classes':[{'name':'Default','clearance':.2,'track_width':.25,'via_diameter':.6,'via_drill':.3,'microvia_diameter':.3,'microvia_drill':.1,'diff_pair_width':.3,'diff_pair_gap':.15,'diff_pair_via_gap':.25,'pcb_color':'rgba(0,0,0,0)','schematic_color':'rgba(0,0,0,0)','wire_width':6,'bus_width':12,'line_style':0}],'meta':{'version':4},'net_colors':None,'netclass_assignments':None,'netclass_patterns':[]}
    config['meta']['filename']='keyboard75.kicad_pro'
    (out/'keyboard75.kicad_pro').write_text(json.dumps(config,indent=2)+'\n')
    (out/'floorplan.json').write_text(json.dumps({'layers':4,'board_thickness_mm':1.6,'outline_mm':boundary,'compute_origin_mm':compute,'positions':positions,'missing_footprints':missing,'routing_complete':False},indent=2)+'\n')
    print(f'Placed {len(positions)} components; {len(missing)} mechanical placeholders; 4 copper layers. No routing performed.')


if __name__=='__main__':main()
