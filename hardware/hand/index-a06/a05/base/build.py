import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ref import *
os.chdir(D/'base')
P=D/'base'
import cadquery as cq
from math import cos,sin,radians,pi,sqrt,tan,acos
from functools import lru_cache
D0=np.array([-31.,0,-1.2])
live={}
colors={'coil':'DD7640','rotor':'88392A','shaft':'465F76','gear':'EDAE40','out':'2075AC','worm':'D9881B','pcb':'138678','sensor':'243A47','mag':'CD5358','seat':'98AABB','arm':'0E8C86','shell':'D3DEE4','rubber':'435C71','pin':'6C8893','wire':'B54B34','bush':'9AABBA'}
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def xrod(a,b,r,z=0,ri=0):
 s=cq.Solid.makeCylinder(r,b-a,(a,0,z),X)
 return s.cut(xrod(a-.1,b+.1,ri,z)) if ri else s
def yrod(x,z,a,b,r,ri=0):
 s=cq.Solid.makeCylinder(r,b-a,(x,a,z),Y)
 return s.cut(yrod(x,z,a-.1,b+.1,ri))if ri else s
def rect(x,y,z,dx,dy,dz):return cq.Solid.makeBox(dx,dy,dz,(x,y,z))
def add(name,n,g,s,role='fixed'):
 assert s.isValid() and s.Volume()>0,(name,s.Volume())
 live[name]=[n,g,s,role]
def profile(nt,m,phase=0,half=.222,add=.82):
 ap=radians(25);p=nt*m/2;rb=p*cos(ap);root=p-1.18*m;tip=p+m*add;b=2*pi/nt;pts=[]
 for j in range(nt):
  rr=sorted(set([root,max(rb,root),p,(p+tip)/2,tip]))
  for side,rs in ((-1,rr),(1,rr[::-1])):
   for r in rs:
    u=acos(min(1,rb/r));a=(j+phase)*b+side*min(.447*b,max(.039*b,half*b+tan(ap)-ap-tan(u)+u))
    pts.append((r*cos(a),r*sin(a)))
 return pts
def spur(n,m,x0,x1,z,r=0,phase=0):
 s=cq.Workplane('YZ',origin=(x0,0,z)).polyline(profile(n,m,phase)).close().extrude(x1-x0).val()
 return s.cut(xrod(x0-.1,x1+.1,r,z))if r else s
def gearset(d,nt,m,x0,x1,h,e,inner):
 p=nt*m/2
 def section(y):
  t=-.25*y/p
  return cq.Wire.makePolygon([cq.Vector(-u*cos(t)+v*sin(t),y,u*sin(t)+v*cos(t)) for u,v in profile(nt,m,0,.209,.76)],close=True)
 wheel=cq.Solid.makeLoft([section(y) for y in np.linspace(-h,h,5)],ruled=True).cut(yrod(0,0,-4,4,inner))
 pts=[(r*m*cos((i+s)*pi),r*m*sin((i+s)*pi))for i in [0,1]for s,r in [(-.5,2.8),(-.365,2.8),(-.14,4.8),(0,4.8),(.14,4.8),(.365,2.8)]]
 worm=cq.Workplane('YZ',origin=(x0,0,d)).polyline(pts).close().twistExtrude(x1-x0,-360*(x1-x0)/(2*m*pi)).val()
 return wheel,worm
@lru_cache(None)
def motor(d):
 a=cq.importers.importStep(str(Path(os.environ.get('LIN_STEP',P))/f'lin{d}.stp')).solids().vals()
 shift=5.145422153284853 if d==12 else -.45
 lim=6.10 if d==12 else 8.05
 cut=rect(-15,-250,-25,30,250-lim,50)
 return [s.cut(cut).rotate((0,0,0),Y,90).translate((shift,0,0)) for s in a]
