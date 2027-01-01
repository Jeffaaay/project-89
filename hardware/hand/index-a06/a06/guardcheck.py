from collision import *
def span():
 return box(4,-5.15,.45,R0+.26,R0+.51,-.82,.82)
def inspect():
 rr,n=parts(True,True)
 probe=fm(span())
 names2=list(rr)
 models=[fm(m) for g,m in rr.values()]
 gs=np.array([g for g,m in rr.values()])
 bs=np.array([m.bounds for g,m in rr.values()]);cs=bs.mean(axis=1);sz=bs[:,1]-cs
 m=span();x=m.bounds.mean(0);ex=m.extents/2
 results=[]; nearest={};count=0
 for i,q in enumerate(poses()):
  frames_=framesA(q);world=np.linalg.inv(frames_[2])@frames_[gs]
  rot,delta=world[:,:3,:3],world[:,:3,3]
  z=(rot@cs[...,None])[...,0]+delta;d=(abs(rot)@sz[...,None])[...,0]
  h=[]
  for j in np.union1d(np.where(np.min(d+ex-abs(x-z),axis=1)>-.24)[0], [names2.index('F%d'%k) for k in KS]):
   n=names2[j]
   if n=='J4_edges':continue
   v=gap(obj(probe),obj(fm(mesh(int(n[1]),q[int(n[1])-2])) if n in ['F2','F3','F4','F5'] else models[j],delta[j],rot[j]))

   nearest[n]=min(nearest.get(n,1e2),v)
   count+=1
   if v<1e-6:h.append(n)
  results.append(h)
 print('bridge',sum(map(bool,results)),len(results),count,sorted(nearest.items(),key=lambda t:t[1])[:8])
 # linear placement with ideal cable, each cover moves 3 mm normal, at 0 deg
 for k in KS:
  for suffix in ('roof','flange1'):
   item=f'J{k}_{suffix}';g,m=rr[item]
   mn=1e3;cs2=m.bounds.mean(0);e=m.extents/2
   for a in np.arange(31)*.10:
    t=a*orient(k)[:,2];o=obj(fm(m),t)
    for j in np.where(np.min(sz+e-abs(cs2+t-cs),axis=1)>-.000005)[0]:
     z=names2[j]
     if z==item or (a==0 and z in [f'J{k}_{k2}'for k2 in ['hub','drum','edges']]):continue
     mn=min(mn,gap(o,obj(models[j])))
     if mn<1e-6:print('hit',item,z,a)
   print('cover',item,'collides',mn<1e-6)
if __name__=='__main__':inspect()
