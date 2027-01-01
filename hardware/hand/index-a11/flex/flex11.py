"""A10 spiral balance and load, reconstructed from A08 copper and solved on A07 rod. mm, N, rad."""
from pathlib import Path
import sys, csv, numpy as np
D=Path(__file__).resolve().parent
W=D.parents[1]
A=W/'A07'/'dynamic'
B=W/'A08'/'rail'
V=W/'A10'/'visual'
sys.path[:0]=[str(A),str(B)]
import joint7 as j,hold7 as h
from scipy.linalg import eigvalsh_tridiagonal
from scipy.spatial import cKDTree
import shapely as sh
def save(name,rows):
 with (D/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def read(p):
 with p.open(encoding='utf8')as f:return list(csv.DictReader(f))
def getCu():return {**dict(np.load(A/'copper.npz')),**dict(np.load(B/'overlay.npz'))}
def cross(k,cu):
 # composite E-weighted second moments directly at every section including tapers
 vp,axis,norm=j.strip(k)
 rows=[]
 ew=[(np.zeros(len(vp)),np.zeros(len(vp)),np.full(len(vp),1.5),.075,3000.)]
 for net,layer,*_ in j.leads(k):
  tag=f'F{k}_spiral_{net}'
  v=cu[tag+'_v'].reshape(-1,4,3)
  q=v.mean(1)
  e=q-vp
  y=e@axis
  z=np.sum(e*norm,axis=1)
  width=(v[:,1]-v[:,0])@axis
  thick=np.linalg.norm(v[:,1]-v[:,2],axis=1)
  assert np.max(abs(thick-.018))<1e-9 and max(abs(z-(.015 if layer=='P'else -.015)))<1e-9
  length=np.linalg.norm(np.diff(q,axis=0),axis=1)
  rows.append(dict(k=k,net=net,layer=layer,center_mm=np.mean(z),h_mm=thick.mean(),w_end=width[0],w_mid=width[len(width)//2],in_tab=length[0],out_tab=length[-1],path_mm=length.sum(),free_mm=length[1:-1].sum()))
  ew.append((y,z,width,thick.mean(),110000.-3000))
 ar=sum(w*t*E for y,z,w,t,E in ew)
 ybar=sum(w*t*E*y for y,z,w,t,E in ew)/ar
 zbar=sum(w*t*E*z for y,z,w,t,E in ew)/ar
 EI=sum(w*t*E*((z-zbar)**2+t**2/12) for y,z,w,t,E in ew)
 lat=sum(w*t*E*((y-ybar)**2+w**2/12) for y,z,w,t,E in ew)
 prod=sum(w*t*E*(y-ybar)*(z-zbar) for y,z,w,t,E in ew)
 # These are section coupling indicators only, not a twist solution.
 assert max(np.ptp(EI),np.ptp(zbar))<1e-9
 return rows,(EI.mean(),zbar.mean(),max(abs(ybar)),max(abs(prod/lat)),max(prod**2/(EI*lat)))
def free(k,N,delta):
 t,ds,w=j.prep(k,N)
 wn=w+delta*ds
 tn=t[0]+np.r_[0,np.cumsum(wn)]
 c=np.column_stack((np.cos(tn),np.sin(tn)))
 p=np.vstack((np.zeros(2),np.cumsum((c[1:]+c[:-1])*.5*ds,axis=0)))-[2.8,0]
 # Independent end tangents and full contour for a forming gauge. Contains only the free arc.
 line=sh.LineString(p)
 assert line.is_simple
 d=h.exact(k,0,p,ds,wn/ds)[1]
 return [dict(k=k,s_mm=i*ds,x_mm=a,y_mm=b,tangent_deg=np.degrees(tn[i]),k_next_per_mm=wn[i]/ds if i<N else '') for i,(a,b) in enumerate(p)],d
def measure(k,q,N,I,y,delta):
 t0,ds,w=j.prep(k,N)
 alt=(t0,ds,w+delta*ds)
 p,t,K=j.solve(k,q,j.parameter(k),alt)
 err=np.max(np.linalg.norm(p-j.solved(k,q,N)[0],axis=1))
 assert err<1e-8
 vals=h.exact(k,q,p,ds,K)
 J=ds*np.column_stack([-np.sin(t[1:-1]),np.cos(t[1:-1])])
 la=np.linalg.lstsq(J,np.diff(np.diff(t)-alt[2]),rcond=None)[0]
 hess=2-ds*(np.column_stack([np.cos(t[1:-1]),np.sin(t[1:-1])])@la)
 eig=eigvalsh_tridiagonal(hess,-np.ones(len(hess)-1),select='i',select_range=(0,0))[0]
 ok=int(np.all(np.array(vals[:5])>=[2.5,.15,.1,0.,0.]) and vals[-1] and eig>0)
 def energy(a):
  _,T,C=j.solve(k,a,j.parameter(k),alt)
  return .5*I*np.sum((np.diff(T)-alt[2])**2)/ds
 tau=(energy(q+.01)-energy(q-.01))/np.radians(.02)
 sg=1 if k==3 else -1
 F=-la*I/ds
 u0=np.array([-np.sin(t[0]),np.cos(t[0])])
 u1=np.array([-np.sin(t[-1]),np.cos(t[-1])])
 # End couples plus trapezoidal-rule half-link correction, exact virtual work.
 R=K-alt[2]/ds
 M0=-I*R[0]-F@u0*ds/2
 M1=I*R[-1]-F@u1*ds/2
 tv=sg*(M1+F@np.array([-p[-1,1],p[-1,0]]))
 assert abs(tv-tau)<1e-6
 assert abs(M0+M1+F@np.array([p[0,1]-p[-1,1],p[-1,0]-p[0,0]]))<1e-6
 # Moment transmitted to two bond faces via longitudinal shear, lever arm 0.075.
 # Include worst normal force transferred to the centre of the gauge.
 local=[]
 for name,u,M in [('entry',u0,M0),('exit',u1,M1)]:
  fn=abs(F@u);ft=abs(F@np.array([u[1],-u[0]]))
  arm=.42
  tf=(abs(M)+arm*fn)/.075+ft/2
  area=.42*1.40
  local.append(dict(k=k,q=q,end=name,normal_N=fn,tangent_N=ft,moment_Nmm=M,face_N=tf,shear_MPa=tf/area))
 # For signs of z, take P positive along the left normal, S negative.
 P=ds*N-.015*(t[-1]-t[0])
 S=ds*N+.015*(t[-1]-t[0])
 zE=.024+abs(y)
 strain=100*zE*max(abs(R))
 edge=100*zE*max(abs(R[[0,-1]]))
 return dict(k=k,q=q,N=N,L0_mm=ds*N,P_free_mm=P,S_free_mm=S,t0_deg=np.rad2deg(t[0]),t1_deg=np.rad2deg(t[-1]),Rmin=vals[0],turn=vals[1],grip=vals[2],inner=vals[3],outer=vals[4],eig=eig,error_mm=err,ok=ok,old_tau=tau+sg*I*delta,tau_mNm=tau,tau_error=abs(tv-tau),old_peak_pct=100*zE*max(abs(R+delta)),new_peak_pct=strain,edge_peak_pct=edge,F_mN=1000*np.linalg.norm(F),peak_shear=max(e['shear_MPa'] for e in local)),local,K
def run():
 cu=getCu()
 motions=np.load(V/'rolling.npz')
 Q=np.rad2deg(np.loadtxt(V/'poses.csv',delimiter=',',skiprows=1)[:,3:6])
 summary=[];allrows=[];clamps=[];profiles=[];lengths=[]
 delta=.053
 ref=read(A/'validation7.csv')
 for k,(lo,hi) in j.angles.items():
  lengths0,(I,y,ymax,crossc,rel)=cross(k,cu);lengths+=lengths0
  # Verify A10 animation really used this local axis and these grips.
  errors=[np.max(abs(j.spiral(k,q).vertices-v)) for q,v in zip(Q[:,k-2],motions[f'F{k}_spiral'],strict=True)]
  assert max(errors)<5e-6
  profile,dist=free(k,720,delta);profiles+=profile
  for N,angles in [(720,range(lo,hi+1)),(1080,[float(v['angle'])for v in ref if int(v['joint'])==k and int(v['N'])==1080])]:
   rows=[];Ks=[]
   for q in angles:
    row,local,K=measure(k,q,N,I,y,delta)
    rows.append(row);clamps.extend(local);Ks.append(K)
   allrows+=rows
   z={n:np.array([r[n]for r in rows]) for n in rows[0]}
   compact=dict(k=k,N=N,n=len(rows),passed=z['ok'].sum(),EI=I,z_NA_mm=y,y_NA_max_mm=ymax,coupling_ratio=crossc,EI_rel_diff=rel,L0=z['L0_mm'][0],Pmin=z['P_free_mm'].min(),Pmax=z['P_free_mm'].max(),Smin=z['S_free_mm'].min(),Smax=z['S_free_mm'].max(),delta=delta,free_gap_lower=dist,free_Rmin=1/(max(j.prep(k,N)[2])/j.prep(k,N)[1]+delta),max_dK=np.ptp(Ks,axis=0).max(),cyclic_pct=100*(.024+abs(y))*np.ptp(Ks,axis=0).max(),flat_wrap_pct=100*(.024+abs(y))*np.max(abs(np.array(Ks))),max_A10_error=max(errors),A10_frames=len(errors))
   for n in ['Rmin','turn','grip','inner','outer','eig']:compact[n]=z[n].min()
   for n in ['error_mm','old_tau','tau_mNm','tau_error','old_peak_pct','new_peak_pct','edge_peak_pct','F_mN','peak_shear']:compact[n]=abs(z[n]).max()
   summary.append(compact)
   print('F',k,N,len(rows),compact['passed'],*[round(compact[n],5)for n in ['cyclic_pct','old_peak_pct','new_peak_pct','tau_mNm','F_mN','peak_shear']],flush=True)
 save('summary',summary);save('motion',allrows);save('grip',clamps);save('mould',profiles);save('length',lengths)
if __name__=='__main__':run()
