from body8 import *
import csv,time
class Rig8:
 def __init__(self,anc=False):
  ck,gr,b,rows=assembly8(True,anc)
  self.ints=core8(ck)
  self.core=ck;self.parts=b;self.gr=gr
  self.shape={};self.T={};self.bb={};self.ticks=[];self.bad=[]
  self.V={};self.graph={}
  for k in self.ints:
   self.shape[k]=ck.mesh(k);self.bb[k]=ck.bs[k];self.T[k]=fm(ck.t[k])
  for k,(m,*_) in b.items():self.attach(k,m)
  self.added=list(b)
 def attach(self,n,m):
  self.shape[n]=m
  t=asmesh(m);self.bb[n]=t.bounds;self.T[n]=fm(t);self.V.pop(n,None)
 def obj(self,k):
  if k not in self.V:self.V[k]=obj(self.T[k])
  return self.V[k]
 def plate(self,name,d,other,ds=.05,dist=21,run='',offset=(0,0,0),stop=False):
  pts=np.arange(ds,dist+.00001,ds)
  step=pts[:,None]*np.array(d)[None,:]+np.array(offset)
  a=self.bb[name]
  l=a[0]+step;h=a[1]+step;Q=fcl.CollisionRequest()
  count=0;bad=[]
  for k in other:
   b=self.bb[k];i=np.where(np.min(np.minimum(h,b[1])-np.maximum(l,b[0]),axis=1)>1.e-7)[0]
   if not len(i):continue
   against=self.obj(k)
   for j in i:
    count+=1
    if not fcl.collide(obj(self.T[name],step[j]),against,Q,fcl.CollisionResult()):continue
    vv=self.shape[name].translate(step[j])^self.shape[k]
    if abs(vv.volume())>1e-7:
     bad.append([run,name,k,float(pts[j]),vv.volume()]);break
   if bad and stop:break
  self.ticks.append([run,name,*d,ds,len(pts),len(other),count,len(bad)])
  self.bad+=bad
  return bad
 def static(self):
  # all 3D volume candidates including containment. Independent of the surface queries.
  pairs=[]
  for j,k in enumerate(self.added):
   for u in self.ints+self.added[:j]:
    if near(self.bb[k],self.bb[u])<=1e-8:continue
    if self.shape[u].is_empty():
     if u=='L1_stator':continue
     raise ValueError(u)
    v=(self.shape[k]^self.shape[u])
    assert v.status()==md.Error.NoError
    pairs.append([k,u,v.volume(),int(v.volume()>1e-7)])
  return pairs
 def motion(self,ds=.05,steps=(255,256,257,258)):
  past=self.ints.copy()
  for i in steps:
   grp=[k for k,m in self.parts.items()if m[-1]==i]
   for k in grp:
    m,c,g,d,st=self.parts[k];bad=self.plate(k,d,past,ds,20,'s'+str(st))
    print('pose',k,d,self.ticks[-1][-2:],bad[:3],flush=True)
   past+=grp
 def singlepad(self):
  side=self.parts
  pre=self.ints+[k for k in side if not k.startswith('pulp')]
  self.attach('WholePad',solid(S[5]))
  for a in [0,15,30,45,60,75,90,105,120,135,150,-15,-30]:
   v=rot('y',a)[:,0]
   hit=self.plate('WholePad',v,pre,.10,35,'undivided')
   print('pad',a,len(hit),hit[:2],flush=True)
 def export(self,stem):
  write8(stem,'test panel dx dy dz step_mm offsets obstacles narrow_pairs hits',self.ticks)
  write8(stem+'_fail','test panel obstruction shift_mm volume_mm3',self.bad)
if __name__=='__main__':
 test='test' in sys.argv
 a=Rig8('anchor' in sys.argv)
 q=a.static()
 print('volume',len(q),[r for r in q if r[-1]],flush=True)
 if 'pad' in sys.argv:a.singlepad()
 a.motion(.1 if test else .05)
 a.export('probe_path' if test else 'path')
 write8('probe_seated'if test else 'seated','panel peer mm3 hit',q)
