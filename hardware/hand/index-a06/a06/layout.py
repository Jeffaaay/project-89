from geometry import *
from ribbon import *
def point(k,x,y=0,z=0):
 return piv[k-2]+np.array([x,y,offset[k]+z])@orient(k).T
def mesh(k,q,p=None):
 if p is None:p=shape(k,q)[0]
 t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
 t[0]=[-1,0];a=radians(phase(k,q));t[-1]=[cos(a),-sin(a)]
 norm=np.c_[-t[:,1],t[:,0]]*(th*.5)
 points=np.array([np.c_[p+v*norm,np.full(len(p),offset[k]+s*w*.5)]for s,v in [(-1,-1),(-1,1),(1,1),(1,-1)]]).transpose(1,0,2).reshape(-1,3)@orient(k).T+piv[k-2]
 ii=np.arange(len(points)-4);jj=ii//4*4+(ii+1)%4
 ff=np.vstack([np.array([ii,jj,jj+4]).T,np.array([ii,jj+4,ii+4]).T,[[0,2,1],[0,3,2]],np.array([[0,1,2],[0,2,3]])+len(points)-4])
 m=tm.Trimesh(points,ff,process=False)
 if m.volume<0:m.invert()
 return m
def box3(u,v):
 return tm.creation.box(abs(np.subtract(v,u))).apply_translation(np.add(u,v)/2)
def box(k,a,b,c,d,e,f):return box3(point(k,a,c,e),point(k,b,d,f))
def disc(k,a,b,r,ri=0):
 T=np.eye(4);T[:3,:3]=orient(k);T[:3,3]=point(k,0,0,(a+b)/2)
 s=tm.creation.annulus(ri,r,b-a,sections=72,transform=T) if ri else tm.creation.cylinder(r,b-a,sections=72,transform=T)
 if s.volume<0:s.invert()
 return s
def combine(ms):return tm.util.concatenate(ms)
palette=dict(harness='FF7105',shoe='10675D',bar='61A6B7',eye='DFB64F',block='074C5F',clip='7A54D6',fixedrun='EB8A18',ends='16705D',mark='FFE882',slip='95AAC6',edge='2A7984')
objs={}
def add(n,g,m,col):
 assert m.is_volume,n
 objs[n]=(g,m,col)
def roller(k):
 n='J'+str(k)+'_'
 def b(*v):return box(k,*v)
 def addk(name,m,c='bar',g=base[k]):add(n+name,g,m,c)
 a=7.45+R0*radians(limits[k][1]-limits[k][0])/2+r+.55
 # side-entry raceway, with low walls and a removable roof
 addk('floor',b(-a,-5.15,z0-.51,R0+.51,-1.065,-.915),'slip')
 addk('roof',b(-a,-5.15,z0-.51,R0+.51,.915,1.065),'slip')
 addk('edges',combine([b(-a,-6.25,z0-.51,z0-.26,-.915,.915),b(-a,-5.15,R0+.26,R0+.51,-.915,.915),b(-a,-a+.25,z0-.26,R0+.26,-.915,.915)]),'bar')
 addk('drum',disc(k,-.90,.90,R0-.21,1.30),'bar',other[k])
 for j in [-1,1]:
  addk('flange'+str(j),disc(k,*sorted((.90*j,1.045*j)),4.78,1.34 if j==1 else 1.30),'slip',other[k])
 addk('hub',disc(k,-1.045,1.045,1.30,.51),'block',other[k])
 for i,(x0a,x0b,z) in enumerate([(-x0,-5.20,z0),(x1,x1+1.20,endz)]):
  g=base[k] if i==0 else other[k]
  addk('tab'+str(i),b(x0a,x0b,z-.03,z+.03,-.75,.75),'fixedrun',g)
  addk('clamp'+str(i),combine([b(x0a,x0b,z-.24,z-.03,-.885,.885),b(x0a,x0b,z+.03,z+.24,-.885,.885),b(x0a,x0b,z-.03,z+.03,-.885,-.75),b(x0a,x0b,z-.03,z+.03,.75,.885)]),'clip',g)
 addk('landing',b(-6.19,-5.34,-4.63,z0-.24,-.84,.84),'shoe')
 addk('exit',b(x1+1.20,x1+1.83,endz-.54,endz+.54,-1.06,1.06),'shoe',other[k])
def build():
 objs.clear()
 for k in KS:roller(k)
 routes()
 return objs
@lru_cache(None)
def hosts():return list(map(solid,hand()))
dest={}
def seat(n,g,m,c='shoe'):
 v=solid(m);s=v-hosts()[g]
 if n=='Pad5':s=s-hosts()[5]
 q=s.to_mesh64()
 piece=tm.Trimesh(q.vert_properties[:,:3].copy(),q.tri_verts.copy(),process=False)
 add(n,g,max(piece.split(only_watertight=False),key=lambda item:item.volume),c)
 dest[n]=('l_index_finger_'+names[g]) if g else 'wrist'
