"""A08 incremental motion screening for three additively formed g1 bosses and three end bonds."""
from root8 import *
def motion():
 ck,core,S1=load()
 addm=np.load(here/'root8_anchor.npz')
 parts={n:tm.Trimesh(addm[n+'_v'],addm[n+'_f'],process=False) for n,*_ in json.loads((here/'root8_anchor.json').read_text())}
 for n,t in parts.items():
  print(n,'outbound volume',(solid(t)-solid(S[1])).volume(),flush=True)
 names=list(core);gs=np.array([7+2*['L1','L3','L4','L5'].index(n[:2])+int(ck.rc[n]=='worm')if ck.rc[n]in('worm','rotor')else 5 if ck.rc[n]=='crank' else 6 if ck.rc[n]=='rod' else ck.gc[n] for n in names])
 active=np.array(['spiral'in n for n in names])
 cand=np.flatnonzero((gs!=1)|active);angles=samples()
 Aa=[obj(fm(p))for p in parts.values()];keys=list(parts);Av=np.array([t.bounds for t in parts.values()]);Ac=Av.mean(1);Ae=np.ptp(Av,axis=1)*.5
 Bv=np.array([ck.bs[n]for n in names]);Bc=Bv.mean(1);Be=np.ptp(Bv,axis=1)*.5
 B={};count=0;worst=[1.0];fail=0
 with open(here/'motion.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['sample','pitch','yaw','pip','dip','full_pairs','within_1mm_aabb','hits','min_clipped_1mm','pair'])
  for iq,q in enumerate(angles):
   A=frames(q);tq=(np.linalg.inv(A[1])@A)[gs]
   for i in np.flatnonzero(active):
    k=int(names[i][1]);t=j7.spiral(k,q[k-2],N=360)
    Bc[i]=t.bounds.mean(0);Be[i]=t.extents/2;B[i]=None
   R=tq[:,:3,:3];p=tq[:,:3,3]
   c=(R@Bc[...,None])[...,0]+p;e=(abs(R)@Be[...,None])[...,0]
   lb=np.max(abs(c[cand][None,:,:]-Ac[:,None,:])-e[cand][None,:,:]-Ae[:,None,:],axis=2)
   ii,jj=np.where(lb<=1.0);state=[1.,''];hits=0
   for i,j in zip(ii,cand[jj]):
    if B.get(j) is None:
     if active[j]:
      k=int(names[j][1]);B[j]=fm(j7.spiral(k,q[k-2],N=360))
     else:B[j]=fm(ck.t[names[j]])
    dist=gap(Aa[i],obj(B[j],p[j],R[j]))
    if dist<state[0]:state=[dist,keys[i]+' '+names[j]]
    if dist<=1e-7:hits+=1
   fail+=hits;count+=len(ii)
   if state[0]<worst[0]:worst=state+[iq]
   w.writerow([iq,*q,len(cand)*len(parts),len(ii),hits,*state])
   if iq%200==0:f.flush();print(iq,count,worst,fail,flush=True)
 print('total',len(angles),count,worst,fail)
if __name__=='__main__':motion()
