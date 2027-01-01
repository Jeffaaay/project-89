from base7 import *
# all sensor branches are built in a local frame whose joint axle is +y
from math import pi
import shapely as shp
X7={};G7={};C7={};rot7={}
def add7(n,c,g,t,r='fixed'):
 if isinstance(t,md.Manifold):
  assert t.status()==md.Error.NoError and t.volume()>1e-9,(n,t.status(),t.volume())
  t=asmesh(t)
 X7[n]=t;G7[n]=int(g);C7[n]=c;rot7[n]=r
def rect(a,b,c,d,e,f):
 return solid(box7((a+b)/2,(c+d)/2,(e+f)/2,b-a,d-c,f-e))
def disk(x,a,b,r,h=0,axis='y'):
 d=md.Manifold.cylinder(b-a,r,circular_segments=96)
 if h:d=d-md.Manifold.cylinder(b-a+.2,h,circular_segments=96).translate((0,0,-.1))
 return d.rotate((0,90,0)).translate((a,x,0)) if axis=='x' else d.rotate((-90,0,0)).translate((x,a,0))
def strip(path,z,w=.88,h=.09):
 poly=shp.LineString(path).buffer(h/2,cap_style=2,join_style=1)
 m=tm.creation.extrude_polygon(poly,w,engine='manifold').apply_translation([0,0,z-w/2])
 return solid(m)
def tx(i):
 a=np.eye(4)
 if i==3:a[:3,:3]=np.array([[-1,0,0],[0,0,1],[0,1,0]])
 a[:3,3]=piv[i-2];return a
def local(i,n):return solid(M['L%d_'%i+n].copy().apply_transform(np.linalg.inv(tx(i))))
def branch(i):
 g=2 if i<5 else 3;end=i==5;c=-18.55 if not end else -18.43
 # Local y-z PCB plane, x toward gears.
 B='X%d_'%i
 def put(n,typ,t):
  add7(('L%d_'%i+n[1:]) if n.startswith('#') else B+n,typ,g,t.transform(tx(i)[:3,:]))
 z=-1.78
 v=-6.384 if not end else -6.38
 r=.95
 h=.09;w=.84
 u=c+h/2 if not end else c-h/2
 a=np.linspace(0,pi/2,37)
 bend=np.c_[u+r*(1-np.cos(a)),v+r*(1-np.sin(a))]
 if end:
  # bonded flat to rear; return toward motor below the crank flange
  u=c-.48
  bend=np.c_[u+r*(1-np.cos(a)),v+r*(1-np.sin(a))]
  pad=rect(c-.22,c,-2.20,-1.05,-1.13,1.13)
  aux=rect(u-h/2,c-.16,-2.14,-1.32,z-.43,.94)
  root=np.array([u,-1.98])
 else:
  pad=rect(c,c+h,-5.40,-3.70,-1.10,1.10)
  aux=rect(c,c+h,-5.32,-4.64,z-.42,.65)
  root=np.array([u,-5.02])
 y1=-2.99+h/2
 # path through channel, continue on planar PCB face and fan in to annulus
 j=-9.86
 rr=(y1-v)/2
 a2=np.vstack([np.c_[j+rr*np.sin(a),v+rr*(1-np.cos(a))],np.c_[j+2*rr-rr*np.cos(a),y1-rr*(1-np.sin(a))][1:]])
 line=np.vstack((root,bend,a2,[.53,y1]))
 fpc=strip(line,z,w,h)+pad+aux
 tongue=rect(-2.08,-1.48,y1-h/2,y1+h/2,z-w/2,.55)
 # four pads straddle joint axis along X
 # branch to motor tail, three exposed phase lands and overmoulded strain relief
 x=-16.65 if not end else -16.10
 phase=rect(x-.30,x+.30,-6.294,-6.204,-1.7,1.6)
 for zz in [-1.,0,1.]:
  phase+=rect(x-.084,x+.084,-6.23,-6.10,zz-.27,zz+.27)
 phase+=rect(x-.29,x+.29,v,-6.204,z-w/2,-1.52)
 fpc+=phase
 put('tail','flex',fpc)
 # slot through bottom half cartridge at board edge. Fit relief leaves center card geometry fixed.
 bar=local(i,'barrel0')
 window=rect(c-.035,c+.66,-7.4,-3.85,z-w/2-.12,1.26)
 if end:window=rect(c-.71,c+.33,-6.9,-1.5,z-.63,1.25)
 bar-=window
 collar=rect(x-.52,x+.52,-7.,-6.11,z-.6,1.72)
 bar-=collar
 bar-=rect(x-.62,-10.30 if not end else -9.70,v-.11,v+.14,z-.52,z+.52)
 # FPC bonded to barrel along a straight easy-to-clamp land, radius-controlled tail
 bond=rect(x+.85,x+5.27,v+.045,-5.84,z-.36,z+.36)-disk(0,-23,-9,6.148,axis='x')
 bond=bond-bar
 put('cableBond','adh',bond)
 if not end:
  bar-=rect(c-.10,c+.30,3.90,6.80,-.92,2.02)
  # machine clearance behind lamination; radial bonding pads reference cartridge
  bar-=disk(0,c-.04,c+.075,5.81,5.01,axis='x')
  pads=disk(0,c,c+.075,5.67,5.2,axis='x')^rect(c-.1,c+.3,-3.61,3.61,-6.,6.)
  pads=pads^rect(c-.1,c+.3,-6.,-.01,-6.,6.)
  put('Mseat0','adh',pads)
 else:
  sh=disk(0,c+.34,c+.455,2.56,1.96,axis='x')
  bar=bar-sh
  put('Mseat0','adh',(disk(0,c+.4,c+.455,2.46,2.06,axis='x')^rect(c,c+1,-3,-.01,-3,3)))
 put('#barrel0','frame',bar)
 # capture stator-side readout board with three pocket bonds + angular stop + 2 tapered rolled ears
 cheek=local(i,'cheek0')
 relief=rect(-2.82,.16,-3.205,-2.842,z-w*.5-.12,z+w*.5+.12)
 cheek-=relief
 # a continuous rear rim holds board; adhesive in cut-back grooves, preserving three reference lands
 seat=(disk(0,-3.376,-3.309,2.18,1.59) -rect(-.21,.21,-3.55,-3.2,-3,3)-rect(-3,3,-3.55,-3.2,-.21,.21))
 cheek-=seat
 seat=seat^rect(-3,3,-3.377,-3.31,-3,3)
 put('Tseat','adh',seat)
 for ix,sg in enumerate([-1,1]):
  def xreg(lo,hi,y0,y2,z0,z2):return rect(*sorted([lo*sg,hi*sg]),y0,y2,z0,z2)
  ze=.07 if sg<0 else -.11
  stem=xreg(2.35,2.61,-3.54,-2.914,ze-.34,ze+.34)-cheek
  lip=xreg(2.025,2.61,-2.918,-2.776,ze-.34,ze+.34)
  put('Tcap%d'%ix,'stop',stem+lip)
 put('#cheek0','frame',cheek)
def build():
 for i in [3,4,5]:branch(i)
if __name__=='__main__':
 build()
 for n,m in X7.items():
  if not n.startswith('X4_'):continue
  print(n,m.volume.round(4),len(m.split(only_watertight=False)),m.is_volume)
 save7('fixed',X7,G7,C7,rot7)
