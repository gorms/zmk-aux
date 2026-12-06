#!/usr/bin/env python3
"""Create an integrated two-layer PCB floorplan without overwriting a board.

Load project-local footprints and place the keyboard mechanics and circuitry.
This script does not claim to produce a routed or fabrication-ready board.
"""
import argparse
import json
from pathlib import Path
from shutil import copyfile
import xml.etree.ElementTree as ET
import pcbnew as p
import re
from kicad_sexpr import expressions

PROJECT=Path(__file__).resolve().parents[1]
HW=PROJECT.parent
MM=p.FromMM
V=lambda x,y:p.VECTOR2I(MM(x),MM(y))

def through_layers():
    layers=p.LSET(p.LSET.AllCuMask());layers.AddLayer(p.F_Mask);layers.AddLayer(p.B_Mask)
    return layers


def text(board,value,x,y,size=1,layer=p.Dwgs_User):
    t=p.PCB_TEXT(board);t.SetText(value);t.SetPosition(V(x,y));t.SetTextSize(V(size,size));t.SetTextThickness(MM(.15));t.SetLayer(layer);board.Add(t)


def line(parent,a,b,layer=p.Dwgs_User,width=.15):
    s=p.PCB_SHAPE(parent);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*b));s.SetLayer(layer);s.SetWidth(MM(width));parent.Add(s)


def box(parent,x1,y1,x2,y2,layer=p.Dwgs_User):
    for a,b in [((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))]:line(parent,a,b,layer)


