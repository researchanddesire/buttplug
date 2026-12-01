import re,sys,subprocess
src,out,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7])
s=open(src).read()
s=re.sub(r'width="[^"]+" height="[^"]+" viewBox="[^"]+"',f'width="{x1-x0}mm" height="{y1-y0}mm" viewBox="{x0} {y0} {x1-x0} {y1-y0}"',s,count=1)
open(out+'.svg','w').write(s); subprocess.run(['rsvg-convert','-w',str(int((x1-x0)*120)),out+'.svg','-o',out+'.png'],check=True)
