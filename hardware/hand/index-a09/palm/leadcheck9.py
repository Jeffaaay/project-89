"""Recheck only assembly motions involving the three partitioned leads against all contemporary obstacles and copper."""
from palm9 import *
def local():
 plan=[v for v in a.start()if v['id']<=255]+json.loads((OUT/'steps.json').read_text())
 sites=a.conductors();data=np.load(OUT/'leads9.npz')
 c=np.load(a.A/'shell7.npz')
 for n in ['case0_'+k+str(i)for k in ('socket','fix')for i in [0,1]]:s.Z[n]=c
 names=[n for n,*_ in json.loads((OUT/'leads9.json').read_text())]
 for n in names:s.Z[n]=data;s.M.pop(n,None)
 a.invalidate()
 globalrows=[];witness=[];stat=[]
 for d in plan:
  if d['path']=='preformed':continue
  moving=[n for n in d['moving']if n in names]
  fixed=[n for n in d['fixed']if n in names]
  if not moving and not fixed:continue
  for label,m,peer in [('wire-vs-core',moving,d['fixed']),('wire-vs-Cu',moving,sites(d['fixed'])),('core-vs-wire',d['moving'],fixed),('Cu-vs-wire',sites(d['moving']),fixed)]:
   if not m or not peer:continue
   rr,n,z=s.shift({**d,'moving':m,'fixed':peer},.025,False)
   fail=sum(r[-1]in ('blocked','unresolved')for r in rr)
   globalrows.append([d['id'],label,len(m),len(peer),z,n,len(rr),fail])
   witness.extend([[label,*w]for w in rr])
 whole=plan[-1]['fixed']+plan[-1]['moving'];cu=sites(whole)
 for n in names:
  for k in whole+cu:
   if k in names or k=='L1_stator':continue
   u=s.bb(n);v=s.bb(k)
   if np.min(np.minimum(u[1],v[1])-np.maximum(u[0],v[0]))<-.0001:continue
   assert not s.V(k).is_empty()
   overlap=(s.V(n)^s.V(k)).volume()
   stat.append([n,k,overlap,int(abs(overlap)>1.e-7)])
 print('objects',len(whole),len(cu),'stages',len(set(r[0]for r in globalrows)),'events',len(globalrows),'checks',sum(r[-3]for r in globalrows),'fail',sum(r[-1]for r in globalrows),'static',stat,flush=True)
 save('lead_assembly','stage scope moving fixed stations pairs contacts failures',globalrows)
 save('lead_fit','scope id item peer contacts first last vol_mm3 pos_mm class',witness)
 save('lead_static','lead other vol_mm3 failure',stat)
if __name__=='__main__':local()
