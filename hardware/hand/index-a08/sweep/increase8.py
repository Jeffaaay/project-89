"""Supplementary direct Boolean checks on A08 increased volume, including fully contained geometry."""
from sweep8 import *
def run():
 ck,g,b,core=start()
 old=old8(ck,g)
 diff=[];log=[]
 for group in (1,2):
  ref=combine8([m for m,k in old.values()if k==group])
  ext=combine8([a[0]for a in b.values()if a[2]==group])-ref
  # component-wise difference includes co-located zero-area cut facets, keep each positive-volume body.
  for sub in ext.decompose():
   if sub.volume()>tol:
    diff.append((group,sub));log.append([group,sub.volume(),(sub-solid(S[group])).volume()])
 save('additions','g v_mm3 outside_mm3',log)
 keys,G8,act,B,c0,e0,_,_=profile(ck,g,b,core)
 ckeys=[(u,k)for u,(group,sub)in enumerate(diff)for k in range(len(keys)) if G8[k]!=group or act[k]]
 iu,ik=np.array(ckeys).T;gd=np.array([v[0]for v in diff])
 vb=np.array([u.bounding_box()for g0,u in diff]).reshape(-1,2,3);vd=vb.mean(1);ve=np.ptp(vb,axis=1)*.5
 D=[obj(fm(asmesh(u)))for g0,u in diff]
 rows=[];hits=[];worst=[1.];ct=0;nv=0
 for ix,q in enumerate(samples()):
  transforms=frames(q);p0={};edited={}
  for k in np.flatnonzero(act):
   a=int(keys[k][1]);t=j7.spiral(a,q[a-2],N=360)
   edited[k]=t;c0[k]=t.bounds.mean(0);e0[k]=t.extents/2;B[k]=fm(t)
  rel=np.linalg.inv(transforms[gd])[:,None]@transforms[None,:,:,:]
  T=rel[iu,G8[ik]];R=T[:,:3,:3];p=T[:,:3,3]
  c=(R@c0[ik,:,None])[:,:,0]+p;e=(abs(R)@e0[ik,:,None])[:,:,0]
  low=np.max(abs(c-vd[iu])-e-ve[iu],axis=1)
  js=np.flatnonzero(low<=1.);ct+=len(js);n=0;f=0;best=[1.,'']
  for j in js:
   i,k=iu[j],ik[j];sub=diff[i][1];name=keys[k]
   d=gap(D[i],obj(B[k],p[j],R[j]))
   if d<best[0]:best=[d,str(i)+' '+name]
   if low[j]>0:continue
   v=b[name][0] if name in b else solid(edited[k]) if k in edited else ck.mesh(name)
   assert not v.is_empty() and v.status()==md.Error.NoError,name
   x=sub^v.transform(T[j,:3]);assert x.status()==md.Error.NoError
   z=x.volume();n+=1
   if abs(z)>tol:f+=1;hits.append([ix,i,name,z])
  if best[0]<worst[0]:worst=best+[ix]
  nv+=n;rows.append([ix,len(iu),len(js),n,*best,f])
  if ix in (0,127,512,704):print(ix,ct,nv,worst,len(hits),flush=True)
 save('incremental','iq candidates near_1mm exact_booleans min_1mm pair hits',rows)
 save('incremental_hits','iq addition name volume_mm3',hits)
if __name__=='__main__':run()
