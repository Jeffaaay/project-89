from close7 import *
def cut():
 ck,gr=assembled()
 p={}
 g={};dirs={}
 for i in range(1,5):
  shell=ck.mesh(f'skin{i}_0')+ck.mesh(f'skin{i}_1')
  if i==4:shell=(shell+ck.mesh('case4_forkSocket'))+ck.mesh('tip5')
  for j,(a,b,axis) in enumerate([[(-30,-7.54,1),(-7.54,8,2)],[(-8,10,2),(27.6,45,1)],[(30,51.5,1),(57.7,75,1)],[(60,95,1)]][i-1]):
   body=shell^rect(a,b,-13,13,-13,13)
   for k in [-1,1]:
    bounds=[a,b,-13,13,-13,13];bounds[axis*2:axis*2+2]=sorted([0,13*k])
    z=body^rect(*bounds);key=f'panel{i}_{j}_{int(k>0)}'
    p[key]=asmesh(z);g[key]=i;dirs[key]=np.eye(3)[axis]*k
    print(key,len(z.decompose()),round(z.volume(),3),flush=True)
 save7('panels',p,g,dict.fromkeys(p,'skin'))
 return p,g,dirs
def slide(ck,group,vec,prev,step=.08):
 fail=[];count=0;d0=.05
 for n,k in itertools.product(group,prev):
  aa=ck.bs[n];bb=ck.bs[k];p0=np.arange(step,19.01,step)
  offs=p0[:,None]*np.array(vec)
  filt=np.min(np.minimum(bb[1],aa[1]+offs)-np.maximum(bb[0],aa[0]+offs),axis=1)>1e-6
  if not filt.any():continue
  A=fm(ck.t[n]);B=ck.bv(k)
  for ix in np.flatnonzero(filt)[::-1]:
   shift=offs[ix]
   count+=1
   if not fcl.collide(obj(A,shift),B,fcl.CollisionRequest(),fcl.CollisionResult()):continue
   v=(ck.mesh(n).translate(shift)^ck.mesh(k)).volume()
   if abs(v)>1e-7:
    fail.append((n,k,round(p0[ix],3),round(v,6)));break
 return count,fail
if __name__=='__main__':
 p,g,dirs=cut()
 X7.clear();G7.clear();C7.clear();rot7.clear()
 ck,gr=model()
 imported('panels');ck=Scan()
 tests=[]
 core=[n for n in ck.t if n not in p and n!='case4_forkSocket']
 for n,l in dirs.items():
  ct,fail=slide(ck,[n],l,core+list(set(p)-{n}),.1)
  print('slide',n,l,ct,len(fail),fail[:4],flush=True);tests.append([n,ct,fail])
 json.dump(tests,open('panel-check.json','w'))
