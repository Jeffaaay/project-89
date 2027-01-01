from guardcheck import *
from rolling import mesh_slice
from simulate import series
z=series(True,True)
rr,n=parts(True,True)
rr['J4_bridge']=2,span()
names=list(rr)
models=[fm(m) for g,m in rr.values()]
gs=np.array([g for g,m in rr.values()])
bs=np.array([m.bounds for g,m in rr.values()]);cs=bs.mean(axis=1);sz=bs[:,1]-cs
results=[]; nearest={};count=0
for i,q in enumerate(motion()):
 m=mesh(4,q[2],z[i]);probe=obj(fm(m));trunc=obj(fm(mesh_slice(m)))
 x=m.bounds.mean(0);ex=m.extents/2
 F=framesA(q);world=np.linalg.inv(F[2])@F[gs]
 rot,delta=world[:,:3,:3],world[:,:3,3]
 zz=(rot@cs[...,None])[...,0]+delta;d=(abs(rot)@sz[...,None])[...,0]
 h=[]
 for j in np.where(np.min(d+ex-abs(x-zz),axis=1)>-.33)[0]:
  name=names[j]
  if name=='F4':continue
  v=gap(trunc if name.startswith(('J4_tab','J4_clamp'))else probe,obj(models[j],delta[j],rot[j]))
  assert name not in ['F2','F3','F5']
  nearest[name]=min(nearest.get(name,1e2),v)
  count+=1
  if v<1e-5:h.append(name)
 results.append(h)
print('elastic',sum(map(bool,results)),len(results),count,sorted(nearest.items(),key=lambda t:t[1])[:11])
print(Counter(x for h in results for x in h),[i for i,h in enumerate(results)if any(n not in ['J4_bridge','J4_edges','J4_drum']for n in h)])
for k in (2,3,4,5):
 # roof approaches transversely w/o moving the cable
 coords=[]
 for q in range(limits[k][0],limits[k][1]+1):
  m=mesh(k,q);g=min(gap(obj(fm(m)),obj(fm(objs[f'J{k}_'+s][1]))) for s in ['roof','flange1']);coords.append(g)
 print('cable to caps',k,min(coords))
