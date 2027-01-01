"""The full A09 installation with the new solid shells, and the nominal *settled* adhesive shapes."""
from pad10 import *
from tool8 import equipment
def installed():
 a=base10();b=load10()
 for n,(m,*_)in b.items():a.attach(n,m)
 a.parts.update(b)
 return a
def verify():
 a=installed();p=a.static();save10('static','body peer mm3 hit',p)
 print('static',len(p),[v for v in p if v[-1]],flush=True)
 a.motion(.025)
 for nm in ('install','jig'):
  if nm=='jig':
   t,r=equipment(a)
   for n,(m,*_)in t.items():a.attach(n,m)
   a.parts.update(t);rest=[]
   def seat(k,n):
    if near(a.bb[k],a.bb[n])<-1e-7:return
    v=a.shape[k]^a.shape[n];assert v.status()==md.Error.NoError
    rest.append([k,n,v.volume(),int(abs(v.volume())>EPS)])
   for i,k in enumerate(t):
    st=t[k][-1]
    fixed=a.ints+[n for n in a.added if a.parts[n][-1]<=st]
    if st>255:fixed+=[m for m in t if t[m][-1]<min(st,257)]
    for v in fixed+[n for n in list(t)[:i]if t[n][-1]==st]:seat(k,v)
    a.plate(k,t[k][-2],fixed,.025,20,'jig'+str(st))
   for k in a.added:
    st=a.parts[k][-1]
    if st>255:a.plate(k,a.parts[k][-2],[m for m in t if t[m][-1]<min(st,257)],.025,20,'retained')
   for n,spec in t.items():
    if spec[-1]>=257:continue
    fixed=a.ints+a.added+[m for m in t if t[m][-1]<spec[-1]]
    a.plate(n,spec[-2],fixed,.025,20,'release')
    for k in a.added:
     if a.parts[k][-1]>spec[-1]:seat(n,k)
   save10('jig_static','tool body mm3 hit',rest);save10('pickup','station target contact_mm2 film_mm3 footprint_mm2',r)
   print('jig static',len(rest),sum(v[-1]for v in rest),flush=True)
  print(nm,len(a.ticks),sum(v[-2]for v in a.ticks),len(a.bad),flush=True)
  save10(nm,'step body dx dy dz step_mm offsets obstacles pairs hits',a.ticks)
  save10(nm+'_fail','step body peer offset_mm mm3',a.bad)
  a.ticks=[];a.bad=[]
def extra():
 a=base10();b=load10();changes=[];rows=[];bond=[]
 stock=max(solid(S[4]).decompose(),key=lambda x:x.volume())
 for sg,name in [(-1,'neg'),(1,'pos')]:
  p='piece4_'+name;q='bondTip_'+name
  g=a.shape[p]+a.shape[q];m=b[p][0]+b[q][0]
  # All edits are inside these bounds. Intersect the difference with the design volume
  # to avoid zero-area coplanar fragments left in the original shell triangulation.
  limit=rect(69.06,76.07,-7.37,-6.20,-1.60,1.60)
  add=m-g;rem=g-m
  assert abs((add-limit).volume())<EPS and abs((rem-limit).volume())<EPS
  added=combine8([x for x in (add^limit).decompose()if x.volume()>EPS])
  assert abs(add.volume()-added.volume())<EPS
  changes.append(added)
  arm=a.shape['ARM5_drive'];film=b[q][0];hard=b[p][0]
  for i,(axis,direction)in enumerate(((2,sg),(1,-1))):
   w=np.eye(3)[axis]*direction*.001
   bond.append([name,axis,(film.translate(w)^hard).volume()*1000,(film.translate(-w)^arm).volume()*1000])
  mass=(b[p][0].volume()-a.shape[p].volume())*1.1+(b[q][0].volume()-a.shape[q].volume())*1.25
  rows.append([name,add.volume(),rem.volume(),mass,(limit-stock).volume(),(added-stock).volume(),(rem-stock).volume(),gap(obj(fm(asmesh(limit))),obj(fm(asmesh(stock))))])
 print('materials',rows,bond,flush=True)
 save10('material','face added_mm3 removed_mm3 mass_delta_mg edit_bbox_outside_mm3 added_outside_mm3 removed_outside_mm3 edit_bbox_gap_mm',rows)
 save10('lands','face axis shell_mm2 arm_mm2',bond)
 # Movement test only on added geometry, all non-G4 solids and recomputed ribbons.
 keys=[n for n in a.ints if a.gr[n]!=4 or 'spiral'in n]+[n for n in a.added if a.parts[n][2]!=4]
 groups=np.array([a.gr[n]if n in a.ints else a.parts[n][2]for n in keys]);act={j:int(n[1])for j,n in enumerate(keys) if 'spiral'in n}
 A=[obj(fm(asmesh(x)))for x in changes];ab=np.array([asmesh(x).bounds for x in changes]);ac=ab.mean(1);ae=np.ptp(ab,axis=1)*.5
 bb=np.array([a.bb[n]for n in keys]);bc=bb.mean(1);be=np.ptp(bb,axis=1)*.5
 results=[];bad=[]
 for ix,q in enumerate(samples()):
  tr=frames(q);mat=(np.linalg.inv(tr[4])@tr)[groups];r=mat[:,:3,:3];d=mat[:,:3,3]
  for j,k in act.items():
   u=j7.spiral(k,q[k-2],N=360);a.T[keys[j]]=fm(u);a.shape[keys[j]]=solid(u);bc[j]=u.bounds.mean(0);be[j]=u.extents*.5
  c=(r@bc[:,:,None])[:,:,0]+d;e=(abs(r)@be[:,:,None])[:,:,0]
  low=np.max(abs(c[None,:,:]-ac[:,None,:])-e[None,:,:]-ae[:,None,:],axis=2)
  u,v=np.where(low<=1.);nc=hit=0;mn=[1.,'']
  for i,j in zip(u,v):
   name=keys[j];distance=gap(A[i],obj(a.T[name],d[j],r[j]))
   if distance<mn[0]:mn=[distance,str(i)+' '+name]
   if low[i,j]>EPS:continue
   h=a.shape[name];assert not h.is_empty()
   volume=changes[i]^h.transform(mat[j,:3]);assert volume.status()==md.Error.NoError
   nc+=1
   if abs(volume.volume())>EPS:bad.append([ix,i,name,volume.volume()]);hit+=1
  results.append([ix,len(keys)*2,len(u),nc,hit,*mn])
 print('dynamic',np.sum(np.array([v[1:5]for v in results]),axis=0),min(results,key=lambda x:x[-2]),flush=True)
 save10('motion','index candidate_pairs near_pairs boolean_checks hits min_1mm pair',results)
 save10('motion_fail','index face peer volume',bad)
if __name__=='__main__':
 (extra if 'motion'in sys.argv else verify)()
