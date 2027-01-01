from pathlib import Path
import csv,numpy as np,itertools
D=Path(__file__).resolve().parent
def save(name,fields,rows):
 with (D/(name+'.csv')).open('w',newline='')as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def bend(l,h,E,k,force,dx=.02):
 x0=-19.41;end=-12.765;b=1.66;t=.6;EIx=k*b*t**3/12
 x=np.r_[np.linspace(l,x0,round((x0-l)/dx)+1)[:-1],np.linspace(x0,h,round((h-x0)/dx)+1)]
 u=np.zeros(2*len(x));K=np.zeros((len(u),len(u)));idx=np.argmin(abs(x-x0))*2
 u[idx:idx+2]=[force,(end-x0)*force]
 for i,p in enumerate(np.diff(x)):
  K[2*i:2*i+4,2*i:2*i+4]+=EIx/p**3*np.array([[12,6*p,-12,6*p],[6*p,4*p*p,-6*p,2*p*p],[-12,-6*p,12,-6*p],[6*p,2*p*p,-6*p,4*p*p]])
 da=np.diff(x)*b;A=np.convolve(da,[.5,.5]);K[::2,::2]+=np.diag(E*A/.06)
 v=np.linalg.solve(K,u);stress=v[::2]*E/.06
 assert abs(np.dot(stress,A)-force)<1e-6 and abs(np.dot(stress*A,x-x0)-force*(end-x0))<1e-6
 return [max(stress),min(stress),np.degrees(v[idx+1]),abs(v[idx]+(end-x0)*v[idx+1])]
def loads():
 old=[r for r in csv.DictReader((D.parents[1]/'A07/mass7.csv').open())if r['name'] in ['T2_frame','T2_foot','T2_seat','T2_head','T2_C1','T2_pcb']]
 assert len(old)==6
 baseline=[(float(r['g']),-14.50-float(r['cz']),float(r['cy']))for r in old]
 g=[];s=[]
 for name,w,center,span in [('A10',.62,-19.41,.42),('A11',2.25,-20.535,1.20)]:
  add=(w-.62)*1.66*(2.7*.6+1.2*.06)/1000
  m,x,z=np.array(baseline+[(add,-20.535,0.)]).T
  mass=sum(m);xbar=m@x/mass;zbar=m@z/mass
  for acc,mu in itertools.product([1,5,20,50],[.1,.2,.35]):
   F=mass*acc*9.80665/1000
   req=F*(.5+abs(zbar)/1.66+2*abs(xbar-center)/span)/mu
   g.append([name,mass*1000,xbar,zbar,span*.44,acc,mu,F,req,req/(span*.44),.5>=req])
  b=1.66;area=b*w;rat=-12.765-(-19.10-w/2)
  for load,E,k,dx in itertools.product([.01,.10,.50],[50,1000],[2000,70000],[.01,.02]):
   pen=load/area*(1+6*rat/w)
   peak=bend(-19.10-w,-19.10,E,k,load,dx)
   s.append([name,w,area,load,E,k,dx,pen,*peak,2*load/max(map(abs,peak[:2]))])
 save('grip_strength','model mg cx_mm z_from_center_mm jaw_mm2 acceleration_g mu shear_N min_jaw_N min_pressure_MPa holds_at_0p5N',g)
 save('peel','model width area load_N adhesive_E_MPa frame_E_MPa dx_mm rigid_peak_MPa flex_max_MPa flex_min_MPa slope_deg tip_mm force_at_2MPa_N',s)
 for n in ['A10','A11']:
  print(n,'nominal',[r for r in g if r[0]==n and r[5]==5 and r[6]==.2])
  print([r for r in s if r[0]==n and r[3]==.1 and r[4]==1000 and r[6]==.01])
if __name__=='__main__':loads()
