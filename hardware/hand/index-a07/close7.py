from motion7 import *
def assembled():
 ck,gr=model()
 imported('sleeve7')
 add7('tip5','rubber',4,S[5]);gr.update({n:G7[n] for n in [*X7]if n.startswith(('skin','tip'))})
 return Scan(),gr
def closure():
 chk,gr=assembled()
 closed=[n for n in gr if n.startswith(('skin','tip','case','feed'))]
 allk=list(gr)
 def clear(group,vec,h,prev):
  torus=[];fail=[];count=0
  for n,k in itertools.product(group,prev):
   aa=chk.bs[n];bb=chk.bs[k];p0=np.arange(.05,h+.01,.05)
   offs=np.vstack([p0,p0,p0]).T*np.array(vec)
   filt=np.min(np.minimum(bb[1],aa[1]+offs)-np.maximum(bb[0],aa[0]+offs),axis=1)>1e-6
   if not filt.any():continue
   A=fm(chk.t[n]);B=chk.bv(k)
   for ix in np.flatnonzero(filt)[::-1]:
    step=offs[ix]
    count+=1
    if not fcl.collide(obj(A,step),B,fcl.CollisionRequest(),fcl.CollisionResult()):continue
    v=(chk.mesh(n).translate(step)^chk.mesh(k)).volume()
    if v>1.e-7:
     fail.append((n,k,round(p0[ix],3),round(v,6)));break
  return count,fail
 tasks=[]
 for i in [2,3]:
  for lab,sg in [('ventral',-1),('dorsal',1)]:
   tasks.append(([f'case{i}_'+lab,f'case{i}_'+lab+'_land'],[0,0,sg]))
 for i in (1,2,3,4):
  for b,d in [(0,-1),(1,1)]:
   tasks.append(([f'skin{i}_{b}'],[0,0,d]))
 tasks.append((['tip5'],[0,0,-1]))
 prev=[n for n in allk if not any(n in t[0] for t in tasks)]
 report=[]
 for grp,v in tasks:
  count,fail=clear(grp,v,12.,prev)
  print(grp,count,len(fail),fail[:4],flush=True)
  report.append([grp,v,count,fail]);prev+=grp
 json.dump(report,open('close-path.json','w'),indent=2)
def sweep():
 chk,gr=assembled();keys=list(gr);groups=np.array(list(gr.values()))
 additional=np.array([n.startswith(('skin','tip')) for n in keys])
 dyn=np.array(['spiral' in n for n in keys])
 a,b=np.where(np.triu((additional[:,None]|additional[None,:]) & ((groups[:,None]!=groups[None,:])|dyn[:,None]|dyn[None,:]),1))
 tree=[fm(chk.t[n]) for n in keys];bounds=np.array([chk.bs[n]for n in keys]);c0=bounds.mean(axis=1);d0=np.ptp(bounds,axis=1)/2
 count=Counter();results=[]
 for j,q in enumerate(samples()):
  for k in np.flatnonzero(dyn):
   i=int(keys[k][1]);m=j7.spiral(i,q[i-2],N=360)
   tree[k]=fm(m);c0[k]=m.bounds.mean(0);d0[k]=m.extents/2
  Tq=frames(q)[groups];R=Tq[:,:3,:3];p=Tq[:,:3,3]
  c=(R@c0[:,:,None])[:,:,0]+p;d=(abs(R)@d0[:,:,None])[:,:,0]
  valid=np.flatnonzero(np.min(d[a]+d[b]-abs(c[a]-c[b]),axis=1)>1e-6)
  hits=[]
  mem={}
  def grab(i):
   if not i in mem:mem[i]=obj(tree[i],p[i],R[i])
   return mem[i]
  for u,v in zip(a[valid],b[valid]):
   if fcl.collide(grab(u),grab(v),fcl.CollisionRequest(),fcl.CollisionResult()):
    if keys[u][:4]==keys[v][:4]=='skin':
     # seams keep as contact unless penetration
     V1=chk.mesh(keys[u]).transform(Tq[u,:3]);V2=chk.mesh(keys[v]).transform(Tq[v,:3]);h=(V1^V2).volume()
     if h<1e-7:continue
    s=keys[u]+' '+keys[v];count[s]+=1;hits.append(s)
  results.append([j,len(valid),';'.join(hits)])
  if j in (15,125,576,704):print(j,len(count),count.most_common(5),flush=True)
 with open('case-swing.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['idx','pairs','hit']);w.writerows(results)
if __name__=='__main__':(closure if 'close' in sys.argv else sweep)()