def module(i,front):
 # local origin at wheel axis, +X towards joint from stator
 pre=['L1','L3','L4','L5'][i]
 pt=[D0,piv[1],piv[2],piv[3]][i]
 g=[0,2,2,3][i]
 def place(s):
  if i==1:s=s.rotate((0,0,0),X,90).rotate((0,0,0),Z,180)
  return s.translate(tuple(pt))
 def ins(n,c,s,r='fixed',k=None):
  add(pre+'_'+n,c,g if k is None else k,place(s),r)
 big=(i==0)
 h,ms,n1,n2,nt,d,mg,bsh,gs=(1.26,.10,15,78,40,4.65,.19375,1.18,1.12) if big else (1.13,6.8/60,12,48,26,3.4,.2,1.48,1.02)
 dmot=14 if big else 12
 parts=motor(dmot)
 for j,v in enumerate(parts):
  kind='stator' if j==0 else 'rotor'if j==len(parts)-1 else 'lead'+str(j)
  ins(kind,{'stator':'coil','rotor':'rotor'}.get(kind,'wire'),v.translate((-front,0,0)),'rotor' if kind=='rotor' else 'fixed')
 b=front+(7.90 if big else 6.3)
 r=1.995 if big else .745
 ins('inputAxis','shaft',xrod(-b-.42,-front+.16,r),'rotor')
 if big:
  ins('frontDriver','shaft',xrod(-front+.16,-front+.63,1.22),'rotor')
  ins('tailHub','mag',xrod(-b-1.12,-b-.42,1.72),'rotor')
  ins('tailSensor','sensor',rect(-b-2.08,-1,-1,.6,2,2))
  ins('palmPCB','pcb',xrod(-b-2.48,-b-2.08,6.05))
 else:
  ins('frontDriver','shaft',xrod(-front+.16,-front+.63,.37),'rotor')
  ins('tailHub','mag',xrod(-b-.90,-b-.42,1.34),'rotor')
  ins('tailSensor','sensor',rect(-b-1.78,-1,-1,.58,2,2))
  if i==3:ins('board','pcb',xrod(-b-2.18,-b-1.78,2.45))
 if big:
  ins('frontBearing','seat',xrod(-front-1.27,-front-.08,3.91,0,2.02))
  ins('rearBearing','seat',xrod(-front-6.75,-front-5.30,3.88,0,2.02))
 else:
  ins('frontBearing','seat',xrod(-front-1.02,-front-.06,2.53,0,.755))
  ins('rearBearing','seat',xrod(-front-5.95,-front-4.51,2.53,0,.755))
 st=-front+.63;stop=st+gs
 ins('driver','gear',spur(n1,ms,st,stop,0),'rotor')
 # Z pitch contact sits at pi/2 for driven gear, wheel phase correction if n2%4 == 2
 ins('spur','gear',spur(n2,ms,st,stop,d,.54,.5 if n2%4==0 else .75),'worm')
 v,w=gearset(d,nt,mg,-2.20,2.20,h,0,bsh)
 if big:v=v.rotate((0,0,0),Y,3.375)
 ins('worm','worm',w,'worm')
 ins('wormBack','shaft',xrod(st,-2.20,.54,d),'worm')
 ins('wormTip','shaft',xrod(2.20,3.43,.54,d),'worm')
 for name,x0,x1 in [('support1',stop+.25,stop+1.74),('support2',2.66 if big else 2.37,3.37)]:
  ins(name,'seat',xrod(x0,x1,1.45,d,.555))
 ins('collar1','pin',xrod(stop+.055,stop+.225,1.05,d,.54),'worm')
 ins('collar2','pin',xrod(stop+1.765,stop+2.02,1.05,d,.54),'worm')
 k=[0,1,3,4][i];role='crank' if big else 'joint'
 ins('wheel','out',v,role,k)
 ins('hub','out',yrod(0,0,-h-.4,h+.4,bsh,.94),role,k)
 ins('output','shaft',yrod(0,0,-4.9 if big else -7.8,2.20 if big else 7.8,.94),role,k)
 for z0,z1 in ([(-4.7,-3)] if big else [(-5.32,-3.78),(3.78,5.32)]):
  ins('outputSeat'+('A' if z0<0 else 'B'),'bush',yrod(0,0,z0,z1,2.13,1.035))
 if not big:
  ins('jointMag','mag',yrod(0,0,-2.02,-1.58,1.83,.96),role,k)
  ins('jointIC','sensor',rect(-.62,-2.99,1.05,1.24,.63,.85))
  ins('jointPCB','pcb',yrod(0,0,-3.31,-2.99,2.3,1.22))
def rocker():
 # crank and rocker equal length, output angle = input angle
 a0=D0[0];a1=piv[0,0];L=2.65;angle=-15;z=-1.2
 dx=L*sin(radians(angle));dz=L*cos(radians(angle))
 def bar(x):
  v=rect(x-.93,2.20,z,1.86,.8,L)
  for s in (0,L):v=v.fuse(yrod(x,z+s,2.2,3.,1.04))
  return v.cut(yrod(x,z+L,2.1,3.2,.54)).clean().rotate((x,0,z),(x,1,z),angle)
 add('PALM_301','arm',0,bar(a0),'crank')
 add('MCP_303','arm',1,bar(a1),'joint')
 add('MCP_L2','shaft',1,yrod(a1,z,-7.85,2.2,.94),'joint')
 for x,u in [(a0,0),(a1,1)]:
  add(f'PIN_{u}','pin',u,yrod(x+dx,z+dz,2.21,4.18,.522),'crank'if u==0 else 'joint')
 a=a0+dx;b=a1+dx;p=z+dz
 rod=rect(a,3.18,p-.60,b-a,.97,1.20)
 for x in [a,b]:rod=rod.fuse(yrod(x,p,3.18,4.15,.94)).cut(yrod(x,p,3.,4.3,.55))
 add('PALM_302','arm',0,rod.clean(),'rod')
def design():
 live.clear()
 for i,s in enumerate([12.5,10.50,10.50,9.95]):module(i,s)
 # shared board occupies a fixed position in the near link
 add('CENTER_sharedPCB','pcb',2,xrod(18.58,19.02,5.75))
 rocker()
 return live
def export(S):
 data={};meta=[];a=cq.Assembly(name='P89_A04_estimate')
 for n,(c,g,s,r) in S.items():
  v,f=s.tessellate(.003,.11)
  data[n+'_v']=np.array([k.toTuple()for k in v]);data[n+'_f']=np.array(f)
  meta.append([n,c,g,r,len(s.Solids()),s.Volume()])
  a.add(s,name=n,color=cq.Color(*[int(colors[c][k:k+2],16)/255 for k in (0,2,4)]))
 for n,t in zip(names,hand()):
  data[n+'_v']=t.vertices;data[n+'_f']=t.faces
 np.savez('a4.npz',**data);Path('a4.json').write_text(json.dumps(meta));Path('colors.json').write_text(json.dumps(colors))
 print('saved',len(meta),sum(v[4] for v in meta),flush=True)
 if 'step' in sys.argv:
  a.export(str(P/'A04-axes.step'));chk=cq.importers.importStep(str(P/'A04-axes.step')).solids().vals();print('step',len(chk),sum(v.isValid()for v in chk))
if __name__=='__main__':
 S=design();print('built',len(S),flush=True);export(S)
