from joint7 import *
from local7 import fm,obj,gap,nearby,solid,table,readmesh
import itertools
import shapely as sh
A=np.load(D.parent/'fixed.npz')
C=np.load(B/'flex/flex.npz')
pads=json.load(open(D.parent/'electronics/endpoints.json'))
Cu={};R=[]
def add(name,g,n,l,m,L,w,equ=None,h=.018):
 if not m.is_volume or m.body_count!=1:print('invalid',name,n,m.is_volume,m.body_count,flush=True)
 Cu[name+'_'+n]=(g,'cu'+l,m)
 R.append([name,g,n,l,L,w,h,(L if equ is None else equ)*1.72e-5/w/h,m.volume])
def xbar(x,y,z,xx,w,h=.018):
 return box([x,y-w/2,z-h/2],[xx,y+w/2,z+h/2])
def poly(x,path,w,h=.018):
 s=sh.LineString(path).buffer(w/2,cap_style=2,join_style=2)
 t=np.eye(4)
 t[:3,:3]=np.eye(3)[:,[1,2,0]]
 t[0,3]=x-h/2
 return tm.creation.extrude_polygon(s,h,engine='manifold').apply_transform(t)
def L(path):return np.linalg.norm(np.diff(path,axis=0),axis=1).sum()
def rails():
 for name,g,k,o in [('B0_palm',0,2,0),('B1_roof',1,3,0),('B2_in',2,3,1),('B2_out',2,4,0),('B3_out',3,4,1)]:
  p=A[name+'_v'].reshape(-1,4,3).mean(1)
  u,v=basis(k)[1:]
  z=notes(k,o)[-1]
  length=np.linalg.norm(np.diff(p,axis=0),axis=1)
  dy=np.diff(p@v)
  sec=np.sqrt(1+(dy/np.diff(p[:,0]))**2)
  factors=np.maximum(np.r_[1.,sec],np.r_[sec,1.])[:,None]
  for n,l,_,_,off,w in leads(k):
   ctr=p+off*z*u+z*(.015 if l=='P' else -.015)*v*factors
   m=mesh(ctr,u*(w/2),v*.009*factors)
   add(name,g,n,l,m,length.sum(),w,np.sum(length**2/np.diff(p[:,0])))
def center(i):
 k,o,g,name=(3,1,2,'B2_in_pad') if i==3 else (4,0,2,'B2_out_pad')if i==4 else(4,1,3,'B3_out_pad')
 E={el['net']:np.array(el['xyz']) for ref,el in pads['M'+str(i)]['pads'].items()if ref.startswith('J1.')}
 for n,l,_,_,off,w in leads(k):
  P=l=='P'
  x0=(18.35 if i==3 else 19.25 if i==4 else 48.43)
  sign=1 if i!=4 else -1
  p0=A[name[:-4]+'_v'].reshape(-1,4,3).mean(1)[-1 if i!=4 else 0]
  z=notes(k,o)[-1];u,v=basis(k)[1:]
  y0,z0=(p0+off*z*u+z*(.015 if P else -.015)*v)[1:]
  x1,y1,z1=E[n]
  if i==5:y0=4.35+(.015 if P else -.015)*np.hypot(1,1.50/1.83)
  if i!=5:
   x=x0+sign*(.046 if P else .132)
   a=.106 if k==4 and P else min(.08,w)
   def uvc(u,v):return [u,v] if i==3 else [v,u]
   path=[[y0,z0],uvc(.60-off,4.64),uvc(.60-off,4.625),uvc(y1 if i==3 else z1,4.09),[y1,z1]]
  else:
   x=x0+(.172 if P else .064)
   a=.105 if P else .061
   # k4 order rises with z
   f=(z1-y1)/2
   path=[[y0,z0],[y0-.09,z0],[y0-.39,z0-.30],[3.0-f*.76,3.0+f*.76],[1.54-f*.76,1.54+f*.76],[y1,z1]]
  d=poly(x,path,a)
  start=xbar(x0,y0,z0,x,w if k==3 else min(w,.12),.018)if k==3 else xbar(x0,y0,z0,x,.018,min(w,.12))
  # incoming pads are horizontal at M3, vertical otherwise
  finish=xbar(x,y1,z1,x1,.096,.096)
  m=combine(start,d,finish)
  add(name,g,n,l,m,L(path)+abs(x-x0)+abs(x-x1),a)
