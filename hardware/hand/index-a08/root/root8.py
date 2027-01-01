"""Rigid shell trials. Run python -B root8.py with A07 dependencies."""
from pathlib import Path
import os,sys,json,csv
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
a07=here.parents[1]/'A07'
sys.path[:0]=[str(a07),str(a07.parent/'r27deps')]
os.chdir(a07)
from fitLids import *
def load():
 os.chdir(a07);ck,_=model(); imported('sleeve7');imported('lidparts');ck=Scan()
 core=[n for n in ck.t if not n.startswith(('skin','lid1_','lid2_08','lid2_09','lid2_10'))and n!='case4_forkSocket']
 s1=ck.mesh('skin1_0')+ck.mesh('skin1_1')
 s2=(ck.mesh('skin2_0')+ck.mesh('skin2_1'))^rect(-8,10,-14,14,-14,14)
 os.chdir(here)
 return ck,core,{1:s1,2:s2}
def sweep(ck,mesh,against,dr,h=.25,T=20):
 a=asmesh(mesh);aa=a.bounds;A=fm(a);fails=[];count=0
 dis=np.arange(h,T+.00001,h)[:,None]*np.array(dr)
 for n in against:
  bb=ck.bs[n];d=np.min(np.minimum(bb[1],aa[1]+dis)-np.maximum(bb[0],aa[0]+dis),axis=1)
  if not (d>1e-6).any():continue
  B=ck.bv(n)
  for k in np.flatnonzero(d>1e-6):
   count+=1
   if not fcl.collide(obj(A,dis[k]),B,fcl.CollisionRequest(),fcl.CollisionResult()):continue
   b=mesh.translate(dis[k])^ck.mesh(n);z=b.volume()
   if abs(z)>1e-7:
    fails.append([n,round(float((k+1)*h),4),round(float(z),8),np.round(b.bounding_box(),4).tolist()])

    break
 return count,fails
def split(s,lo=-6.4):
 cut=rect(-9.08,-5.18,lo,0,-6.35,4.65)
 zpos=rect(-23,11,0,15,-13,13)+cut
 q=s^zpos;p=s-zpos
 return p,q
def build(S):
 pcs={};data={}
 for i,u in S.items():
  p,q=split(u)
  for j,b in enumerate((p,q)):
   n='root%d_'%i+('neg' if j==0 else 'pos')
   t=asmesh(b);m=solid(t);print(n,t.is_volume,t.volume,m.volume(),m.volume()-b.volume(),len(b.decompose()),flush=True)
   pcs[n]=m
   data[n+'_v']=np.array(t.vertices)
   data[n+'_f']=np.array(t.faces)
   data[n+'_info']=[n,'skin',i,'fixed',[0,(-1 if j==0 else 1),0],255+j]
 return pcs,data
def export(pcs,data):
 js=[data[n+'_info']for n in pcs]
 np.savez(here/'root8.npz',**{k:v for k,v in data.items()if not k.endswith('_info')})
 (here/'root8.json').write_text(json.dumps(js,indent=1))
def anchors(ck,pcs):
 # Units mm. Integral bosses overlap the shell by ~35 um before boolean union.
 # 70 um end bond goes directly onto ARM2_elbow, within the same motion group.
 dims=[(-12.,-9.4,-8.05,-7.64,-7.57),(-7.25,-5.50,-7.85,-7.64,-7.57),(-8.05,-7.15,-5.35,-6.49,-6.56)]
 bonds={};seats={};out=pcs.copy()
 for i,(x,z,a,u,v) in enumerate(dims):
  n='root1_'+('neg'if i<2 else 'pos')
  seat=rect(x,z,min(a,u),max(a,u),-3.5,-1.7)
  bond=rect(x,z,min(v,u),max(v,u),-3.5,-1.7)
  seats['seat'+str(i)]=seat-pcs[n];bonds['bond'+str(i)]=bond
  out[n]=out[n]+seat
  print('boss',i,'intersection',round((seat^pcs[n]).volume(),8),'face',round((z-x)*1.8,3),'check seat',round(gap(obj(fm(asmesh(seat))),ck.bv('ARM2_elbow')),6),'bond',round(gap(obj(fm(asmesh(bond))),ck.bv('ARM2_elbow')),6))
 for n,m in out.items():
  print(n,'lumps',[(round(j.volume(),8))for j in m.decompose()][:8],'delta',round(m.volume()-solid(asmesh(m)).volume(),10))
 return out,seats,bonds
