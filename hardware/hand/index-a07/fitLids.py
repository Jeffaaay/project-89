"""Local seam-only trials. python -B fitLids.py. Never writes the input meshes."""
from motion7 import *
import itertools,csv,math
def make():
 ck,_=model()
 imported('panels');imported('sleeve7');add7('tip5','rubber',4,S[5])
 ck=Scan()
 stock={n:ck.mesh(n)for n in ck.t if n.startswith('panel')}
 core=[k for k in ck.t if not k.startswith(('panel','skin','tip'))and k!='case4_forkSocket']
 groups={'root':['1_0','1_1','2_0'],'pip':['2_1','3_0'],'tip':['3_1','4_0']}
 # Adjacent panels held on a common fixture with no mutual relative motion.
 # Only mount lines and split orientation change. No thinning, offset or relief.
 geo={}
 for grp,parts0 in groups.items():
  geo[grp]={}
  for key in parts0:
   p,q=[stock['panel'+key+'_'+str(i)]for i in range(2)]
   u=p+q
   print(key,p.volume(),q.volume(),u.volume(),u.status(),flush=True)
   geo[grp][key]=u
 geo['nativeTip']={n:ck.mesh(n) for n in ['skin4_0','skin4_1','tip5','case4_forkSocket']}
 geo['nativeTip']['3_1']=geo['tip']['3_1']
 geo['nativeRoot']={n:ck.mesh(n) for n in ['skin1_0','skin1_1']}
 geo['nativeRoot']['2_0']=geo['root']['2_0']
 return ck,core,geo
def normal(deg):
 a=math.radians(deg)
 return np.round([0.,math.cos(a),math.sin(a)],12)
def screen(ck,core,geo,write,grp,az,sec,h,trial,origin=0.):
 events=[];nchecks=0;nseg=0;deps=[];dv=0.;nv=0;ns=0
 p0=np.arange(h,20.0001,h)
 for piece,body in geo[grp].items():
  rem=0
  for i in range(sec):
   ang=az+i*360/sec
   if sec==2:bs=[normal(ang)]
   else:bs=[normal(ang-90+180/sec),normal(ang+90-180/sec)]
   q=body
   for b in bs:q=q.trim_by_plane(b,origin*(1 if i==0 else -1))
   if q.is_empty():continue
   nseg+=1
   if q.status()!=md.Error.NoError:raise ValueError(piece)
   rem+=q.volume()
   nv+=len([c for c in q.decompose()if c.volume()>1.e-7])
   ns+=len(q.decompose())
   v=normal(ang);offs=p0[:,None]*v
   t=asmesh(q);aa=t.bounds;A=fm(t)
   for k in core:
    bb=ck.bs[k]
    if min(aa[1,0]-bb[0,0],bb[1,0]-aa[0,0])<1e-6:continue
    ok=np.min(np.minimum(bb[1],aa[1]+offs)-np.maximum(bb[0],aa[0]+offs),axis=1)>1e-6
    if not ok.any():continue
    B=ck.bv(k)
    for ix in np.flatnonzero(ok)[::-1]:
     nchecks+=1
     if not fcl.collide(obj(A,offs[ix]),B,fcl.CollisionRequest(),fcl.CollisionResult()):continue
     vol=(q.translate(offs[ix])^ck.mesh(k)).volume()
     if abs(vol)>1.e-7:
      events.append([piece,ang,k,round(float(p0[ix]),5),round(vol,8)]);break
  dv+=abs(body.volume()-rem)
 row=[trial,grp,origin,az,sec,h,len(p0),nseg,nv,ns,nchecks,dv,len(events),int(not events and dv<1e-5),json.dumps(events)]
 print(*row[:13],events[:3],flush=True)
 write(row);return row
