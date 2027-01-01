import sys
from pathlib import Path
D0=Path(__file__).resolve().parent
sys.path.insert(0,str(D0.parent))
from ref import *
os.chdir(D0)
from spring import *
U=np.eye(3)
thick=.06; width=1.50; tab=.64
centers={2:-5.20,3:6.10,4:6.10}
def arch(k):return (np.eye(3)[[0,1,2]] if k==3 else np.eye(3)[[0,2,1]]).T
def pnt(k,x,v,c):
 return piv[k-2]+arch(k)@np.array([x,v,c])
def box(x1,x2,y1,y2,z1,z2):
 t=np.array([[x1,y1,z1],[x2,y2,z2]])
 return tm.creation.box(abs(t[1]-t[0])).apply_translation(t.mean(axis=0))
def lbox(k,x1,x2,v1,v2,c1,c2):
 a,b=pnt(k,x1,v1,c1),pnt(k,x2,v2,c2)
 return box(*np.array([a,b]).T.ravel())
def mesh(P,DW,DN):
 q=np.array([P-DW-DN,P+DW-DN,P+DW+DN,P-DW+DN]).transpose(1,0,2).reshape(-1,3)
 ii=np.arange(len(q)-4);jj=ii//4*4+(ii+1)%4
 ff=np.vstack([np.array([ii,jj,jj+4]).T,np.array([ii,jj+4,ii+4]).T,[[0,2,1],[0,3,2]],np.array([[0,1,2],[0,2,3]])+len(q)-4])
 m=tm.Trimesh(q,ff,process=False)
 if m.volume<0:m.invert()
 return m
def spiral(k,q=0,batch=None):
 p,L,_=wind(k,q)
 r=rot('z',q if k==3 else -q)[:2,:2]
 s=np.vstack(([-2.8,tab],p,r@[5.5,tab]))
 B=arch(k);w=width/2*B[:,2]
 tang=np.gradient(s,axis=0);tang=tang/np.linalg.norm(tang,axis=1)[:,None]
 tang[:2]=[0.,-1.];tang[-2:]=r@[0.,1.]
 dn=thick*.5*np.column_stack([-tang[:,1],tang[:,0]])@B[:,:2].T
 v=s@B[:,:2].T+centers[k]*B[:,2]+piv[k-2]
 return mesh(v,w,dn)
def xtube(xp,yz,k=1,w=1.2,h=.11):
 P=np.column_stack([xp,yz]);B=np.empty_like(P);B[:]=U[k]*w*.5
 N=np.empty_like(P);N[:]=U[3-k]*h*.5
 return mesh(P,B,N)
def make(q=None):
 q=q or {}
 parts={}
 def add(name,g,m,c='clip'):parts[name]=(g,c,m)
 for k,c in centers.items():
  n=f'F{k}_'
  add(n+'spiral',k-2,spiral(k,q.get(k,0)),'flex')
  for i,x1,x2,face in [(0,-2.77,-2.54,{2:-3.9,3:7.27,4:5.235}[k]),(1,5.53,5.79,{2:-6.55,3:5.235,4:7.065}[k])]:
   end='entry'if i==0 else 'exit'
   z=(face-c)/abs(face-c)
   v=(x1,x2,0,tab,min(c-z*.75,face+z*.055),max(c-z*.75,face+z*.055))
   m=lbox(k,*v)
   x3,x4=(( -2.92,-2.83) if i==0 else (5.38,5.47))
   cap=lbox(k,x3,x4,.10,tab,c-.75,c+.75)
   lip=lbox(k,min(x1,x3),max(x2,x4),tab,tab+.10,c-.75,c+.75)
   foot=lbox(k,x1,x2,.0,1.2,c+z*.83,face+z*.055)
   m=tm.boolean.union([m,cap,lip,foot],engine='manifold')
   add(n+end,k-2+i,m)
 # x rails and rigid terminations
 add('B0_palm',0,xtube([-53.28,-42,-28,-23,-17.27],[[-8.75,-.60],[-8.20,-.60],[-6.35,-.60],[-3.90,-.60],[-3.90,-.60]],k=2),'flex')
 add('B0_palm_pad',0,box(-53.48,-53.28,-8.805,-4.60,-1.2,0.))
 add('B1_neck',1,box(-8.71,-8.31,-7.15,-5.95,0,7.325))
 add('B1_neck_pad',1,box(-8.71,-8.31,-7.15,-5.95,-1.2,0.))
 add('B1_turn',1,box(-8.71,-8.31,-5.95,1.2,7.12,7.325))
 add('B1_roof',1,box(-8.31,-2.77,0.,1.2,7.215,7.325),'flex')
 add('B2_in',2,xtube([5.79,7.42,9.80,16.98,18.35],[[.6,5.235],[.6,5.235],[.6,6.50],[.6,6.50],[.6,6.50]],k=1),'flex')
 add('B2_in_pad',2,box(18.35,18.55,0.,1.2,4.48,6.555))
 add('B2_out_pad',2,box(19.05,19.25,4.48,6.555,0.,1.2))
 add('B2_out',2,xtube([19.25,27.80,30.18,34.83],[[6.5,.6],[6.5,.6],[5.235,.6],[5.235,.6]],k=2),'flex')
 add('B3_out',3,xtube([43.39,44.7,46.6,48.43],[[7.065,.6],[7.065,.6],[5.85,2.62],[4.35,4.35]],k=2),'flex')
 q=np.array([[48.55,1.04,1.04],[48.55,4.64,4.64]])
 add('B3_out_pad',3,mesh(q,np.array([.12,0.,0.]),np.array([0.,-.47,.47])))
 return parts
