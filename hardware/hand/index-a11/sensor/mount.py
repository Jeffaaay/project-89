from probe import *
from scipy.spatial.transform import Rotation
LIDS={95,151,198}
def straight(m,n):
 axis=2 if n.startswith('X3') else 1
 lo,hi=coords(m);l=lo.copy();h=hi.copy()
 if lo[0]>dict(X3=0,X4=37.6,X5=67.1)[n[:2]]:l[0]=h[0]-.26
 else:h[0]=l[0]+.26
 post=m^box(l,h)
 l[axis]=h[axis]-.015;h[axis]+=(vol(m)-vol(post))/(.26*(hi-lo)[3-axis])
 q=post+box(l,h)
 assert abs(vol(q)-vol(m))<1e-7
 return q
def insert(a):
 ticks=[];bad=[]
 for step in [19,22,23,48,49,58,95,120,121,126,127,128,129,151,172,175,176,198]:
  u=seq[step];norm=np.linalg.norm(u['start']);d=np.array(u['start'])/norm
  for closed in ([False,True] if step in LIDS else [False]):
   rest=[]
   for k in u['fixed']:
    if '_Tcap'in k and not closed:
     a.attach(k+'Open',straight(a.shape[k],k));k=k+'Open'
    rest.append(k)
   a.bad=[];a.ticks=[]
   for k in u['moving']:a.plate(k,d,rest,.025,norm,step)
   ticks.extend([[int(closed),*v]for v in a.ticks]);bad.extend([[int(closed),*v]for v in a.bad])
 save('insert','closed step part dx dy dz step_mm samples peers near hit',ticks)
 save('insert_fail','closed step part peer at_mm overlap_mm3',bad)
 print('insert',len(ticks),len(bad),bad[:8],flush=True)
def jointset(t):
 q=int(t[1]);l='L'+str(q)+'_'
 if t=='T2':return seq[48]['moving'],['T2_frame','L2_keyshaft']
 if t.startswith('T'):
  return seq[{3:95,4:151,5:198}[q]]['moving'][:3],[l+'cheek0',l+'seat0',l+'keyshaft','X'+str(q)+'_Tcap0','X'+str(q)+'_Tcap1']
 if t in ('M3','M4'):return seq[120]['moving'],['L%d_barrel%d'%(i,j)for i in (3,4)for j in (0,1)]
 return seq[19 if q==1 else 172]['moving'],[l+'barrel0',l+'barrel1']
def testpose(a,movers,rest,R,d):
 hit=[];checks=0
 for n in movers:
  c=a.bb[n].mean(axis=0);e=a.bb[n][1]-c
  low,high=R@c+d-abs(R)@e,R@c+d+abs(R)@e
  for k in rest:
   if f.near(np.array([low,high]),a.bb[k])<=1.e-8:continue
   checks+=1
   if f.fcl.collide(f.obj(a.T[n],d,R),a.obj(k),f.fcl.CollisionRequest(),f.fcl.CollisionResult()):
    v=vol(a.shape[n].transform(np.c_[R,d])^a.shape[k])
    if v>1e-7:hit.append((v,n,k))
 return [checks,len(hit),*max(hit,default=(0,'',''))]
def offset(a):
 output=[]
 for t,(n,ax)in targets.items():
  b,r=jointset(t);c=a.bb[n].mean(axis=0)
  for axis,sign in itertools.product(range(3),[-1.,1.]):
   w=np.eye(3)[axis]*sign
   for h in [.005,.025,.05,.055,.07,.072,.073,.075,.10,.15,.2,.3,.4,.5]:
    output.append([t,'axial'if ax==axis else 'lateral',axis,h*sign,*testpose(a,b,r,np.eye(3),w*h)])
   for beta in [.1,.25,.5,1.,2.]:
    R=Rotation.from_rotvec(np.deg2rad(beta*w)).as_matrix()
    output.append([t,'clock'if ax==axis else 'tilt',axis,beta*sign,*testpose(a,b,r,R,c-R@c)])
 save('move','board mode axis value checked hits max_mm3 part peer',output)
 print('move',len(output),flush=True)
if __name__=='__main__':
 a=init();insert(a);offset(a)
