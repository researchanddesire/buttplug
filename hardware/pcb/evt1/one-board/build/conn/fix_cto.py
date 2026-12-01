import re, uuid, sys
src, dst, layer = sys.argv[1], sys.argv[2], sys.argv[3]
t=open(src).read()
for u in ('06013e58-c508-4eed-ba86-bed4cafd62ca','133f89b2-7eb7-4e27-aa3d-1ec4947c9ec6','3bca2a30-3fcd-47ec-a382-cff4f5460c0f','950efa17-8ebb-4ee9-85a3-31fcdfbd69c1','a713b727-9d9a-4331-9925-f0a4f2b34e0a'):
    i=t.find(f'(uuid "{u}")'); s=t.rfind('\t(segment\n',0,i); e=t.find('\n\t)\n',i)+4; assert s>0; t=t[:s]+t[e:]
seg=lambda a,b,w,l,n: f'\t(segment\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n\t\t(width {w})\n\t\t(layer "{l}")\n\t\t(net "{n}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
add=seg((110.3553,93.3901),(109.9,94.3),0.15,layer,'CHARGE_TEMP_OK')+seg((109.9,94.3),(114.9,96.1),0.15,layer,'CHARGE_TEMP_OK')
for a,b in (((113.362,92.4),(113.4,93.9)),((113.4,93.9),(113,94.3)),((113,94.3),(113,95.6))):
    add+=seg(a,b,0.25,'B.Cu','GND')
i=t.find('\t(segment\n'); t=t[:i]+add+t[i:]
open(dst,'w').write(t)
t=open(dst).read()
vias=''
for x,y in ((115.9,95.1),(111.0,93.85)):
    vias+=f'\t(via\n\t\t(at {x} {y})\n\t\t(size 0.45)\n\t\t(drill 0.2)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
i=t.find('\t(via\n'); t=t[:i]+vias+t[i:]
open(dst,'w').write(t)
