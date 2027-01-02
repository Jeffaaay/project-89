"""Vary turn count while keeping the F4 annulus, anchor faces and nominal curvature law fixed."""
import numpy as np
import csv,sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'A07/dynamic'))
import hold7 as h
from scipy.linalg import eigvalsh_tridiagonal
def scan(n=720,spec=None,co=.79,qset=range(-60,121),save=None):
 xyz={};rows=[];stats=[]
 for turn,target in (spec or [(u,0.) for u in (1,3,5,7)]):
  par=(2.8,5.50,turn,.14)
  t0,ds,w=h.prepare(4,par,n,co)
  if target:ds=target/n
  pref=(t0,ds,w+.053*ds)
  record=[];curves=[]
  for q in qset:
   try:
    p,t,c=h.solve(4,q,par,pref)
    curves.append(c)
    vals=h.exact(4,q,p,ds,c)
    J=ds*np.column_stack([-np.sin(t[1:-1]),np.cos(t[1:-1])])
    la=np.linalg.lstsq(J,np.diff(np.diff(t)-pref[2]),rcond=None)[0]
    H=2-ds*(np.column_stack([np.cos(t[1:-1]),np.sin(t[1:-1])])@la)
    eig=eigvalsh_tridiagonal(H,-np.ones(len(H)-1),select='i',select_range=(0,0))[0]
    ok=int(np.all(np.asarray(vals[:5])>=[2.5,.15,.1,0.,0.])and vals[5]and eig>0)
    xyz[f'n{turn}q{q}']=p
    record.append([q,*vals,eig,ok])
   except (ValueError,ArithmeticError):
    record.append([q,*([np.nan]*7),0])
  a=np.array(record);bad=a[a[:,-1]==0,0]
  if not spec:print(turn,n*ds,'valid',a[:,-1].sum(),'min',np.round(np.nanmin(a[:,1:6],axis=0),4),'bad at',bad[:2],bad[-2:],'failed solve',sum(np.isnan(a[:,1])),flush=True)
  thresholds=np.array([2.5,.15,.10,0.,0.])
  edge=.024+abs(h.stiffness(4)[1])
  strain=100*edge*np.ptp(curves,axis=0).max() if len(curves)==len(record) else float('nan')
  stats.append([n,turn/2,n*ds,len(a),int(a[:,-1].sum()),int(np.isnan(a[:,1]).sum()),*np.nanmin(a[:,1:6],axis=0),*np.sum(a[:,1:6]<thresholds,axis=0),strain])
  rows.extend([[turn/2,n*ds,*v]for v in record])
 if save:np.savez_compressed(D/(save+".npz"),**xyz)
 if spec:return stats
 if n==720:np.savez_compressed(D/'paths.npz',**xyz)
 with (D/f'scan{n}.csv').open('w',newline='')as f:
  z=csv.writer(f);z.writerow('turns length_mm angle_deg Rmin_mm gap_mm clip_mm inner_mm outer_mm simple eig ok'.split());z.writerows(rows)
 return stats
if __name__=='__main__':
 a=scan()+scan(1080)
 with (D/'turns.csv').open('w',newline='')as f:
  z=csv.writer(f);z.writerow('segments turns length_mm angles pass failed_solver Rmin_mm gap_mm clip_mm inner_mm outer_mm bad_R bad_gap bad_clip bad_inner bad_outer strain_range_pct'.split());z.writerows(a)
