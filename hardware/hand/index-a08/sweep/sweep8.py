"""A08 rigid-link shell comparison and motion checks. Run in the A07 Python environment."""
from pathlib import Path
import sys,os,csv,json,hashlib
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
src=out.parent
sys.path[:0]=[str(src),str(src.parent/'r27deps')]
os.chdir(src)
from body8 import *
tol=1.e-7
def start():
 ck,g,b,r=assembly8(True,True)
 core=core8(ck)
 os.chdir(out)
 return ck,g,b,core
def save(name,cols,rows):
 with open(out/(name+'.csv'),'w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def old8(ck,g):
 a07={}
 for k in ck.t:
  if k.startswith(('lid','pad4','case2','case3')):a07[k]=(ck.mesh(k),ck.gc[k])
 return a07
def equivalent(ck,g,b,core):
 old=old8(ck,g)
 print('A07',len(old),flush=True)
 rows=[];deltas=[]
 for i in [1,2,3,4]:
  names=[n for n,(u,j)in old.items()if j==i]
  new=[n for n,(u,kind,j,*_)in b.items() if j==i]
  ref=combine8([old[n][0]for n in names])
  shape=combine8([b[n][0]for n in new])
  absent=ref-shape;extra=shape-ref
  env=max(solid(S[i]).decompose(),key=lambda m:m.volume())
  if i==4:env=env+solid(S[5])
  baseline=(ref-env).volume();current=(shape-env).volume()
  print('link',i,len(names),len(new),ref.volume(),shape.volume(),absent.volume(),extra.volume(),baseline,current,flush=True)
  rows.append([i,len(names),len(new),ref.volume(),shape.volume(),absent.volume(),extra.volume(),baseline,current,(extra-env).volume(),';'.join(names),';'.join(new)])
  for p in extra.decompose():
   if abs(p.volume())>tol:deltas.append([i,p.volume(),*p.bounding_box()])
 save('equivalence','g old_count new_count v7_mm3 v8_mm3 v7_not_v8_mm3 v8_not_v7_mm3 v7_outside_reference_mm3 v8_outside_reference_mm3 extra_outside_reference_mm3 old_names new_names',rows)
 save('deltas','g volume_mm3 xmin ymin zmin xmax ymax zmax',deltas)
def static(ck,g,b,core):
 bodies={n:u for n,(u,*_)in b.items()}
 obs=core.copy();rows=[];hits=[]
 for n,u in bodies.items():
  a=np.array(u.bounding_box()).reshape(2,3)
  for k in obs:
   bb=ck.bs[k] if k in core else np.array(bodies[k].bounding_box()).reshape(2,3)
   if near(a,bb)<1.e-6:continue
   v=ck.mesh(k) if k in core else bodies[k]
   assert v.status()==md.Error.NoError and not v.is_empty(),k
   h=(u^v).volume();rows.append([n,k,b[n][2],g[k] if k in core else b[k][2],h,int(abs(h)>tol)])
   if abs(h)>tol:hits.append(rows[-1])
  obs.append(n)
 save('static','new existing_or_new g1 g2 overlap_mm3 exceed',rows)
 print('static',len(rows),hits[:10],flush=True)
def profile(ck,g,b,core):
 new=list(b);keys=new+core
 groups=np.array([b[n][2] if n in b else g[n] for n in keys])
 act=np.array(['spiral' in n for n in keys])
 meshes=[asmesh(b[n][0]) if n in b else ck.t[n] for n in keys]
 for n,m in zip(new,meshes):assert m.is_volume,n
 bvs=[fm(m)for m in meshes]
 boxes=np.array([m.bounds for m in meshes]);c0=boxes.mean(1);e0=np.ptp(boxes,axis=1)/2
 I,J=np.where(np.triu((groups[:len(new),None]!=groups[None,:])|act[None,:],1))
 print('broad pairs',len(I),'spirals',sum(act[J]),'links',sum(J<len(new)),flush=True)
 return keys,groups,act,bvs,c0,e0,I,J
def runmotion(ck,g,b,core,nmax=None):
 keys,G8,act,B,c0,e0,i,j=profile(ck,g,b,core)
 angles=samples();ref=list(csv.DictReader(open(R7/'case-swing.csv')))
 hist=Counter();lines=[];alerts=[];seam=[];worst=[2];stats=[]
 for iq,q in enumerate(angles[:nmax]):
  Tq=frames(q)[G8];R=Tq[:,:3,:3];p=Tq[:,:3,3];changed={}
  for k in np.flatnonzero(act):
   m=int(keys[k][1]);t=j7.spiral(m,q[m-2],N=360);B[k]=fm(t);changed[k]=t
   c0[k]=t.bounds.mean(0);e0[k]=t.extents/2
  c=(R@c0[:,:,None])[:,:,0]+p;e=(abs(R)@e0[:,:,None])[:,:,0]
  sup=np.max(abs(c[i]-c[j])-e[i]-e[j],axis=1)
  ok=np.flatnonzero((sup<=1e-6)|(act[j]&(sup<1.0)))
  closest=[1.,''];contacts=set();bad=[];tests=0;dyn=0;mem={}
  def get(k):
   if k not in mem:mem[k]=obj(B[k],p[k],R[k])
   return mem[k]
  for u,v in zip(i[ok],j[ok]):
   n,k=keys[u],keys[v];tests+=1
   if act[v]:
    dyn+=1;z=gap(get(u),get(v))
    if z<closest[0]:closest=[z,n+' '+k]
    if z>tol:continue
   elif not fcl.collide(get(u),get(v),fcl.CollisionRequest(),fcl.CollisionResult()):continue
   if n.startswith('piece3_')and k.startswith('piece4_')or k.startswith('piece3_')and n.startswith('piece4_'):
    contacts.add(' '.join(sorted(['skin'+h[5]+'_'+str(int(h.endswith('pos'))) for h in (n,k)]))); continue
   m=b[n][0];w=b[k][0] if k in b else solid(changed[v]) if v in changed else ck.mesh(k)
   # Retain FCL contacts separately from actual overlap.
   mat=np.linalg.inv(Tq[u])@Tq[v];z=(m^w.transform(mat[:3])).volume()
   alerts.append([iq,n,k,z,int(abs(z)>tol)])
   if abs(z)>tol:bad.append(n+' '+k)
  expected=set(filter(None,ref[iq]['hit'].split(';')))
  if expected!=contacts:seam.append([iq,';'.join(sorted(expected-contacts)),';'.join(sorted(contacts-expected))])
  hist.update(contacts)
  if closest[0]<worst[0]:worst=closest+[iq]
  lines.append([iq,*q,len(i),tests,dyn,*closest,len(expected),len(contacts),int(contacts==expected),len(bad),';'.join(bad)])
  if iq in (0,15,99,299,499,704):print(iq,len(alerts),len(seam),hist,worst,flush=True)
 if nmax:return
 save('motion','iq mcp_deg side_deg pip_deg dip_deg broad_pairs narrow_pairs live_flex_pairs min_flex_1mm pair seam_A07 seam_A08 same_seam extra_hit_count extra_pairs',lines)
 save('exceptions','iq part_a part_b overlap_mm3 exceed',alerts)
 save('seam_diff','iq missing_from_a08 new_in_a08',seam)
if __name__=='__main__':
 ck,g,b,core=start()
 if 'delta'in sys.argv:equivalent(ck,g,b,core);static(ck,g,b,core)
 else:runmotion(ck,g,b,core,16 if 'trial'in sys.argv else None)
