"""Shape-derived sensitivity, ignoring local cavities within motor envelopes. Dimensions mm, g. Not a scale measurement."""
import csv,numpy as np,json,sys,math,trimesh as tm
from pathlib import Path
D=Path(__file__).resolve().parent
def properties():
 from close7 import assembled,piv
 c,g=assembled()
 rho=dict(clip=1.42,coil=6.0,shim=7.8,skin=1.10,out=7.8,film=1.2,metal=2.7,lid=2.7,pcb=1.8,junction=3.,cap=2.7,worm=7.8,fork=2.7,flex=3.5,adh=1.25,capIC=4.,mag=7.5,fix=7.8,rotor=7.5,rubber=1.1,power=3.,shaft=7.8,stop=2.7,frame=2.7,sensor=2.2,bush=5.,seat=5.,pin=7.8,arm=2.7,gear=7.8,wire=8.96)
 printed={r['board']:float(r['subtotal_mg']) for r in csv.DictReader(open('electronics/laminate.csv'))}
 ids={'L1_palmPCB':'M1','C_card0':'M3','C_card1':'M4','L5_board':'M5','T2_pcb':'T2','L3_jointPCB':'T3','L4_jointPCB':'T4','L5_jointPCB':'T5'}
 R=np.array([[0.,-1,0],[0,0,1],[-1,0,0]])
 def shift(a):return np.eye(3)*(a@a)-np.outer(a,a)
 rows=[];props={}
 for i in range(5):
  xs=[]
  for n,m in c.t.items():
   if i!=c.gc[n]:continue
   z=c.cc[n];v=m.volume
   if not m.is_volume:
    m=m.convex_hull;print('convex',n,round(v,4),round(m.volume,4));v=m.volume
   r=rho[z] if n not in ids else printed[ids[n]]/v
   val=v*r*.001
   x=R@(m.center_mass-piv[max(0,i-1)])
   I=R@m.moment_inertia@R.T*r*.001
   rows.append([i,n,z,r,v,val,*x]);xs.append((x,val,I))
  M=sum(r[1] for r in xs);center=sum(w*x for x,w,I in xs)/M
  inertia=sum(I+w*shift(x-center) for x,w,I in xs)
  assert np.linalg.eigvalsh(inertia).min()>0
  props[i]=dict(g=float(M),mm=center.tolist(),g_mm2=inertia.tolist())
  print(i,len(xs),round(M,4),center.round(2))
 print('moving g',sum(props[k]['g'] for k in range(1,5)),flush=True)
 with open('mass7.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow('group name type mg_per_mm3 mm3 g cx cy cz'.split());w.writerows(rows)
 Path('mass7.json').write_text(json.dumps(props,indent=1))
def worker(test):
 import strike as s
 from xml.etree import ElementTree as ET
 tree=ET.fromstring(saved)
 props=json.load(open('mass7.json'))
 freq,bias,temp,eta,loss,lat,force,scale,*settings=test
 for i,el in enumerate(tree.iter('body')):
  a=el.find('inertial');el.remove(a)
  if i==4:continue
  v=props[str(i+1)];I=np.array(v['g_mm2'])*1.e-9*scale
  ET.SubElement(el,'inertial',mass=str(v['g']*.001*scale),pos=s.attr(np.array(v['mm'])*.001),fullinertia=s.attr([*I.diagonal(),I[0,1],I[0,2],I[1,2]]))
 s.root=ET.tostring(tree,encoding='unicode')
 pip,over,advance,lift,dt,cy,*mx=settings or [0.,0.,.11,.017,.0001,5]
 return [scale]+s.sim(freq,force,loss,.25,'flank',dt,temp,eta,cycles=cy,lift=lift,advance=advance,latency=lat,jit=bias,pip=pip,extra=over,monitor=bool(settings),mux=bool(mx))
def init7():
 global saved
 import strike
 saved=strike.root
if __name__=='__main__':
 if 'calc' in sys.argv:properties()
 else:
  from multiprocessing import Pool
  from itertools import product
  with open(D/'strike_mass.csv','w',newline='') as f,Pool(5,initializer=init7)as p:
   w=csv.writer(f);w.writerow(['mass_factor']+next(csv.reader(open(D/'strike_eval.csv'))))
   cases=list(product([1,4,8],[-.18,.18],[20,60],[.64,.79],[2.60,2.88],[0,1],[.6],[1.]))
   cases+=list(product([1,4,8],[-.18,.18],[60],[.64],[2.88],[0,1],[.6],[.8,1.2]))
   cases+=list(product([1,4,8],[-.18,.18],[60],[.64,.79],[2.88],[0,1],[3.],[1.]))
   for r in p.imap(worker,cases):w.writerow(r);f.flush()
   print('trials',len(cases))
