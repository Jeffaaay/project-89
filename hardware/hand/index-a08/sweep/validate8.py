"""Validate new shells against stationary middle finger, and classify A07/A08 seam contact discrepancies."""
from sweep8 import *
import neighbor7 as nb
def classify(ck,g,b,core):
 data=list(csv.DictReader(open(out/'motion.csv')))
 extra=[]
 for r in csv.DictReader(open(out/'seam_diff.csv')):
  iq=int(r['iq']);t=frames(samples()[iq]);extra0=0
  for item in filter(None,r['new_in_a08'].split(';')):
   keys=['piece'+k[4]+('_neg'if k.endswith('0')else '_pos')for k in item.split()]
   x,y=[b[n][0].transform(t[b[n][2]][:3]) for n in keys];v=(x^y).volume()
   extra.append([iq,*keys,v,int(abs(v)>tol)])
   if abs(v)<=tol:extra0+=1
  assert not r['missing_from_a08']
  data[iq]['seam_A08']=int(data[iq]['seam_A08'])-extra0
  data[iq]['same_seam']=int(int(data[iq]['seam_A08'])==int(data[iq]['seam_A07']))
 save('seam_touch','iq a b overlap_mm3 exceeds',extra)
 save('checked',' '.join(data[0].keys()),[list(v.values())for v in data])
 print('seams',sum(int(v['same_seam'])for v in data),extra,flush=True)
def middle(ck,g,b,core):
 # Retest all A08 shells. The A07 unchanged core vs middle pairs are taken from its full scan.
 base=list(csv.DictReader(open(R7/'neighbor7_built.csv')))
 oldhits=list(csv.DictReader(open(R7/'neighbor7_built_pairs.csv')))
 corehit={int(v['pose'])for v in oldhits if v['moving']in core}
 names=list(b);G=np.array([b[n][2]for n in names])
 mesh=[asmesh(b[n][0])for n in names];c,h=nb.bound(mesh)
 tree=[fm(t)for t in mesh];rows=[];events=[]
 for idx,q in enumerate(samples()):
  Tq=frames(q)[G];R=Tq[:,:3,:3];p=Tq[:,:3,3]
  loc=(R@c[:,:,None])[:,:,0]+p;scale=(abs(R)@h[:,:,None])[:,:,0]
  idxa,idxb=np.where(np.min(scale[:,None,:]+nb.ev[None,:,:]-abs(loc[:,None,:]-nb.cv[None,:,:]),axis=2)>1.e-6)
  nh=0
  for i,j in zip(idxa,idxb):
   if not fcl.collide(obj(tree[i],p[i],R[i]),nb.K[j],fcl.CollisionRequest(),fcl.CollisionResult()) and not(np.all(abs(loc[i]-nb.cv[j])+scale[i]<nb.ev[j]+.001) or np.all(abs(loc[i]-nb.cv[j])+nb.ev[j]<scale[i]+.001)):continue
   z=b[names[i]][0].transform(Tq[i,:3])^nb.A[j]
   if z.volume()>tol:nh+=1;events.append([idx,names[i],nb.L[j],z.volume()])
  old=bool(int(base[idx]['volume_hits']));new=bool(nh or idx in corehit)
  rows.append([idx,len(idxa),nh,int(idx in corehit),int(old),int(new),int(old!=new)])
 save('middle','iq shell_aabb shell_hits inherited_core_block a07_block a08_block difference',rows)
 save('middle_hits','iq moving fixed overlap_mm3',events)
 print('middle',np.sum(np.array(rows)[:,1:],0),flush=True)
if __name__=='__main__':
 ck,g,b,core=start();classify(ck,g,b,core);middle(ck,g,b,core)
