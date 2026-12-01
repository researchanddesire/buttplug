"""Add/replace (model ...) entries on footprints of compass-one-board.kicad_pcb. Usage: add_models.py <pcb> [--write]"""
import re, sys
SEL = '${KIPRJMOD}/../single-flange-routing/Selected.3dshapes/'
LOC = '${KIPRJMOD}/3dmodels/'
MAP = {
 'EVT1:C_0402_1005Metric': SEL+'C_0402_1005Metric.step',
 'PrototypeR0:C_0402_1005Metric': SEL+'C_0402_1005Metric.step',
 'EVT1:R_0402_1005Metric': SEL+'R_0402_1005Metric.step',
 'PrototypeR0:R_0402_1005Metric': SEL+'R_0402_1005Metric.step',
 'PrototypeR0:Murata_GRM18_0603_Reflow': SEL+'C_0603_1608Metric.step',
 'PrototypeR0:TDK_C1608_0603_Reflow': SEL+'C_0603_1608Metric.step',
 'PrototypeR0:Murata_GRM21_0805_Reflow': SEL+'C_0805_2012Metric.step',
 'PrototypeR0:Murata_GRM31_1206_Reflow': LOC+'C_1206_3216Metric.step',
 'PrototypeR0:Murata_GRM32_1210_Reflow': LOC+'C_1210_3225Metric.step',
 'PrototypeR0:Vishay_TNPW0603_IEC_Reflow': SEL+'R_0603_1608Metric.step',
 'PrototypeR0:SOT-23': LOC+'SOT-23.step',
 'PrototypeR0:SOT-23-6': SEL+'SOT-23-6.step',
 'PrototypeR0:TSOT-23-6': LOC+'TSOT-23-6.step',
 'EVT1:VSSOP-10_3x3mm_P0.5mm': LOC+'MSOP-10_3x3mm_P0.5mm.step',
 'PrototypeR0:WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm': LOC+'WSON-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm.step',
 'PrototypeR0:TI_RGT0016C_3x3mm_BQ24074_EP1.68mm': LOC+'QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm.step',
 'PrototypeR0:TI_RNM0015A_2.5x3mm_TPS63070': LOC+'TPS63070_RNM0015A_2.5x3mm.step',
 'PrototypeR0:L_Coilcraft_XxL4020': LOC+'L_Coilcraft_XAL4020-XXX.step',
 'PrototypeR0:JST_SH_SM02B-SRSS-TB_1x02-1MP_P1.00mm_Horizontal': LOC+'JST_SH_SM02B-SRSS-TB_1x02-1MP_P1.00mm_Horizontal.step',
 'EVT1:JST_SH_BM02B-SRSS-TB_1x02-1MP_P1.00mm_Vertical': LOC+'JST_SH_BM02B-SRSS-TB_1x02-1MP_P1.00mm_Vertical.step',
}
BLOCK = ('\t\t(model "{p}"\n\t\t\t(offset\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t\t(scale\n\t\t\t\t(xyz 1 1 1)\n\t\t\t)\n'
         '\t\t\t(rotate\n\t\t\t\t(xyz 0 0 0)\n\t\t\t)\n\t\t)\n')
path = sys.argv[1]; write = '--write' in sys.argv
s = open(path).read()
out = []; pos = 0; added = []; replaced = []; skipped = []
for m in re.finditer(r'\n\t\(footprint "([^"]+)"', s):
    start = m.start() + 1
    # match parens from start
    depth = 0; i = start; instr = False
    while True:
        c = s[i]
        if c == '"' and s[i-1] != '\\': instr = not instr
        elif not instr:
            if c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: break
        i += 1
    end = i + 1  # index after closing paren
    fp = s[start:end]
    name = m.group(1)
    ref = re.search(r'\(property "Reference" "([^"]+)"', fp).group(1)
    new = fp
    if name in MAP:
        mm = re.search(r'\(model "([^"]+)"', fp)
        if mm and mm.group(1).startswith('${KICAD6_3DMODEL_DIR}'):
            new = fp[:mm.start(1)] + MAP[name] + fp[mm.end(1):]; replaced.append(ref)
        elif mm:
            skipped.append((ref, 'has ' + mm.group(1).split('/')[-1]))
        else:
            # insert before final ')' : fp ends with '\n\t)'
            assert fp.endswith('\n\t)'), ref
            new = fp[:-2] + BLOCK.format(p=MAP[name]) + '\t)'; added.append(ref)
    else:
        if '(model ' not in fp: skipped.append((ref, 'no mapping'))
    out.append(s[pos:start]); out.append(new); pos = end
out.append(s[pos:])
res = ''.join(out)
print('replaced', len(replaced), replaced); print('added', len(added), added); print('skipped', skipped)
if write:
    open(path, 'w').write(res); print('WROTE', path)
