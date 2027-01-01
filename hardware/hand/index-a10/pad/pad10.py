"""A09-compatible terminal parts. t and w in mm. All coordinates in the original hand frame."""
from pathlib import Path
import csv,os,sys,json
sys.dont_write_bytecode=True
P10=Path(__file__).resolve().parent;P9=P10.parents[1]/'A09'
sys.path[:0]=[str(P9),str(P9.parent/'r27deps')]
_cwd10=Path.cwd()
from full9 import *
from anchor9 import signedbox
os.chdir(_cwd10)
EPS=1.e-7
def save10(name,cols,rows):
 with open(P10/(name+'.csv'),'w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def base10():
 old=Path.cwd()
 try:a,_=init();return a
 finally:os.chdir(old)
def load10():
 data=np.load(P10/'pad10.npz');res={}
 for n,k,g,r,d,st in json.loads((P10/'pad10.json').read_text()):
  t=tm.Trimesh(data[n+'_v'],data[n+'_f'],process=False)
  assert t.is_volume,n
  res[n]=(solid(t),k,g,tuple(d),st)
 return res
def design(a,t=.10,w=.14,scale=1.):
 updates={}
 for sg,name in [(-1,'neg'),(1,'pos')]:
  shell='piece4_'+name;bond='bondTip_'+name
  # A09's previous glue recess is refilled in this derivative. Recut uniform controlled shoulder planes.
  m=a.shape[shell]+signedbox(70.06,73.83,-7.10,-6.36,1.24,1.36,sg)
  if w:
   # Outer Y cheek, kept inside the unscaled envelope and tied to the existing rib.
   m+=signedbox(69.12,74.54,-7.37,-7.05,.035,1.60,sg)
  pocket=rect(69.06,76.07,-7.04-max(w,.08),-6.20,-1.24-t,1.24+t)
  m=m-pocket
  # Nominal settled material, not rigid shims. Film has separate application regions per half.
  coat=[signedbox(69.24,74.56,-6.96,-6.50,1.24,1.24+t,sg),signedbox(75.30,75.89,-6.76,-6.36,1.24,1.24+t,sg)]
  if w:coat.append(signedbox(69.26,74.40,-7.04-w,-7.04,.16,1.08,sg))
  film=combine8(coat)
  updates[shell]=(m,*a.parts[shell][1:]);updates[bond]=(film,*a.parts[bond][1:])
 return updates
def pack10(b):
 data={};desc=[]
 for n,(m,k,g,d,st) in b.items():
  t=asmesh(m);assert t.is_volume and abs(m.volume()-solid(t).volume())<EPS,n
  if k=='skin':assert len([v for v in stats(m)if v>EPS])==1
  data[n+'_v']=np.array(t.vertices);data[n+'_f']=np.array(t.faces);desc.append([n,k,g,'fixed',list(d),st])
 np.savez_compressed(P10/'pad10.npz',**data)
 (P10/'pad10.json').write_text(json.dumps(desc,indent=1))
def tryout():
 a=base10()
 E=max(solid(S[4]).decompose(),key=lambda x:x.volume())
 for w in [0,.14]:
  b=design(a,.10,w)
  for n,(m,k,g,d,st) in b.items():
   z=d[2]
   print(n,stats(m),'dif',m.volume()-a.shape[n].volume(),'outside',(m-E).volume(),'vld',asmesh(m).is_volume)
   if k=='adh':
    y=b[n.replace('bondTip_','piece4_')][0];x=a.shape['ARM5_drive']
    print('contact',[(np.array(t).tolist(),round((m.translate(t)^x).volume()*1000,6),round((m.translate(t)^y).volume()*1000,6))for t in [[0,0,z*.001],[0,0,-z*.001],[0,-.001,0],[0,.001,0]]])
   for p in a.ints+a.added:
    if p==n or near(np.array(m.bounding_box()).reshape(2,3),a.bb[p])<=1e-7:continue
    o=b[p][0]if p in b else a.shape[p];v=(m^o).volume()
    if abs(v)>EPS:print('bad',p,v)
T10=.16
W10=.14
if __name__=='__main__':
 a=base10()
 geo=design(a,T10,W10)
 for n,(v,k,j,d,st)in geo.items():print(n,stats(v),v.volume()-a.shape[n].volume(),flush=True)
 pack10(geo)