def timing(ck,geo,write,h):
 r=json.load(open('mech/sequence-cofeed-staged.json'))
 fresh={}
 for p,u in geo['root'].items():
  for side in [0,1]:
   n='W'+p+str(side);q=u.trim_by_plane([0,-1 if side==0 else 1,0],0.)
   ck.t[n]=asmesh(q);ck.bs[n]=ck.t[n].bounds;ck.m[n]=q;fresh[n]=fm(ck.t[n])
 inserts={};remaining={}
 for piece,g in geo['root'].items():
  l=-5.45 if piece=='1_0' else -6.4
  pocket=rect(-9.08,-5.18,l,0,-6.35,4.65)
  q=g^pocket;remaining[piece]=g-pocket
  n='patch'+piece
  ck.t[n]=asmesh(q);ck.bs[n]=ck.t[n].bounds;ck.m[n]=q;fresh[n]=fm(ck.t[n]);inserts[n]=q
  write(['cut',piece,l,0,0,0,0,1,len([p for p in q.decompose()if p.volume()>1e-7]),len(q.decompose()),0,abs(remaining[piece].volume()+q.volume()-g.volume()),0,1,str(q.volume())])
 geo['remainder']=remaining
 screen(ck,core+list(inserts),geo,write,'remainder',0,2,.05,'outside')
 for a in fresh:
  for j,motion in [('late',None),('bus',232),('finger',233),('elbow',234),('post',251)]:
   if a.startswith('W') and a[-1]=='1' and motion:continue
   if not motion:continue
   if a.startswith('patch') and j not in ('bus','elbow'):continue
   steps=[]
   for d in r:
    if d['id']<motion or d['path']=='preformed':continue
    if d['id']>motion and 'L1_inputAxis'not in d['fixed']:continue
    against=(d['fixed'] if d['id']==motion else d['moving']).copy()
    if a in ('patch1_1','patch2_0') and d['id']==234 and motion==234:against.append('patch1_0')
    steps.append((d['id'],against,np.sign(d['start'])*(1 if d['id']==motion else -1)))
   fail=[];c=0
   for i,p,v in steps:
    for k in p:
     x=ck.bs[k];y=ck.bs[a]
     if x[0,0]>y[1,0] or x[1,0]<y[0,0]:continue
     offs=np.arange(h,20.01,h)[:,None]*v
     ok=np.min(np.minimum(x[1],y[1]+offs)-np.maximum(x[0],y[0]+offs),axis=1)>1e-6
     for z in np.flatnonzero(ok)[::-1]:
      c+=1
      if fcl.collide(obj(fresh[a],offs[z]),ck.bv(k),fcl.CollisionRequest(),fcl.CollisionResult()):
       vol=(ck.mesh(a).translate(offs[z])^ck.mesh(k)).volume()
       if vol>1e-7:
        fail.append([i,k,round(float((z+1)*h),3),vol]);break
   print(a,j,c,fail,flush=True)
   write(['timing',a,j,motion,0,h,len(steps),1,1,1,c,0,len(fail),int(not fail),json.dumps(fail)])
