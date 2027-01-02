"""Common-lever comparison. mN m, mm and N. Run with A11-review work tree or use included joint summary."""
import json,sys,csv,math,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
W=D.parent
names=['MCP','ABD','PIP','DIP']
oldrat=np.array([(80/12)*(59/14)*(60/14),(1+(12+2*24)/12)**2,*[(47/12)*(66/16)*(45/16)]*2])
newrat=np.array([104.,52.,52.,52.])
sf=7.393996124179559/7.628044043079388
oldkt=np.repeat(3/.55*sf,4)
newkt=np.array([3.,1.2,1.2,1.2])/.55
def ratios():
 if (W/'r27/finalists.json').exists():
  x=next(u for u in json.loads((W/'r27/finalists.json').read_text(encoding='utf-8-sig'))if u['id']=='P01')
  assert np.allclose(oldrat,[math.prod(1+(a[1]+2*a[2])/a[1] if a[0]=='planet' else a[1]/a[0] for a in x[k])for k in ['S1','ABD','PIP','DIP']])
  m=json.loads((W/'review30/r30/motor_fe.json').read_text())
  assert abs(m[2]['T_stress_mNm']/m[0]['T_stress_mNm']-sf)<1e-8
def trajectory():
 import mujoco as mj
 sys.path.insert(0,str(W/'A08/ctrl'))
 import control as c
 import strike as s
 assert np.allclose(s.ratio,newrat) and np.allclose(s.kt*1000,newkt)
 c.s=s;c.init()
 # Use the same hand links, inertial file, collision hull and key; no motor or controller rerun.
 m=c.model(1.,60,2.5e-6,.8,1);d=mj.MjData(m)
 source=W/'A11/control/all.npy'
 print('input',hashlib.sha256(source.read_bytes()).hexdigest())
 a=np.load(source,mmap_mode='r')
 indices=np.flatnonzero((a[:,1]>=9.7)&(a[:,2]>0)&(a[:,18]<200))
 print('contact',len(indices),'all_bottom',sum(a[:,1]>=9.7))
 arm=[];bias=[];err=[];side=[];adiff=[]
 J=np.empty((3,m.nv))
 for i in indices:
  u=a[i-1]
  d.qpos[:4]=u[3:7];d.qpos[4:8]=u[11:15];d.qpos[8]=u[1]/1000
  mj.mj_forward(m,d)
  assert d.ncon
  contact=min(d.contact,key=lambda c:abs(-14.5-1000*c.pos[2]-a[i,18]))
  assert 5 in m.geom_bodyid[contact.geom]
  err.append(abs(-14.5-1000*contact.pos[2]-a[i,18]))
  mj.mj_jac(m,d,J,None,contact.pos,5)
  # native +y up, x lateral, -z distal
  L=-1000*J[1,:4];side.append(L[1]);L[1]=1000*J[0,1]
  arm.append(L);bias.append(d.qfrc_bias[:4].copy()*1000)
  adiff.append(abs(abs(L[0])-(14.5+a[i,18])))
 print('arm_delta',max(adiff),'x err',max(err),'cross',max(abs(np.array(side))))
 assert max(err)<1e-3 and max(adiff)<1e-3
 x=np.array(arm);b=np.array(bias)
 print('arm',x.min(0),x.max(0),'bias',b.min(0),b.max(0))
 return np.abs(x),b*np.sign(x)
def dfm():
 src=W/'A11/flex/length.csv'
 if not src.exists():src=D.parent/'index-a11/flex/length.csv'
 t=list(csv.DictReader(src.open()))
 floor=.0889
 for k in ('2','3','4'):
  for l in ('P','S'):
   w=np.array([float(q['w_mid'])for q in t if q['k']==k and q['layer']==l])
   width=np.maximum(floor,w).sum()+(len(w)-1)*floor+.20
   print('width with .10 mm edges',k,l,len(w),width)
def main():
 ratios()
 if '--summary' in sys.argv:
  x=list(csv.DictReader((D/'arms.csv').open()))
  arms=np.array([[float(r[h]) for r in x]for h in ('arm_min_mm','arm_max_mm')]);bias=np.zeros((2,4))
 else:
  arms,bias=trajectory()
  with (D/'arms.csv').open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['axis','samples','arm_min_mm','arm_max_mm','gravity_low_mNm','gravity_high_mNm'])
   for j,n in enumerate(names):w.writerow([n,len(arms),min(arms[:,j]),max(arms[:,j]),min(bias[:,j]),max(bias[:,j])])
 dfm()
 print('retained',newrat*newkt/(oldrat*oldkt))
 for title,R,K in [('R30',oldrat,oldkt),('A11',newrat,newkt)]:
  cap=R*K*.25*.65
  print(title,'ratios',R,'torque',cap)
  print('common lever no bias', (cap/arms).min(0),(cap/arms).max(0))
  print('down MCP PIP DIP only',np.min((cap/arms)[:,[0,2,3]],axis=1).min(),np.min((cap/arms)[:,[0,2,3]],axis=1).max())
  if title=='A11' and '--summary'not in sys.argv:print('with model gravity',( (cap-bias)/arms).min(0),((cap-bias)/arms).max(0))
if __name__=='__main__':main()
