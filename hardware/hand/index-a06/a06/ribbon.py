"""Original planar A06 centreline. Angles in degrees, lengths in mm."""
from math import pi, radians, sin, cos
import numpy as np

KS=[2,3,4,5]
limits={2:(-60,90),3:(-40,40),4:(-60,120),5:(-60,90)}
base={2:0,3:2,4:2,5:3};other={2:1,3:1,4:3,5:4}
offset={2:11.38,3:9.48,4:9.17,5:9.17}
r=2.75;R0=3.20;psi=radians(66.0);fixed=.66
th=.06;w=1.50;z0=R0-2*r
x0=6.25;x1=6.46
def dim():
 return (R0+r)*np.sin(psi)+fixed*np.cos(psi),(R0+r)*np.cos(psi)-fixed*np.sin(psi)-r
endx,endz=dim()
def orient(k):
 return np.array([[-1,0,0],[0,1,0],[0,0,1]]) if k==3 else np.array([[1,0,0],[0,0,-1],[0,1,0]])
def phase(k,q):return -q if k==3 else q
def shape(k,q):
 a=radians(phase(k,q));v=psi+a
 u=7.45+R0*(radians(limits[k][1])-a)/2
 c,s=cos(a),sin(a)
 def line(A,B,n):
  y=np.linspace(0,1,n+1)[:,None]
  return np.array(A)[None,:]*(1-y)+y*np.array(B)[None,:]
 def arc(x,y,R,ang):
  return np.c_[x+R*np.cos(ang),y+R*np.sin(ang)]
 m=arc(0.,0.,R0,pi/2-np.linspace(0,v,104))
 b=arc(0.,0.,r,np.linspace(-pi/2-v,-pi/2-a,50))
 b+=m[-1]+fixed*np.array([cos(v),-sin(v)])-b[0]
 parts=[line((-x0,z0),(-u,z0),8),arc(-u,R0-r,r,np.linspace(-pi/2,-3*pi/2,92)),line((-u,R0),(0,R0),16),m,line(m[-1],b[0],2),b,line(b[-1],[c*x1+s*endz,-s*x1+c*endz],4)]
 return np.concatenate([part[:-1]for part in parts]+[parts[-1][-1:]]),u
def motion():
 t=(1-np.cos(np.linspace(0,np.pi,49)))/2
 return np.array([[39*u,-16*np.sin(np.pi*u),95*u,60*u]for u in t])