def sync_schematic(board, xml):
    """Apply the exported identities, fields and pad nets to placed footprints."""
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for comp in xml.findall('./components/comp'):
        fp = footprints[comp.attrib['ref']]
        library_id = comp.findtext('footprint')
        if library_id:
            fp.SetFPIDAsString(library_id)
        for entry in comp.findall('./fields/field'):
            name = entry.attrib['name']
            if name == 'Footprint':
                continue
            field = fp.GetField(name) if fp.HasField(name) else None
            if field is None:
                if not entry.text:
                    continue
                field = p.PCB_FIELD(fp, p.FIELD_T_USER, name)
                field.SetPosition(fp.GetPosition())
                field.SetLayer(fp.Reference().GetLayer())
                field.SetVisible(False)
                field.SetText(entry.text)
                fp.Add(field)
            else:
                field.SetText(entry.text or '')

    for net in xml.findall('./nets/net'):
        name = net.attrib['name']
        if name.startswith('unconnected-'):
            name = name.replace('/', '{slash}')
        info = board.FindNet(name)
        if info is None:
            info = p.NETINFO_ITEM(board, name)
            board.Add(info)
        for node in net.findall('node'):
            fp = footprints.get(node.attrib['ref'])
            if fp is not None:
                for pad in fp.Pads():
                    if pad.GetNumber() == node.attrib['pin']:
                        pad.SetNet(info)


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
    board=p.BOARD();board.SetCopperLayerCount(2);board.GetDesignSettings().SetBoardThickness(MM(1.6))
    # Six-millimeter key-field border around the rectangular base board.
    width,height=316.8,126.3
    boundary=[(0,0),(width,0),(width,height),(0,height)]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):line(board,a,b,p.Edge_Cuts,.05)
    compute=(158.4,8.05)
    io=p.PCB_IO_KICAD_SEXPR()
    library={'PCM_JLCPCB':HW/'libraries/JLCPCB/footprints/JLCPCB.pretty','Compute':PROJECT/'Compute.pretty','Keyboard':PROJECT/'Keyboard.pretty'}
    positions={'J3':(82.2,4,180,True),'J4':(1.7,77.5,-90,True),
        'U1':(94,4,0,True),'F1':(100,4,90,True),'U2':(110,4,0,True),
        'R1':(73,3,0,True),'R2':(73,6,0,True),'C1':(89,4,90,True),
        'C2':(104,4,90,True),'C3':(115,4,90,True),'C4':(119,4,90,True),'SW85':(205,122,0,True),
        'U3':(100,120,0,True),'U4':(110,111,0,True),'R3':(100,116,90,True),
        'C5':(96,120,90,True),'C6':(104,120,90,True),'C7':(115,109.4,-90,True),'C8':(116.9,111.5,90,True),
        'C9':(105,109.4,90,True),'C10':(113.2,106,0,True),'C11':(115,114.8,90,True),'C12':(107,106,0,True),
        'R4':(151.3,5.2,0,True),'R5':(151.3,3.5,0,True),'R6':(151.3,6.9,0,True),'R7':(115,118,0,True),
        'R8':(110,122,0,True),'R9':(116,122,0,True),'C13':(93,124,0,True),'C14':(99,124,0,True),
        'U5':(*compute,90,True),'C15':(165.1,12.1,90,True),'C16':(165.1,8.6,90,True),
        'C17':(165.1,5.1,90,True),'Y1':(158.95,15.65,0,True),'C18':(161.4,17.65,0,True),
        'C19':(159.1,18.35,-90,True)}
    # Battery circuitry fits in the underside strip above the function row.
    power_positions = {
        'J5': (18, 5), 'RT1': (24, 5), 'U6': (34, 4.6), 'U8': (44, 4.6),
        'U7': (57, 4.5), 'Q1': (49, 4.6), 'L1': (61, 4.6),
        'R13': (29.5, 2), 'R14': (29.5, 4), 'R15': (29.5, 6),
        'R16': (34, 1.3), 'R17': (38, 1.3), 'C20': (38, 3.4), 'C21': (38, 5.5),
        'R18': (42, 1.2), 'R19': (45.4, 1.2), 'R20': (48.8, 1.2),
        'R21': (42, 7.7), 'R22': (46, 7.7), 'C22': (50, 7.7),
        'C23': (53.4, 4.4), 'C24': (53.4, 2.1), 'C25': (56.8, 1.4),
        'C26': (60.3, 1.4), 'R23': (56.8, 7.5), 'R24': (60.3, 7.5),
    }
    for ref, (x, y) in power_positions.items():
        positions[ref] = (x, y, 0, True)
    # Pocket in the separate insulating case tray, below the socket tails.
    box(board, 30, 26, 70, 59, p.Cmts_User)
    text(board, 'CELL TRAY BELOW PCB', 50, 42.5, 1, p.Cmts_User)
    for i in range(1,7):positions[f'TP{i}']=(130+(i-1)*3,122,0,True)
    for i in range(3):
        positions[f'D{85+i}']=(313.8,58+i*7,90,True)
        positions[f'R{10+i}']=(310.8,58+i*7,90,True)
        text(board,str(i+1),313.8,60.5+i*7,.8,p.F_SilkS)
    key_by_ref={k['reference']:k for k in d['keys']}
    for k in d['keys']:
        x,y=6+k['x_mm'],6+k['y_mm']
        # Turn the two sockets flanking U5 away from its underside courtyard.
        reverse = k['reference'] in {'SW8', 'SW9'}
        positions[k['reference']]=(x,y,180 if reverse else 0,True)
        positions[k['diode']]=(x+7.5,y + (8.8 if reverse else 5.5),90,True)
        box(board,6+k['x_u']*19.05+.5,6+k['y_u']*19.05+.5,6+(k['x_u']+k['width_u'])*19.05-.5,6+(k['y_u']+1)*19.05-.5)
        text(board,k['legend'],x,y-2,1.1)
        text(board,k['reference'],x,y+2,.8)
        if k['stabilizer_u']:
            name = f"STAB_MX_{k['stabilizer_u']}u"
            stab = io.FootprintLoad(str(library['Keyboard']), name)
            stab.SetFPIDAsString(f'Keyboard:{name}')
            stab.SetReference('HST' + k['reference'][2:])
            stab.SetPosition(V(x, y))
            if k['stabilizer_u'] == 6.25:
                stab.SetOrientationDegrees(180)
            stab.SetBoardOnly(True)
            stab.SetAttributes(stab.GetAttributes() | p.FP_EXCLUDE_FROM_POS_FILES | p.FP_EXCLUDE_FROM_BOM)
            stab.Value().SetVisible(False)
            board.Add(stab)
    missing=[]
    for ref,c in d['components'].items():
        if ref.startswith('#'):continue
        fpname=c['footprint']
        lib,name=fpname.split(':')
        f=io.FootprintLoad(str(library[lib]),name)
        assert f,fpname
        f.SetReference(ref);f.SetValue(c['value']);f.SetPath(p.KIID_PATH(paths[ref]))
        board.Add(f)
        x,y,angle,back=positions[ref]
        f.SetPosition(V(x,y));f.SetOrientationDegrees(angle)
        if back:f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
        f.Value().SetVisible(False)
        f.Reference().SetVisible(False)  # Labels live on drawing layer until final placement.
        f.SetLocked(ref in key_by_ref or ref=='U5')
    # Perimeter fixing points; daughterboard mounting hardware is eliminated.
    holes=[(3,3,2.2),(136,3,2.2),(313.8,3,2.2),(3,123.3,2.2),(225,123.3,2.2),(313.8,123.3,2.2)]
    for i,(x,y,diam) in enumerate(holes,1):
        f=p.FOOTPRINT(board);f.SetReference('H'+str(i));f.SetAttributes(p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
        pad=p.PAD(f);pad.SetNumber('');pad.SetAttribute(p.PAD_ATTRIB_NPTH);pad.SetShape(p.PAD_SHAPE_CIRCLE);pad.SetSize(V(diam,diam));pad.SetDrillSize(V(diam,diam));pad.SetLayerSet(through_layers());f.Add(pad)
        board.Add(f);f.SetPosition(V(x,y));f.Reference().SetVisible(False);f.Value().SetVisible(False)
        f.SetBoardOnly(True)
    sync_schematic(board, xml)
    # The antenna is flush with the straight top edge. Reflect the local polygon for B.Cu.
    poly=[(4.7,-4.1),(7.1,-4.1),(7.1,-3),(8.05,-3),(8.05,3),(7.1,3),(7.1,4.1),(4.7,4.1)]
    zone=p.ZONE(board);zone.SetIsRuleArea(True);zone.SetLayerSet(board.GetEnabledLayers() & p.LSET.AllCuMask());zone.SetDoNotAllowTracks(True);zone.SetDoNotAllowVias(True);zone.SetDoNotAllowZoneFills(True);zone.SetDoNotAllowPads(True);zone.SetZoneName('NORA antenna keepout - both copper layers')
    o=zone.Outline();o.NewOutline()
    for x,y in poly:o.Append(MM(compute[0]-y),MM(compute[1]-x))
    board.Add(zone)
    box(board,144.3,-10,172.5,13.35,p.Cmts_User)
    text(board,'ANTENNA / NO METAL',158.4,-3,.9)
    text(board,'USB-C',82.2,-3,1.0)
    text(board,'AUX / LEFT EDGE',22,79,.8)
    # Add a ground pour to each outer layer.
    for layer in [p.F_Cu,p.B_Cu]:
        fill=p.ZONE(board);fill.SetLayer(layer);fill.SetNet(board.FindNet('GND'));fill.SetZoneName('GND pour')
        fill.SetPadConnection(p.ZONE_CONNECTION_THT_THERMAL)
        fill.SetLocalClearance(MM(.25));fill.SetMinThickness(MM(.2))
        outline=fill.Outline();outline.NewOutline()
        for x,y in boundary:outline.Append(MM(x),MM(y))
        board.Add(fill)
    text(board,'2 COPPER LAYERS',215,3,.9)
    text(board,'MECHANICAL FIT CHECK PENDING - NOT FOR FABRICATION',210,129,.7)
    board.BuildConnectivity();p.SaveBoard(str(out/'keyboard75.kicad_pcb'),board)
    # pcbnew's Python binding does not expose the layer stackup editor.
    # Carry the native project's fabrication stackup into the comparison board.
    native = (PROJECT/'keyboard75.kicad_pcb').read_text()
    setup = next(item for item in expressions(native) if item.startswith('(setup'))
    stackup = next(item for item in expressions(setup) if item.startswith('(stackup'))
    pcb = out/'keyboard75.kicad_pcb'
    pcb.write_text(pcb.read_text().replace('(setup', '(setup\n\t\t' + stackup, 1))
    config=json.loads((PROJECT/'keyboard75.kicad_pro').read_text())
    rules=config['board']['design_settings']['rules'];rules['min_copper_edge_clearance']=.25
    # Preserve the project net classes, including the USB pair geometry.
    config['meta']['filename']='keyboard75.kicad_pro'
    (out/'keyboard75.kicad_pro').write_text(json.dumps(config,indent=2)+'\n')
    copyfile(PROJECT/'keyboard75.kicad_dru', out/'keyboard75.kicad_dru')
    (out/'floorplan.json').write_text(json.dumps({'layers':2,'board_thickness_mm':1.6,'outline_mm':boundary,'key_origin_mm':[6,6],'module_center_mm':compute,'module_side':'bottom','positions':positions,'missing_footprints':missing,'routing_complete':False},indent=2)+'\n')
    print(f'Placed {len(positions)} components; {len(missing)} mechanical placeholders; 2 copper layers. No routing performed.')


if __name__=='__main__':main()
