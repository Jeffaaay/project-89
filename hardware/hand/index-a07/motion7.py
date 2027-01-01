from trial import *
from collections import Counter
sys.path.insert(0,str(D7/'dynamic'))
import joint7 as j7
def model(add=True):
 imported('fixed');mods()
 if add:
  for x in ('shell7','feed7'):
   if Path(x+'.json').exists():imported(x)
 chk=Scan()
 grp={n:(7+2*['L1','L3','L4','L5'].index(n[:2])+int(r=='worm') if r in ('worm','rotor') else 5 if r=='crank' else 6 if r=='rod' else chk.gc[n])for n,r in chk.rc.items()}
 return chk,grp
def samples():
 return np.vstack([np.loadtxt(orig/'swing.csv',delimiter=',',skiprows=1,usecols=range(4)),np.array([-60,-40,-60,-60])+qmc.Sobol(4,scramble=True,seed=1701).random_base2(7)*[150,80,180,150]])
def sim(code='test',co=False):
 chk,grp=model()
 keys=list(grp); count=len(keys);group=np.array(list(grp.values())); active=np.array(['spiral' in k for k in keys])
 bnds=np.array([chk.bs[n] for n in keys])
 c0=bnds.mean(1);s0=np.ptp(bnds,axis=1)/2
 combos=np.triu((group[None,:]!=group[:,None])|active[None,:]|active[:,None],1)
 u,v=np.where(combos)
 use=[]
 for i,(a,b) in enumerate(zip(u,v)):
  na,nb=keys[a],keys[b]
  if skip(na,nb) or ('rotorBond' in na+nb and na[:3]==nb[:3]):continue
  if 'spiral' in na+nb and na[:2]==nb[:2]:continue
  use.append(i)
 u=u[use];v=v[use]; BV7=[fm(t)for t in chk.t.values()]
 near=np.array([i for i,n in enumerate(keys) if chk.cc[n] in ('flex','adh','clip','stop','junction','pcb','sensor')])
 monitor=np.isin(u,near)|np.isin(v,near)
 ang=samples();ans=[];bad=Counter();naive=Counter();tot=close=act=0;worst={}
 for ii,q in enumerate(ang):
  if code.startswith('s_') and (ii%4)!=int(code[2]):continue
  if code=='test' and (ii>19 and ii<685):continue
  Tq=frames(q)[group]; Rq=Tq[:,:3,:3];p=Tq[:,:3,3]
  for ia in np.flatnonzero(active):
   k=int(keys[ia][1]);a=j7.spiral(k,q[k-2],N=360)
   BV7[ia]=fm(a);c0[ia]=a.bounds.mean(0);s0[ia]=a.extents/2
  c=(Rq@c0[:,:,None])[:,:,0]+p;e=(abs(Rq)@s0[:,:,None])[:,:,0]
  lb=np.max(abs(c[u]-c[v])-e[u]-e[v],axis=1)
  cand=np.flatnonzero((lb<=0)|((lb<.105)&monitor))
  tot+=len(cand);al=[];sm=[];ns=0;mn=100.;name=''
  O={}
  def o(j):
   if j not in O:O[j]=obj(BV7[j],p[j],Rq[j])
   return O[j]
  for i in cand:
   a,b=u[i],v[i];n,k=keys[a],keys[b]
   if monitor[i] and (active[a] or active[b] or ii%17==0 or ii<16):
    ns+=1;d=gap(o(a),o(b))
    if d<mn:mn=d;name=n+' '+k
    if d<worst.get((n,k),[5])[0]:worst[(n,k)]=[round(d,8),ii]
    if d<=1.e-7:sm.append(n+' '+k)
   elif fcl.collide(o(a),o(b),fcl.CollisionRequest(),fcl.CollisionResult()):al.append(n+' '+k)
  close+=ns
  bad.update(sm);naive.update(al)
  ans.append([ii,*np.round(q,6),len(cand),ns,round(mn,7),name,';'.join(sm),';'.join(al)])
  if ii in (15,127,576,704):print(ii,len(ans),tot,close,bad.most_common(7),naive.most_common(6),flush=True)
 with open('q_'+code+'.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['idx','mcp','abd','pip','dip','pairs','checked','min_mm','min_pair','wire_contacts','other_contacts']);w.writerows(ans)
 print(len(ans),len(set(tuple(v[1:5])for v in ans)),count,'worst',sorted(worst.items(),key=lambda m:m[1][0])[:15],flush=True)
if __name__=='__main__':sim(sys.argv[1] if len(sys.argv)>1 else 'test')
