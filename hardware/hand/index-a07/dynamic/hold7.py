from joint7 import *
from rod7 import check,solve
from scipy.spatial import cKDTree
from scipy.stats import qmc
from scipy.linalg import eigvalsh_tridiagonal
import shapely as sh
from local7 import table
import math,time
def stiffness(k):
 wp=sum(W for n,l,a,W,off,w in leads(k)if l=='P')
 ws=sum(W for n,l,a,W,off,w in leads(k)if l=='S')
 E=110000-3000
 A=E*.018*(wp+ws)+1.5*.075*3000
 y=E*.018*.015*(wp-ws)/A
 I=E*(wp+ws)*(.018**3/12+.015**2*.018)+1.50*.075**3/12*3000-A*y*y
 return I,y
def exact(k,q,p,ds,K):
 line=sh.LineString(p)
 selfok=int(line.is_simple)
 n=len(K)
 i,j=cKDTree(p).query_pairs(.80+2*ds,output_type='ndarray').T
 a=abs(i-j)*ds>4.9
 i,j=i[a],j[a]
 def dist(i,j):
  v=np.minimum(i,n-1);w=p[v+1]-p[v];u=p[j]-p[v]
  alpha=np.clip(np.sum(w*u,axis=1)/np.sum(w*w,axis=1),0,1)
  return np.min(np.linalg.norm(w*alpha[:,None]-u,axis=1),initial=.80)
 d=min(dist(i,j),dist(j,i))-.075
 if not selfok:d=-.075
 r=sh.Point(0,0).distance(line)-.0375-2.49
 R=5.965-np.max(np.linalg.norm(p,axis=1))-.0375
 def tail(pt):
  j=int(.25/ds);f=.25/ds-j
  return sh.LineString(np.vstack([(1-f)*pt[j]+f*pt[j+1],pt[j+1:]]))
 def grip(x):
  return sh.union_all([sh.box(x-.132,.08,x-.0375,.64),sh.box(x-.132,.64,x+.25,.74),sh.box(x+.0375,0,x+.29,1.20)])
 g=min(tail(p).distance(grip(-2.8)),tail(p[::-1]@rot(q if k==3 else -q)).distance(grip(5.50)))-.0375
 return [1/np.max(abs(K)),d,g,r,R,selfok]
def run(k,q,n,co,N,full):
 par=(2.8,5.50,n,.14)
 prep0=prepare(k,par,N,co)
 p,t,c=solve(k,q,par,prep0)
 ds=prep0[1];L=ds*N
 if full:
  vals=exact(k,q,p,ds,c)
  J=ds*np.column_stack([-np.sin(t[1:-1]),np.cos(t[1:-1])])
  la=np.linalg.lstsq(J,np.diff(np.diff(t)-prep0[2]),rcond=None)[0]
  hess=2-ds*(np.column_stack([np.cos(t[1:-1]),np.sin(t[1:-1])])@la)
  eig=eigvalsh_tridiagonal(hess,-np.ones(len(hess)-1),select='i',select_range=(0,0))[0]
  I,y=stiffness(k)
  def energy(a):
   _,T,K=solve(k,a,par,prep0)
   return .5*I*np.sum((np.diff(T)-prep0[2])**2)/ds
  tau=(energy(q+.01)-energy(q-.01))/np.radians(.02)
  strain=100*(.024+abs(y))*np.max(np.abs(c-prep0[2]/ds))
  lengthErr=abs(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()-L)
  posErr=np.linalg.norm(p[-1]-rot(q if k==3 else -q)@[5.50,0.])
  vals+=[tau,strain,lengthErr,posErr,eig]
 else:vals=check(k,q,list(par),p,ds,c)
 good=int(np.all(np.array(vals[:5])>=[2.5,.15,.10,0.,0.])and (not full or vals[5]and vals[-1]>0))
 return [k,n/2,co,N,q,L,*vals,good],c
cols='joint turns preform N angle free_mm Rmin_mm turn_mm grip_mm inner_mm outer_mm'
def go():
 scan=[]
 for k,(lo,hi)in angles.items():
  for n in [3,5,7]:
   for co in [0,.6,.70,.75,.77,.79,.81,.85,.9,1.]:
    for q in range(lo,hi+1,10):
     r,_=run(k,q,n,co,360,False)
     scan.append(r)
 table('screen7.csv',cols+' ok',scan)
 print('screen',len(scan),sum(r[-1]for r in scan),flush=True)
 bounds=np.array([[-60,90],[-40,40],[-60,120],[-60,90]])
 samples=qmc.Sobol(4,scramble=True,seed=1701).random_base2(7)*np.ptp(bounds,axis=1)+bounds[:,0]
 allrows=[];stats=[]
 for k,(lo,hi)in angles.items():
  for N,angles0 in [(720,range(lo,hi+1)),(1080,samples[:,k-2])]:
   ks=[];rows=[]
   for q in angles0:
    row,c=run(k,q,parameter(k)[2],.79,N,True)
    rows.append(row);ks.append(c)
   z=np.array(rows)
   allrows+=rows
   I,y=stiffness(k)
   dK=np.max(np.ptp(ks,axis=0))
   stats.append([k,N,len(rows),sum(r[-1]for r in rows),*np.min(z[:,6:12],axis=0),np.max(abs(z[:,12])),np.max(z[:,13]),100*dK*(.024+abs(y)),100*dK*(.034+abs(y)),I,y,np.max(z[:,14]),np.max(z[:,15]),np.min(z[:,16])]);print(stats[-1],flush=True)
 table('validation7.csv',cols+' simple torque_mNm misfit_pct chord_mm end_mm hessian_min ok',allrows)
 table('stats7.csv','joint N poses passed Rmin_mm turns_mm grip_mm inner_mm outer_mm simple max_torque_mNm misfit_pct max_cyclic_pct cyclic_plus10um_pct EI_Nmm2 neutral_mm chord_mm end_mm min_hessian',stats)
if __name__=='__main__':go()
