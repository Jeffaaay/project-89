"""Standalone late palm support study. All lengths mm; negative Z enters from the underside."""
from pathlib import Path
import sys,os,json,csv
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
D9=OUT.parent
sys.path[:0]=[str(D9),str(D9.parents[0]/'r27deps')]
import install9 as a
import numpy as np
s=a.s
def save(stem,head,rows):
 with open(OUT/(stem+'.csv'),'w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def setup():
 r=a.start();tail=next(x for x in r if x['id']==255);core0=tail['fixed']+tail['moving'];lines=a.conductors()(core0)
 assert len(core0)==259 and len(lines)==52 and len(set(core0+lines))==311
 x=np.load(a.A/'shell7.npz')
 sets=[['case0_socket'+str(i),'case0_fix'+str(i)]for i in (0,1)]
 for n in sum(sets,[]):s.Z[n]=x
 if s.V('L1_stator').is_empty():
  # Envelop the non-manifold old stator mesh in a closed circumscribing radius-7 blank for these seat checks.
  st=s.tm.creation.cylinder(radius=7./np.cos(np.pi/180),height=7.42,sections=180)
  st.apply_transform(s.tm.transformations.rotation_matrix(np.pi/2,[0.,1.,0.]))
  st.apply_translation([-47.21,0.,-1.2]);s.M['L1_stator']=st
 a.invalidate();os.chdir(OUT)
 return core0,lines,sets
def row(i,name,mov,fixed,delta=(0.,0.,-20.),path='slide'):
 return dict(id=i,label=name,moving=mov.copy(),fixed=fixed.copy(),start=list(delta),path=path)
def trial():
 core,lines,sets=setup()
 allnames=sum(sets,[])
 rec=[];hits=[];plan=[]
 def check(tag,u,kind,h=.025):
  vv,cnt,n=s.shift(u,h,False)
  bad=[x for x in vv if x[-1]in ('blocked','unresolved')]
  rec.append([tag,u['id'],kind,len(u['moving']),len(u['fixed']),h,n,cnt,len(vv),len(bad)])
  hits.extend([[tag,kind,*v]for v in vv])
  print(rec[-1],bad[:1],flush=True)
 for i,m in enumerate(sets):plan.append(row(255.1+i/10,'precoat palm seat '+str(i),[m[1]],[m[0]],(0.,0.,0.),'preformed'))
 for test,order in [('split',sets),('reverse',sets[::-1]),('joint',[allnames])]:
  fixed=core.copy()
  for i,m in enumerate(order):
   q=row(round(255.3+i/10,1),'install palm shoe '+str(i),m,fixed)
   check(test,q,'body');check(test,{**q,'fixed':lines},'Cu')
   if test=='split':plan.append(q)
   fixed=fixed+m
 (OUT/'steps.json').write_text(json.dumps(plan,indent=1))
 print('steps',[(x['id'],len(x['moving']),len(x['fixed']))for x in plan],flush=True)
 for i,v in enumerate([(0,0,20),(0,-20,0),(0,20,0),(-20,0,0),(20,0,0)]):
  check('wrong',row(i,'alternative',allnames,core+lines,v),'both',.1)
 save('paths','trial stage role moving fixed step_mm stations narrow_pairs contact_pairs fail_pairs',rec)
 save('path_hits','trial role stage moved fixed samples first last max_volume_mm3 at_mm resolution',hits)
 stat=[];bonds=[];prior=core+lines
 for n in allnames:
  for k in prior:
   c=s.bb(n);d=s.bb(k)
   if np.min(np.minimum(c[1],d[1])-np.maximum(c[0],d[0]))<-.00001:continue
   assert not s.V(k).is_empty() and not s.V(n).is_empty(),(n,k)
   v=(s.V(n)^s.V(k)).volume()
   stat.append([n,k,v,int(abs(v)>1.e-7)])
   for z in (-.001,.001):
    w=(s.V(n).translate([0,0,z])^s.V(k)).volume()
    if w>1.e-7:bonds.append([n,k,z,w/.001])
  prior.append(n)
 print('static',stat,'bonds',bonds)
 save('static','seat other volume_mm3 hit',stat)
 save('contact','seat other dz_mm area_mm2',bonds)
if __name__=='__main__':trial()
