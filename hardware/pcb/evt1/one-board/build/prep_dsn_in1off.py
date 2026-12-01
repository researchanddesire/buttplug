"""Turn KiCad's Specctra export into the Freerouting job: no GND (pours + stitching handle it),
router clearance 175 um, 0.35 mm edge ring, In1 reserved as the ground reference, power widths."""
import re, sys
src=open(sys.argv[1]).read()
settings = """(autoroute_settings (fanout off) (autoroute on) (postroute on) (vias on)
      (via_costs 25) (plane_via_costs 4) (start_ripup_costs 100)
      (layer_rule F.Cu (active on) (preferred_direction horizontal))
      (layer_rule In1.Cu (active off) (preferred_direction vertical))
      (layer_rule In2.Cu (active on) (preferred_direction vertical))
      (layer_rule B.Cu (active on) (preferred_direction horizontal)))
    """
at=src.index("(boundary"); src=src[:at]+settings+src[at:]
# pours out of the wiring section (they would be fixed obstacles)
src=re.sub(r"\(wire \(polygon \S+ 0 [^()]*\)\(net GND\)\(type protect\)\)\s*", "", src)
# GND out of the network and classes
src=re.sub(r"\n    \(net GND\s*\(pins[^()]*\)\s*\)", "", src)
start=src.index("(class kicad_default"); end=src.index("(circuit",start); classes=src[start:end]
classes=re.sub(r"(?<!\S)GND(?!\S)","",classes)
HIGH=("PACK_P","SYS","MOTOR_3V7","MOTOR_P","MOTOR_N","REG1_L1","REG1_L2","REG2_L1","REG2_L2")
CHG=("VBUS_CHG","DOCK_5V","DOCK_FUSED")
CL={"Power":(400,HIGH),"Charge":(300,CHG),"V3P3":(300,("3V3",))}
for _,nets in CL.values():
    for n in nets:
        assert re.search(r"(?<!\S)"+n+r"(?!\S)",classes), n
        classes=re.sub(r"(?<!\S)"+n+r"(?!\S)","",classes)
src=src[:start]+classes+src[end:]
at=src.index("(wiring"); before=src[:at]; en=before.rfind(")")
allc=[f"(class {name} {' '.join(nets)} (circuit (use_via Via[0-3]_500:200_um))(rule (width {w}) (clearance 175)))" for name,(w,nets) in CL.items()]
src=before[:en]+"\n    ".join(allc)+"\n  "+src[en:]
src=re.sub(r"\(clearance 150\)", "(clearance 175)", src)
X0,Y0,X1,Y1=74000,90000,126000,110000; e=350
ring=''
for lay in ('F.Cu','In1.Cu','In2.Cu','B.Cu'):
    for (a,b,c,d) in [(X0,Y0,X1,Y0+e),(X0,Y1-e,X1,Y1),(X0,Y0,X0+e,Y1),(X1-e,Y0,X1,Y1)]:
        ring+=f'    (keepout "" (polygon {lay} 0  {a} {-b}  {c} {-b}  {c} {-d}  {a} {-d}  {a} {-b}))\n'
at=src.index('    (via "Via[0-3]_500:200_um")'); src=src[:at]+ring+src[at:]
open(sys.argv[2],'w').write(src)
print('routing dsn written; GND mentions', len(re.findall(r'(?<!\S)GND(?!\S)', src)))
