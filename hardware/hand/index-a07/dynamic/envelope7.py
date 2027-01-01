# Dynamic spool geometry countercheck using a deliberately enlarged annulus independent of the rod solve.
from local7 import *
from pathlib import Path
import hashlib
D7=D.parent
C=np.array([-31.,0.,-1.2])
def tr(a,d):return R.from_euler(a,d,degrees=True).as_matrix()
def T(r,p):return np.vstack([np.column_stack([r,p-r@p]),[0,0,0,1]])
def frames(q):
 a=[np.eye(4)]
 for i,d in enumerate(q):a.append(a[-1]@T(tr('z'if i==1 else 'y',d),piv[i]))
 a.append(T(tr('y',q[0]),C))
 z=tr('y',-15)[:,2]*2.65;a.append(np.eye(4));a[-1][:3,3]=a[1][:3,:3]@z-z
 for i,p in enumerate([C,*piv[1:]]):
  h=a[[0,2,2,3][i]]
  for f in (0,1):
   ctr=p+np.array([[0,0,4.65],[0,3.4,0],[0,0,3.4],[0,0,3.4]])[i]*f
   a.append(h@T(tr('x',q[i]*([20,13,13,13]if f else [-104,-52,-52,-52])[i]),ctr))
 return np.array(a)
def model(inflate=True):
 raw=dict(M);grp=dict(G)
 for name in ['fixed','mech/delta','electronics/mcp','shell7','feed7']:
  path=D7/(name+'.npz')
  if not path.is_file():continue
  source=np.load(path)
  for n,c,g,r,*_ in json.load(open(D7/(name+'.json'))):
   raw[n]=tm.Trimesh(source[n+"_v"],source[n+"_f"],process=False)
   grp[n]=(7+2*['L1','L3','L4','L5'].index(n[:2])+int(r=='worm') if r in ('worm','rotor') else 5 if r=='crank' else 6 if r=='rod' else g)
 legacy=np.load(B/'flex/flex.npz')
 for n in ('B1_neck','B1_neck_pad'):
  raw[n]=readmesh(legacy,n);grp[n]=1
 if inflate:
  for k in centers:raw[f'F{k}_spiral']=annular(k,centers[k],2.74,{2:5.66,3:5.60,4:5.93}[k],1.52)
 return raw,grp
def go():
 Z,grp=model()
 keys=list(Z);G=np.array([grp[n]for n in keys])
 a,b=np.array([(i,j)for i,n in enumerate(keys)if 'spiral'in n for j,k in enumerate(keys)if not k.startswith(n[:3])and('spiral'not in k or j<i)]).T
 box=np.array([Z[n].bounds for n in keys]);centroid=box.mean(1);radius=box[:,1]-centroid
 BVs=[fm(Z[n])for n in keys]
 bounds=np.array([[-60,90],[-40,40],[-60,120],[-60,90]])
 samples=qmc.Sobol(4,scramble=True,seed=1701).random_base2(7)*np.ptp(bounds,axis=1)+bounds[:,0]
 Q=np.vstack([np.array(list(itertools.product(*bounds.tolist()))),samples])
 out=[]
 for idx,q in enumerate(Q):
  H=frames(q)[G];r=H[:,:3,:3];p=H[:,:3,3]
  ctr=(r@centroid[...,None])[...,0]+p;ext=(np.abs(r)@radius[...,None])[...,0]
  close=np.flatnonzero(np.max(abs(ctr[a]-ctr[b])-ext[a]-ext[b],axis=1)<.105)
  O={}
  def ob(n):
   if n not in O:O[n]=obj(BVs[n],p[n],r[n])
   return O[n]
  gaps=[(gap(ob(i),ob(j)),keys[i],keys[j])for i,j in zip(a[close],b[close])]
  min0=min(gaps)
  bad=[row for row in gaps if row[0]<1e-6]
  out.append([idx,*q,len(keys),len(a),len(close),*min0,len(bad),str(bad)])
 print('poses',len(Q),'parts',len(keys),'pairs',len(a),'closed',sum(r[7]for r in out),'worst',min(out,key=lambda r:r[8]),'bad',sum(r[-2]>0 for r in out))
 table('envelope7.csv','idx pitch yaw pip dip parts pairs tested gap_mm part other nhit hit',out)
def outer():
 W=B.parent/'r26verify/motion/wuji'
 S=[]
 for j,n in enumerate(['wrist','proximal','proximal_abd','middle']):
  o=tm.load_mesh(W/'meshes/left'/('l_wrist.STL'if not j else 'l_index_finger_'+n+'.STL'))
  v=o.vertices*1.e3
  if not j:v=(v-[24.9179212,3.06011839,-69.2034744])@R.from_quat([.0174242832,-.0855001658,-.0484346372,.995007639]).as_matrix()
  v=v[:,[2,0,1]]*[-1,-1,1]+piv[max(0,min(j-1,3))]
  o.vertices=v;o.fix_normals();S.append(solid(o))
 rows=[]
 for k in centers:
  C=centers[k];lim=[(-5.2,-5.2),(6.,6.1),(6.,6.2)][k-2]
  for c in [C] if k==2 else [C,7.05,7.15]:
   for w in [1.52,1.89]:
    a=solid(annular(k,c,w=w));d=a-S[k-1]-S[k-2]
    g=0. if c!=C or k==2 else solid(annular(k,np.mean(lim),w=np.ptp(lim))).volume()
    rows.append([k,c,w,a.volume(),d.volume(),g,d.volume()-g])
    print(rows[-1])
 table('shell7.csv','joint center width body_mm3 outside_mm3 seam_mm3 remainder_mm3',rows)
if __name__=='__main__':outer();go()
