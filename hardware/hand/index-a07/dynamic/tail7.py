from bus7 import *
from scipy.spatial.transform import Rotation
def loc(i):
 r=np.eye(4)
 if i==3:r[:3,:3]=np.array([[-1,0,0],[0,0,1],[0,1,0]])
 r[:3,3]=piv[i-2]
 return r
def land(i,ref,key):
 m=pads[ref+str(i)]
 num='J2.'if ref=='M'else'J1.'
 xyz=np.array(next(item['xyz']for n,item in m['pads'].items() if n.startswith(num)and item['net']==key))
 r=loc(i)
 return r[:3,:3].T@(xyz-r[:3,3])
def foilxy(path,z,w=.15,t=.018):
 p=sh.LineString(path).buffer(t/2,cap_style=2,join_style=1)
 return tm.creation.extrude_polygon(p,w,engine='manifold').apply_translation([0,0,z-w/2])
def foilxz(path,y,w):
 p=sh.LineString(path).buffer(w/2,cap_style=2,join_style=2)
 T=np.eye(4);T[:3,:3]=np.eye(3)[:,[0,2,1]];T[1,3]=y-.009
 return tm.creation.extrude_polygon(p,.018,engine='manifold').apply_transform(T)
def wiring(i):
 end=i==5
 c=-18.43 if end else -18.55
 u=c-.48 if end else c+.045
 v=-6.38 if end else -6.384
 y1=-2.945
 xm=-16.10 if end else -16.65
 a=np.linspace(0,np.pi*.5,37); r=.95
 j=-9.86;rr=(y1-v)/2
 routes=[n+str(i) for n in 'UVW']+['3V3','GND','SDA','SCL']
 for idx,n in enumerate(routes):
  P=idx<3;t=idx if P else idx-3
  w=(.14 if P else .095)
  if end:w=.124 if P else .083
  x0,y0,z0=land(i,'M',n)
  h=.019 if P else -.019
  x=u+h
  zs=(-1.78+(1-t)*.177 if P else -1.78+(1.5-t)*.175)
  if end:zs=-3.56-zs
  ya=((-5.20+t*.195 if P else -5.23+t*.151)if not end else (-1.76-.148*t if P else -1.75-.107*t))
  rooty=v+r
  path=[[y0,z0],[ya,z0],[ya,zs],[rooty,zs]]
  parts=[xbar(x0,y0,z0,x,.11,.105),poly(x,path,w)]
  bend=np.c_[u+r-(r-h)*np.cos(a),v+r-(r-h)*np.sin(a)]
  length=abs(x-x0)+L(path)
  if P:
   b=xm+(-1 if end else 1)*(t-1)*.198
   endz=t-1
   path2=np.vstack([bend,[b+.02,v+h]])
   parts.append(foilxy(path2,zs,w))
   parts.append(box([b-w/2,v+h,zs-w/2],[b+w/2,-6.27,zs+w/2]))
   parts.append(box([b-w/2,-6.279,zs-w/2],[b+w/2,-6.261,endz+w/2]))
   parts.append(box([b-w/2,-6.27,endz-w/2],[b+w/2,-6.224,endz+w/2]))
   parts.append(box([min(b,xm)-w/2,-6.237,endz-w/2],[max(b,xm)+w/2,-6.219,endz+w/2]))
   parts.append(box([xm-.06,-6.231,endz-.145],[xm+.06,-6.1,endz+.145]))
   length+=L(path2)+abs(-6.1-v-h)+abs(endz-zs)+abs(b-xm)
  else:
   x1,yt,zt=land(i,'T',n)
   path2=np.vstack([bend,np.c_[j+(rr-h)*np.sin(a),v+rr-(rr-h)*np.cos(a)],np.c_[j+rr*2-(rr+h)*np.cos(a),y1-rr+(rr+h)*np.sin(a)][1:],[-4.,y1+h]])
   parts.append(foilxy(path2,zs,w))
   ze=-1.78+(-1 if end else 1)*(.355-.116*t)
   y=y1+h
   trace=[[-4.06,zs],[-1.20,ze],[x1,ze],[x1,zt]]
   parts.append(foilxz(trace,y,.073))
   parts.append(box([x1-.05,yt,zt-.056],[x1+.05,y+.004,zt+.056]))
   length+=L(path2)+L(trace)+abs(yt-y)
  m=combine(*parts).apply_transform(loc(i))
  add(f'X{i}_tail',2 if i!=5 else 3,n,'P'if P else'S',m,length,w,length if P else length+L(trace)*(w/.073-1))
def assess():
 outside=[];pairs=[]
 for i in [3,4,5]:
  shell=solid(tm.Trimesh(A[f'X{i}_tail_v'],A[f'X{i}_tail_f'],process=False))
  assert not shell.is_empty()
  C={n:m for n,(_,_,m)in Cu.items()if n.startswith(f'X{i}')}
  for n,m in C.items():
   s=solid(m)-shell
   outside.append([n,s.volume()])
   if s.volume()>1.e-8:print('out',n,s.volume(),np.round(s.bounding_box(),3))
  for a,b in itertools.combinations(C,2):
   d=gap(obj(fm(C[a])),obj(fm(C[b])))
   s=solid(C[a])^solid(C[b])
   pairs.append([a,b,d,s.volume()])
   if d<.01:print('close',a,b,d,s.volume(),np.round(s.bounding_box(),4))
 table('tailpairs.csv','a b gap_mm overlap_mm3',pairs)
 table('tailfit.csv','conductor outside_mm3',outside)
 print('min',min(pairs,key=lambda p:p[2]))
if __name__=='__main__':
 for i in [3,4,5]:wiring(i)
 assess()
 table('tailres.csv','part group net type mm w t ohm volume',R)
 write7('tailCu',Cu)
