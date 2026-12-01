import Part, json
M='/Users/lucianchapar/Backplane/buttplug-compass/hardware/pcb/evt1/one-board/mech/'
parts={'MetalBody':'Turned metal body (DFM study geometry)','MotorThermistorCap':'Turned nose cap with motor pocket (DFM study geometry)','ThinRearNut':'M18x1 thin nut envelope, 24 AF x 4 (catalog part, not custom)'}
for n,label in parts.items():
    s=Part.Shape(); s.read(M+n+'.step'); b=s.BoundBox
    size=sorted([b.XLength,b.YLength,b.ZLength],reverse=True)
    fab={"kind":"cnc","name":label,"source":n+".step","qty":3,"order":False,
         "options":{"material":"stainless_304","finish":"none","tolerance":"standard"},
         "features":{"volume_cm3":round(s.Volume/1000,3),"area_cm2":round(s.Area/100,2),"size_x_mm":round(size[0],2),"size_y_mm":round(size[1],2),"size_z_mm":round(size[2],2)}}
    open(M+n+'.fab.json','w').write(json.dumps(fab,indent=2)+'\n'); print(n,fab['features'])
