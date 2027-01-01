"""A09 terminal perturbations. Geometry in mm, angles in degrees."""
import csv,json,math,itertools
from pathlib import Path
import numpy as np,shapely as sh
from shapely.affinity import rotate,translate
D=Path(__file__).resolve().parent; A=D.parents[1]/'A07'
e=json.loads((A/'electronics/endpoints.json').read_text())['M5']
d=np.load(A/'dynamic/busCu.npz');plate=np.load(A/'fixed.npz')
T=np.array([[-1,1],[1,1]])/np.sqrt(2)
def save(k,rows):
 with (D/(k+'.csv')).open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def rect(yz,w,l):
 y,z=yz
 return rotate(sh.box(y-w/2,z-l/2,y+w/2,z+l/2),135,origin=(y,z))
def face(tri):
 return sh.union_all([sh.Polygon(t[:,1:])for t in tri[np.all(np.abs(tri[:,:,0]-48.67)<1e-7,axis=1)]])
C=[];P=[];F=[];names=[]
for k,b in e['pads'].items():
 if not k.startswith('J1.'):continue
 n=b['net'];_,y,z=b['xyz'];C.append([y,z]);P.append(rect((y,z),*b['wh']));names.append(n)
 key='B3_out_pad_'+n
 F.append(face(d[key+'_v'][d[key+'_f']]))
C=np.array(C);P=np.array(P);F=np.array(F)
carrier=face(plate['B3_out_pad_v'][plate['B3_out_pad_f']])
S0=sh.area(sh.intersection(P,F))
def design(tag,w=.100,l=.260):
 f=F.copy();p=P.copy()
 for i in range(8):
  if tag=='cover':f[i]=F[i].intersection(rect(C[i],w,l))
  if tag=='mask':p[i]=rect(C[i],w,.31-(.12-w))
  if tag=='twin':f[i]=sh.union_all([rect(C[i]+sgn*(w+.056)*.5*T[:,0],w,l)for sgn in (-1,1)])
  if tag=='cap':f[i]=rect(C[i],w,l)
 return p,f
def cases(delta,angle):
 return [(delta*y,delta*z,a)for y,z in ([(0,0)]if not delta else [q for q in itertools.product([-1,0,1],repeat=2) if any(q)]) for a in ([0] if not angle else [-angle,angle])]
def guide(dy,dz,angle,play,entry=False):
 center=np.dot([dy,dz],T[:,0])
 c=math.cos(math.radians(angle));s=math.sin(math.radians(angle));r=.6*math.sqrt(2)
 lo=center-(r+play)*c+r+max(1.23*s,2.02*s)
 hi=center+(r+play)*c-r+min(1.23*s,2.02*s)
 assert lo<hi
 return (lo,hi)if entry else min(hi,max(lo,0))
def evalall(p,f,sample,play=None,err=0):
 other=[sh.union_all(np.delete(f,i))for i in range(11)]
 nominal=sh.area(sh.intersection(p,f));PP=[]
 for dy,dz,a in sample:
  step=0 if play is None else guide(dy,dz,a,play)
  v=np.array([dy,dz])+T[:,0]*(err-step)
  PP.append([translate(rotate(x,a,(0,0)),*v)for x in p])
 PP=np.array(PP)
 return sh.area(sh.intersection(PP,f)),sh.area(sh.intersection(PP,other)),sh.distance(PP,other),nominal
def metrics(tag,w,l,dy,ang,play=None,err=0,details=None):
 p,f=design(tag,w,l)
 ss=cases(dy,ang)
 size,bad,gap,nominal=evalall(p,f,ss,play,err)
 if details is not None:
  for j,(u,v,a)in enumerate(ss):
   for i,n in enumerate(names):
    details.append(dict(name=tag,width=w,length=l,guide=play,dy=u,dz=v,deg=a,net=n,nominal=nominal[i],A09_nominal=S0[i],same=size[j,i],wrong=bad[j,i],separation=gap[j,i],ratio_to_A09=size[j,i]/S0[i],ratio_own=size[j,i]/nominal[i]))
 return dict(option=tag,width=w,length=l,play=play,extra_t=err,mm=dy,deg=ang,N=size.size,wrong=int((bad>1e-9).sum()),open=int((size<1e-9).sum()),under_half_A09=int((size/S0<.5-1e-6).sum()),under_half_new=int((size/nominal<.5-1e-6).sum()),min_mm2=size.min(),min_A09=(size/S0).min(),nominal_new_over_A09=(nominal/S0).min(),min_own=(size/nominal).min(),separation=gap.min(),max_wrong_area=bad.max())
if __name__=='__main__':
 print('old areas',S0)
 rows=[]
 for tag,w,l,play in [('A09',0,0,None),('cover',.100,.16,None),('mask',.09,.28,None),('mask',.09,.28,.020),('A09',0,0,.020),('cover',.100,.16,.020),('twin',.027,.190,None)]+[('cap',w,l,None)for w in [.09,.095,.100,.105]for l in [.22,.26,.28]]:
  row=metrics(tag,w,l,.05,.5,play);print(tag,w,l,play,*[round(row[k],6) for k in ['wrong','under_half_A09','min_mm2','min_A09','min_own','separation']]);rows.append(row)
 save('compare',rows)