def release(ck,core,geo,write):
 # Names correspond to separate connected positive-volume lumps. Signed voids and
 # slivers belonging to one source are kept with that source's largest lump.
 info=[];vertices={};tc={};pc={};released={};references={};source={}
 for j in range(1,5):
  references[j]=sum(ck.mesh('skin%d_%d'%(j,s)).volume() for s in (0,1))
 references[4]+=ck.mesh('case4_forkSocket').volume()+ck.mesh('tip5').volume()
 def keep(body,group,label,v,step):
  if body.is_empty():return
  lumps=sorted(body.decompose(),key=lambda o:o.volume(),reverse=True)
  main=[u for u in lumps if u.volume()>1.e-7]
  if not main:
   assert abs(body.volume())<1.e-7;return
  for i,u in enumerate(main):
   n=('pad' if label=='tip5' else 'lid')+str(group)+'_%02d'%(len(info)+1)
   segments=[u]+(lumps[len(main):]if not i else [])
   t=tm.util.concatenate([asmesh(p) for p in segments]);s=solid(t)
   assert s.status()==md.Error.NoError,(n,s.status())
   key='rubber'if label=='tip5'else 'skin'
   vertices[n+'_v']=np.array(t.vertices);vertices[n+'_f']=np.array(t.faces)
   info.append([n,key,group,'fixed',v,step]);released[n]=s;source[n]=label
   ck.t[n]=t;ck.m[n]=s;ck.bs[n]=t.bounds
 for piece,u in geo['root'].items():
  group=int(piece[0]);minus=-5.45 if piece=='1_0'else -6.4
  p=rect(-9.08,-5.18,minus,0,-6.35,4.65)
  keep(u^p,group,'insert'+piece,[0,-1,0],232)
  for idx,sign in enumerate((-1,1)):
   v=[0,sign,0];keep(u.trim_by_plane(v,0)-p,group,'root'+piece,v,255+idx)
 for tag,step in [('pip',257),('nativeTip',259)]:
  for label,u in geo[tag].items():
   group=int(label[0])if label[0].isdigit()else 4
   for idx,sign in enumerate((-1,1)):
    v=[0,0,sign]
    if label.startswith('skin4_'):
     if not label.endswith(str(idx)):continue
     split=u
    else:split=u.trim_by_plane(v,0)
    keep(split,group,label,v,step+idx)
 np.savez('lidparts.npz',**vertices)
 Path('lidparts.json').write_text(json.dumps(info,indent=1))
 print('export',len(info),flush=True)
 for group,ref in references.items():
  names=[n for n,c,g,*_ in info if g==group];vol=sum(released[n].volume()for n in names)
  print('volume',group,ref,vol,vol-ref,flush=True)
  write(['volume',group,0,0,0,0,0,len(names),len(names),0,0,vol-ref,0,int(abs(vol-ref)<1e-6),json.dumps([ref,vol,names])])
 static=[];skip=[];station={s:[n for n,c,g,r,v,step in info if step==s]for s in [232,255,256,257,258,259,260]}
 A={n:fm(ck.t[n])for n in released}
 def check(n,obstacles,v,step):
  count=0;hits=[];aa=ck.bs[n];d=np.arange(.05,20.01,.05)[:,None]*np.array(v if v is not None else [0,0,0])
  for b in obstacles:
   bb=ck.bs[b]
   if min(aa[1,0]-bb[0,0],bb[1,0]-aa[0,0])<1e-6:continue
   joint=np.minimum(aa[1],bb[1])-np.maximum(aa[0],bb[0])
   if min(joint)>1e-6 and (n,b) not in skip and (b,n) not in skip:
    skip.append((n,b))
    if fcl.collide(obj(A[n]),ck.bv(b),fcl.CollisionRequest(),fcl.CollisionResult()):
     z=(released[n]^ck.mesh(b)).volume()
     if abs(z)>1.e-7:static.append([n,b,z])
   if v is None:continue
   ids=np.flatnonzero(np.min(np.minimum(bb[1],aa[1]+d)-np.maximum(bb[0],aa[0]+d),axis=1)>1e-6)
   for j in ids[::-1]:
    count+=1
    if fcl.collide(obj(A[n],d[j]),ck.bv(b),fcl.CollisionRequest(),fcl.CollisionResult()):
     z=(released[n].translate(d[j])^ck.mesh(b)).volume()
     if abs(z)>1e-7:
      hits.append([n,b,round(float(.05*(j+1)),4),z,step]);break
  return count,hits
 r=json.load(open('mech/sequence-cofeed-staged.json'))
 for n,kind,g,role,v,step in info:
  count=0;failures=[]
  if step==232:
   for d in r:
    if d['id']<232 or d['path']=='preformed' or 'L1_inputAxis' not in d['fixed']:continue
    a=1 if d['id']==232 else -1
    c,b=check(n,d['fixed'] if a==1 else d['moving'],a*np.sign(d['start']),d['id']);count+=c;failures+=b
   c,b=check(n,[o for o in core if o.startswith('case')],[0,0,1],step)
   count+=c;failures+=b
  else:
   c,b=check(n,core+[m for s in station if s<step for m in station[s]],v,step)
   count+=c;failures+=b
  check(n,[m for m in core+station[step] if m!=n],None,step)
  write(['release',n,source[n],step,0,.05,400,1,1,1,count,0,len(failures),int(not failures),json.dumps(failures)])
  if failures:print(n,failures,flush=True)
 print('static',len(skip),static,flush=True)
 write(['static','all',0,0,0,0,0,0,0,0,len(skip),0,len(static),int(not static),json.dumps(static)])
if __name__=='__main__':
 ck,core,geo=make()
 with open('fitLids.csv','w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow('phase group y_split_mm azimuth_deg sectors increment_mm offsets_per_insert segments separated_solids_gt1e-7 all_solids tested_pairs_offsets volume_delta_mm3 hits pass events'.split())
  def write(r):w.writerow(r);f.flush()
  release(ck,core,geo,write)
  timing(ck,geo,write,.05)
  screen(ck,core,geo,write,'nativeTip',90,2,.05,'fixture')
  for y in [-7.65,-7.4,-7.15,-6.8,-6.55,-6.45,-6.22,-6.,-5.8,-5.5,-5.,-4.6,-4.,-3.,-2.,-1.,0.,1.]:
   screen(ck,core,geo,write,'root',0,2,.25,'shift',y)
  for grp in ['pip','tip','root']:
   trials=[]
   for sec,angles in [(2,[90,0,45,135]),(4,[45,0,22.5,67.5])]:
    for az in angles:trials.append(screen(ck,core,geo,write,grp,az,sec,.25,'initial'))
   good=[r for r in trials if r[-2]]
   if good:
    az,sec=min(good,key=lambda r:(r[8],r[4]))[3:5]
    screen(ck,core,geo,write,grp,az,sec,.05,'repeat')