def routes():
 for k in KS:
  s='J%d_'%k
  seat(s+'foot',base[k],box(k,-12.6,-9.6,-1.50,1.85,-2.6,-1.065))
  seat(s+'stud',other[k],box(k,7.66,8.29,endz-.54,endz+.54,-4.25,-1.06))
  add(s+'stem',other[k],box(k,4.77,7.66,-1.32,-.70,-1.045,-.90),'bar')
  # fill joint between the cheek and the mounting land
  o=solid(objs[s+'stem'][1])+solid(box(k,4.55,4.77,-1.32,-.7,-1.045,-.90))
  q=(o-solid(objs[s+'flange-1'][1])).to_mesh64()
  add(s+'stem',other[k],tm.Trimesh(q.vert_properties[:,:3].copy(),q.tri_verts.copy(),process=False),'bar')
 def rect(n,g,a,b,c='fixedrun'):add(n,g,box3(a,b),c)
 def run(n,g,pt,normal=1):
  # monolithic fixed interposer on a flat surface
  M=[];t=[.69]*3;t[normal]=.09
  for j,(a,b) in enumerate(zip(pt,pt[1:])):
   i=np.argmax(abs(np.subtract(a,b)));p=np.array(t);p[i]=0.
   M.append(solid(box3(np.minimum(a,b)-p,np.maximum(a,b)+p)))
   if j:M.append(solid(box3(np.array(a)-t,np.array(a)+t)))
  z=md.Manifold.batch_boolean(M,md.OpType.Add).to_mesh64()
  add(n,g,tm.Trimesh(z.vert_properties[:,:3].copy(),z.tri_verts.copy(),process=False),'fixedrun')
 run('Palm',0,[(-47,-11.38,-5.05),(-20.69,-11.38,-5.05)])
 seat('Socket',0,box3((-51,-12.2,-7.4),(-47,-7,-3.5)),'block')
 for x in [-39,-31]:seat('Hold%d'%x,0,box3((x-.67,-11.29,-6.0),(x+.67,-6.5,-4.10)),'edge')

 run('Up1',1,[(-6.525,-9.05,endz-1.2),(-6.525,-9.05,8.67)])
 q=(solid(objs['J2_stud'][1])-solid(objs['Up1'][1])).to_mesh64()
 add('J2_stud',1,tm.Trimesh(q.vert_properties[:,:3].copy(),q.tri_verts.copy(),process=False),'shoe')
 rect('Elbow1',1,(-7.30,-9.70,8.67),(-5.75,-8.20,9.95),'block')
 run('Over1',1,[(-6.525,-8.20,9.48),(-6.525,-3.62,9.48),(-7.975,-3.62,9.48),(-7.975,endz-.54,9.48)],2)
 run('Over2',2,[(6.19,-3.82,9.48),(17.8,-3.82,9.48),(17.8,-8.36,9.48)],2)
 rect('Elbow2',2,(17.02,-9.94,8.67),(18.58,-8.36,9.95),'block')
 run('Up2',2,[(17.8,-9.17,8.67),(17.8,-9.17,-3.87),(31.41,-9.17,-3.87)])
 run('Middle',3,[(45.89,-9.17,endz),(49.,-9.17,endz),(49.,-9.17,-3.87),(60.91,-9.17,-3.87)])
 run('Tip',4,[(75.39,-9.17,endz),(78.7,-9.17,endz),(78.7,-9.17,2.12),(81.2,-9.17,2.12)])
 seat('Pad5',4,box3((81.2,-9.83,1.0),(84.15,-4.55,3.26)),'block')
 for i,(g,x,y,z) in enumerate([(1,-6.53,-8.96,2.7),(2,17.8,-9.08,.4),(2,24.5,-9.08,-3.87),(3,54.8,-9.08,-3.87)]):
  seat('Grip%d'%i,g,box3((x-.6,y,z-.86),(x+.60,-4.5,z+.86)),'edge')
 seat('Guide',2,box3((12.6,-4.70,4),(13.90,-2.94,9.39)),'edge')
def framesA(q):
 return frames(np.array(q))
def shapeinfo():
 for k in KS:
  L=[];pS=[]
  for q in range(limits[k][0],limits[k][1]+1):
   p,u=shape(k,q);l=sh.LineString(p);pS.append(l.is_simple)
   L.append(l.length)
  print(k,'L',min(L),max(L),'simple',sum(pS),len(pS),'anchors',point(k,-x0,z0),point(k,x1,endz),'u',shape(k,limits[k][0])[1],shape(k,limits[k][1])[1],dim())
if __name__=='__main__':build();shapeinfo()
