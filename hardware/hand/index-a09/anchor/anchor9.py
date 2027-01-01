"""Replacement insert for A08 representative finger. No writes outside this directory."""
from pathlib import Path
import os,sys,csv,json
sys.dont_write_bytecode=True
out9=Path(__file__).resolve().parent
base=out9.parents[1]/'A08'
sys.path[:0]=[str(base),str(base.parent/'r27deps')]
_prior9=Path.cwd();os.chdir(base)
from body8 import *
os.chdir(_prior9)
def load9():
 data=np.load(out9/'anchor9.npz');res={}
 for n,k,g,r,d,st in json.loads((out9/'anchor9.json').read_text()):
  t=tm.Trimesh(data[n+'_v'],data[n+'_f'],process=False)
  assert t.is_volume,n
  res[n]=(solid(t),k,g,tuple(d),st)
 return res
def save9(n,cols,rows):
 with open(out9/(n+'.csv'),'w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def start():
 ck,gr,b,rows=assembly8(True,True)
 os.chdir(out9)
 return ck,gr,b
def check():
 ck,g,b=start()
 print([(n,np.round(ck.bs[n].flatten(),3).tolist(),g[n])for n in core8(ck)if ck.bs[n][1,0]>=68.5])
 print([(n,np.round(t.bounding_box(),3).tolist(),v)for n,(t,k,v,*_)in b.items() if t.bounding_box()[3]>=68.5])
 m=ck.t['ARM5_drive'];print('ARM',m.volume,len(m.faces))
 for i in np.argsort(-m.area_faces)[:25]:print(m.area_faces[i].round(3),m.triangles[i].round(3).tolist(),m.face_normals[i].round(3))
 for z in [-1.24,1.24]:
  p=patch(m,2,z);print('patch',z,p.area,str(p)[:450])
def signedbox(x,X,y,Y,z,Z,s):
 return rect(x,X,y,Y,*sorted((s*z,s*Z)))
def changes(b,s,clear=.08,t=.07,lift=0.,rib=.58):
 # Clear through the socket where the A08 end reproduces the exact outline of the arm.
 # End-stop plane at |z|=1.24, retained gap to the stepped-down section at |z|=1.12.
 # Form continuous side rib, plus two load-spreading shoulders onto the outer (-Y) wall.
 tag='neg' if s<0 else 'pos'
 old=b['piece4_'+tag][0]+b['bondTip_'+tag][0]
 bridge=signedbox(69.12,73.55,-7.86,-6.32,1.24+lift,1.24+lift+rib,s)+signedbox(73.55,74.51,-7.37,-6.32,1.24+lift,1.24+lift+rib,s)
 for x,X in [(69.12,70.06),(73.83,74.51)]:
  bridge+=signedbox(x,X,(-7.86 if x<73. else -7.37),-6.32,1.24+lift,2.32+lift,s)
 # Suppress any incursion into outer wall or emerging skin.
 assert abs((bridge-max(solid(S[4]).decompose(),key=lambda x:x.volume())).volume()) < 1.e-7
 z0=1.24+lift
 cut=rect(68.98,75.99+clear,-7.04-clear,-6.28+clear,-z0,z0)
 pocket=signedbox(70.06,73.83,-7.10,-6.36,1.18,1.24+t,s)
 glue=signedbox(70.16,73.73,-6.98,-6.48,1.24,1.24+t,s)
 return ((old+bridge)-cut)-pocket,glue
def propose(ck,g,b,**kw):
 updates={}
 for s in [-1,1]:
  tag='neg' if s<0 else 'pos'
  for prefix,m in zip(['piece4_','bondTip_'],changes(b,s,**kw)):
   n=prefix+tag
   updates[n]=(m,*b[n][1:])
 return updates
def quick(ck,g,b,u):
 arm=ck.mesh('ARM5_drive')
 names=list(u)
 for n,(m,k,j,d,st) in u.items():
  z=d[2];v=np.array([0,0,.001*z])
  print(n,'lumps',stats(m),'solid',asmesh(m).is_volume,'deviation',solid(asmesh(m)).volume()-m.volume(),'mean', (m^arm.translate(v)).volume()/.001,'planar',patch(asmesh(m),2,z*1.24).intersection(patch(ck.t['ARM5_drive'],2,z*1.24)).area)
  print('touch other',[(name,(m^k0).volume())for name,k0 in [*[(k,ck.mesh(k)) for k in core8(ck) if ck.bs[k][1,0]>68], *[(k,ms[0])for k,ms in {**b,**u}.items() if k!=n and ms[0].bounding_box()[3]>68]] if abs((m^k0).volume())>1e-7])
 for s in [-1,1]:
  tag='neg'if s<0 else 'pos'
  m=u['piece4_'+tag][0];p=u['bondTip_'+tag][0]
  old=b['piece4_'+tag][0]+b['bondTip_'+tag][0]
  print('extra',stats((m+p)-old),'removed',stats(old-(m+p)),'adh projected',(m^p.translate([0,0,s*.001])).volume()*1000)
def pack(updates):
 data={};desc=[]
 for n,(m,k,g,d,st) in updates.items():
  t=asmesh(m)
  assert t.is_volume and abs(m.volume()-solid(t).volume())<1e-7
  assert len([x for x in stats(m)if x>1e-7])==1
  data[n+'_v']=np.array(t.vertices);data[n+'_f']=np.array(t.faces);desc.append([n,k,g,'fixed',list(d),st])
 np.savez_compressed(out9/'anchor9.npz',**data)
 (out9/'anchor9.json').write_text(json.dumps(desc,indent=1))



if __name__=='__main__':
 ck,g,b=start();u=propose(ck,g,b)
 if '--verify' in sys.argv:
  cached=load9()
  for n,w in u.items():
   delta=abs((w[0]-cached[n][0]).volume())+abs((cached[n][0]-w[0]).volume())
   print(n,'abs symmetric difference',delta)
   assert delta<1.e-7
 else:pack(u)
