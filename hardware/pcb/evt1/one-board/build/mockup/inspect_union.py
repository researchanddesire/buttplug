import sys, json, time
import FreeCAD as A, Part
sys.path.insert(0,'/Users/lucianchapar/Backplane/buttplug-compass/hardware/pcb/evt1/one-board/mech')
from compass_datums import *
t=time.monotonic()
def load(n):
 s=Part.Shape(); s.read(MECH+'/'+n+'.step'); return s
skin=load('FlangeSkin')
env=capped_slab2(FLANGE_X/2,FLANGE_Z/2,FLANGE_R,SHOULDER_Y,COVER_OUT_Y,FLANGE_END_R,FLANGE_SIDE_R,DOCK_END_R,DOCK_SIDE_R)
s=skin.fuse(env,0.01).fuse(load('MetalBody'),0.01).fuse(load('MotorThermistorCap'),0.01).fuse(load('CapFaceSeal'),0.01).removeSplitter()
print('UNION',s.isValid(),len(s.Solids),len(s.Shells),s.Volume,flush=True)
print('SHELLS',[(sh.Area,Part.makeSolid(sh).Volume,sh.isClosed()) for sh in s.Shells],flush=True)
for i,so in enumerate(s.Solids):
 print('SOLID',i,so.Volume,len(so.Shells),so.BoundBox,flush=True)
s.exportBrep(BUILD+'/../../build/mockup/union.brep')
print('TIME',time.monotonic()-t,flush=True)