def register(ck,n,m):
 ck.m[n]=m;ck.t[n]=asmesh(m);ck.bs[n]=ck.t[n].bounds;ck.a.pop(n,None)
def finalize(ck,core,S):
 pcs,d=build(S);export(pcs,d);out,seats,bonds=anchors(ck,pcs)
 add={**seats,**bonds}
 data={};desc=[]
 for k,p in add.items():
  pos=k.endswith('2');n='root1_'+k
  t=asmesh(p)
  data[n+'_v']=t.vertices;data[n+'_f']=t.faces
  assert t.is_volume and abs(solid(t).volume()-p.volume())<1e-7
  desc.append([n,'adh' if 'bond'in k else 'skin',1,'fixed',[0,1 if pos else -1,0],256 if pos else 255])
 np.savez(here/'root8_anchor.npz',**data)
 (here/'root8_anchor.json').write_text(json.dumps(desc,indent=1))
 print('additives',(sum(k.volume()for k in seats.values()),sum(k.volume()for k in bonds.values())),flush=True)
 with open(here/'path.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['test','object','direction_y','increment_mm','pair_positions','hit_count','details'])
  ids=[];ct=0;events=[]
  allp={**out,**bonds}
  for n,m in allp.items():
   register(ck,n,m)
   for k in core+ids:
    b=ck.bs[n];q=ck.bs[k]
    if np.min(np.minimum(b[1],q[1])-np.maximum(b[0],q[0]))<1e-6:continue
    ct+=1;z=(m^ck.mesh(k)).volume()
    if abs(z)>1e-7:events.append([n,k,z])
   ids.append(n)
  w.writerow(['final','all',0,0,ct,len(events),json.dumps(events)])
  for i,s in S.items():
   n='root%d_'%i
   a=pcs[n+'neg']+pcs[n+'pos'];dev=[s.volume(),a.volume(),(s-a).volume(),(a-s).volume()]
   w.writerow(['volume',n,0,0,1,int(max(abs(z)for z in dev[2:])>1e-7),json.dumps(dev)])
  def test(tag,name,m,obstacles,y,h):
   count,errors=sweep(ck,m,obstacles,[0,y,0],h)
   w.writerow([tag,name,y,h,count,len(errors),json.dumps(errors)]);f.flush()
  done=[]
  for z,face in [(-1,'neg'),(1,'pos')]:
   a='root1_'+face;b='root2_'+face
   for n in [a,b]:test('sequential',n,allp[n],[a if n==b else b],z,.025)
   parallel=[a,b]+(['bond0','bond1'] if z<0 else ['bond2'])
   for n in parallel:test('together',n,allp[n],core+done,z,.025)
   done+=parallel
  for i,s in S.items():
   for z in [-1,1]:test('simple',str(i),s.trim_by_plane([0,z,0],0),core,z,.10)
  for x in [-.20,-.1,-.05,-.025,.025,.05,.1,.2]:
   for face in ['neg','pos']:
    a='root1_'+face;b='root2_'+face;u=out[a].translate([0,x,0])^out[b]
    w.writerow(['sync',face,x,0,1,int(abs(u.volume())>1e-7),str(u.volume())])
 return pcs,add
if __name__=='__main__':
 ck,core,S=load();pcs,add=finalize(ck,core,S)