def export(parts):
 vv={};meta=[]
 for n,(g,c,m) in parts.items():
  vv[n+'_v']=m.vertices;vv[n+'_f']=m.faces
  meta.append([n,g,c])
 np.savez('flex.npz',**vv);json.dump(meta,open('flex.json','w'),indent=1)

def extra(path=D0.parent):
 ns,omit,_=json.load(open(path/'new.json'))
 d=np.load(path/'new.npz')
 z={n:tm.Trimesh(d[n+'_v'],d[n+'_f'])for n,*_ in ns}
 return z,ns,omit
def bridge(k):
 from shapely.geometry import Polygon
 zz=extra()[0][f'L{k}_keyshaft']
 uv=(zz.vertices-piv[k-2])@arch(k)
 ring=uv[uv[:,2]>7.799,:2]
 ring=ring[np.argsort(np.arctan2(ring[:,1],ring[:,0]))]
 face=Polygon(ring*1.76/.94,[ring*.955/.94])
 h=7.01 if k==3 else 7.04
 u=tm.creation.extrude_polygon(face,7.53-h,engine='manifold')
 t=np.eye(4);t[:3,:3]=arch(k);t[:3,3]=pnt(k,0.,0.,h)
 u.apply_transform(t)
 v=lbox(k,-5.56,-1.10,.02,1.18,7.325,7.55)if k==3 else lbox(k,1.10,6.98,.02,1.18,7.12,7.39)
 return tm.boolean.union([u,v],engine='manifold')
def pads():
 return { 'L2_out':('B1_neck_pad','ARM2_elbow',1,box(-8.705,-8.315,-7.14,-6.57,-1.4,-1.2)),
          'L3_in':('B1_roof','L3_keyshaft',1,bridge(3)),
          'L4_out':('B3_out','L4_keyshaft',3,bridge(4)),
          'L2_in':('B0_palm','MCP_rail',0,box(-20.,-17.5,-3.845,-3.73,-1.16,-.09)),
          'L3_out':('B2_in','L3_cheek1',2,box(5.85,7.05,.02,1.18,5.08,5.18)),
          'L4_in':('B2_out','L4_cheek1',2,box(30.55,34.78,5.08,5.18,.02,1.18))}
def writepads():
 spare={};meta=[]
 for k,(n1,n2,g,m)in pads().items():
  n='P_'+k
  spare[n+'_v']=m.vertices;spare[n+'_f']=m.faces
  meta.append([n,g,'clip'])
 np.savez('pads.npz',**spare)
 json.dump(meta,open('pads.json','w'))
if __name__=='__main__':
 export(make());writepads()