def neck():
 name='B1_elbow'
 for n,l,_,_,off,w in leads(2):
  P=l=='P'
  x0=-8.71;x1=-8.31
  a=-8.67 if P else -8.61
  b=-8.402 if P else -8.527
  d=-8.527 if P else -8.402
  z0=-.60-off;z1=7.27+(.015 if P else -.015)
  y0=-6.55+(-.015 if P else .015)
  y1=-7.126 if P else -7.082
  y2=-6.55+off
  za=6.719-off
  y3=.6+off
  first=xbar(x0,y0,z0,a,.018,w)
  second=box([a-.009,y0,z0-w/2],[a+.009,y1,z0+w/2])
  third=xbar(a,y1,z0,b,.018,w)
  fourth=poly(b,[[y1,z0],[y2,z0],[y2,.8]],w)
  # 19 traces share single cross-layer switch plane
  e=.044 if P else .036
  yc=-6.55+off*(.120/(.125 if P else .1125))
  coords=np.array([[b,y2,.7],[b,yc,2.20],[b,yc,2.4],[d,yc,2.8],[d,yc,3.0],[d,y2,4.5]])
  fifth=mesh(coords,np.column_stack((np.zeros(6),np.array([w,e,e,e,e,w])*.5,np.zeros(6))),np.array([.009,0,0]))
  sixth=poly(d,[[y2,4.42],[y2,za],[y3,za],[y3,z1]],w)
  finish=xbar(d,y3,z1,x1,w)
  m=combine(first,second,third,fourth,fifth,sixth,finish)
  tot=abs(a-x0)+abs(y1-y0)+abs(b-a)+abs(y2-y1)+abs(za-z0)+abs(y3-y2)+abs(z1-za)+abs(d-x1)+L(coords)-3.8
  add(name,1,n,l,m,tot,w,tot+2.*(w/e-1))
def palm():
 name='B0_palm_pad'
 E={el['net']:np.array(el['xyz']) for ref,el in pads['M1']['pads'].items()if ref.startswith('J1.')}
 vias={'SCLK':-1.163,'GND':-1.0375,'3V3':-.9125,'MISO':-.7875,'MOSI':-.2875}
 for n,l,_,_,off,w in list(leads(2))+[('CS1','S',0,0,0,.0675)]:
  P=l=='P'
  x=-53.371
  y=-8.75+(.015 if P else -.015);z=-.6+off
  main=xbar(-53.48,y,z,-53.28,.018,w)
  if n not in E:m=main;length=.2
  else:
   x1,y1,z1=E[n]
   end=xbar(x,y1,z1,x1,.090,.080)
   if n=='CS1':
    path=[[-7.65,-.33],[y1,z1]]
    m=combine(xbar(-53.48,-7.65,-.33,x,.095,.095),poly(x,path,.06),end)
    length=L(path)+.22
   else:
    zz=vias[n]
    turn=box([x-.021,y-.008,min(z,zz)-.010],[x+.021,y+.008,max(z,zz)+.010])
    trunk=box([x-.021,y,zz-.010],[x+.021,-8.63,zz+.010])
    path=[[-8.655,zz],[-7.95,z1],[y1,z1]]
    m=combine(main,turn,trunk,poly(x,path,.051),end)
    length=.2
  add(name,0,n,l,m,length,w)
def tab():
 for n,l,_,_,off,w in leads(2):
  if n not in ('3V3','GND','SDA','SCL'):continue
  m=box([-18.42,-3.9375,-.6+off-w*.5],[-18.12,-3.921,-.6+off+w*.5])
  add('B0_tap',0,n,l,m,.0135,.30,h=w)
def assess():
 rows=[];failed=0
 O={n:obj(fm(m))for n,(_,_,m)in Cu.items()}
 for a,b in itertools.combinations(Cu,2):
  ma=Cu[a][2];mb=Cu[b][2]
  if nearby(ma.bounds,mb.bounds)<-.08:continue
  same=a.split('_')[-1]==b.split('_')[-1]
  d=gap(O[a],O[b])
  if d>.10:continue
  v=(solid(ma)^solid(mb)).volume() if d<.000001 else 0.
  ok=d>.00899 or same
  rows.append([a,b,int(same),d,v,int(ok)])
  if not ok:
   if failed<20:print(a,b,round(d,7),round(v,9))
   failed+=1
 print('conflicts',failed,'/',len(rows),'same ok',sum(r[2]and r[3]<.000001 for r in rows),flush=True)
 table('buspairs.csv','a b same distance_mm volume_mm3 ok',rows)
 shells={k:readmesh(A,k)for k in ['B0_palm','B0_palm_pad','B1_roof','B1_turn','B2_in','B2_in_pad','B2_out','B2_out_pad','B3_out','B3_out_pad']}
 sh0={k:solid(m)for k,m in shells.items()}
 sh0['B0_tap']=sh0['B0_palm']
 sh0['B1_elbow']=solid(readmesh(C,'B1_neck_pad'))+solid(readmesh(C,'B1_neck'))+sh0['B1_turn']
 outside=[]
 for n,(g,c,m)in Cu.items():
  shell=n.rsplit('_',1)[0]
  v=(solid(m)-sh0[shell]).volume()
  outside.append([n,v])
  if v>1e-7:print('outside',n,v)
 table('busfit.csv','wire outside_mm3',outside)
if __name__=='__main__':
 rails();center(3);center(4);center(5);neck();palm();tab()
 write7('busCu',Cu)
 table('busres.csv','part g net l mm width height equiv_ohm volume',R)
 assess()
