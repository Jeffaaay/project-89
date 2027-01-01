from ref import *
import cadquery as cq
from math import cos,sin,radians
from functools import lru_cache
B=D/'base'
BASE=B/'A04-axes.step'
meta=json.load(open(B/'a4.json'))
paint=json.load(open(B/'colors.json'))
paint.update(frame="276275",lid="6896A7",cap="89C6CE",shim="833547",fix="CC6150",flex="D97C20",clip="924368",film="365D63",fork="4C7789")
P0=np.array([-31.,0,-1.2])
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def cylx(a,b,r,z=0,ri=0):
 s=cq.Solid.makeCylinder(r,b-a,(a,0,z),X)
 return s.cut(cylx(a-.03,b+.03,ri,z)) if ri else s
def cyly(x,z,a,b,r,ri=0):
 s=cq.Solid.makeCylinder(r,b-a,(x,a,z),Y)
 return s.cut(cyly(x,z,a-.03,b+.03,ri)) if ri else s
def box(a,b,c,d,e,f):return cq.Solid.makeBox(b-a,d-c,f-e,(a,c,e))
def fuse(*s):return s[0].fuse(*s[1:]).clean()
add={};omit=set()
def put(n,c,g,s,r='fixed'):
 if not s.isValid() or s.Volume()<1e-7:raise ValueError(n)
 add[n]=(c,g,s,r)
def station(i,s):
 if i==1:s=s.rotate((0,0,0),X,90).rotate((0,0,0),Z,180)
 return s.translate(tuple([P0,*piv[1:]][i]))
def mechanism(i):
 n=['L1','L3','L4','L5'][i];g=[0,2,2,3][i];k=[0,1,3,4][i]
 big=i==0;last=i==3
 a=-[12.5,10.5,10.5,9.95][i];b=a-(7.9 if big else 6.30)
 R=7 if big else 6; r=R+(.48 if big else .34)
 def part(nm,c,s,j=g,m='fixed'):put(n+'_'+nm,c,j,station(i,s),m)
 def x(t,u,r,z=0,h=0):return cylx(a+t,a+u,r,z,h)
 def y(s,t,r,h=0):return cyly(0,0,s,t,r,h)
 def split(nm,s,dimension='y'):
  for j,cut in enumerate((box(-70,20,-20,0,-20,20),box(-70,20,0,20,-20,20)) if dimension=='y'else (box(-70,20,-20,20,-20,0),box(-70,20,-20,20,0,20))):
   v=s.intersect(cut)
   part(nm+str(j),['frame','lid'][j],v)
 # two radial halves capture the stator and its encoder endplate
 rbf,rbr,rb=(3.91,3.88,4.31) if big else (2.53,2.53,2.64)
 fb,fe,ab,ae,rd,ri=(-1.27,-.08,-6.75,-5.30,2.21,1.995) if big else (-1.02,-.06,-5.95,-4.51,1.00,.745)
 front=fuse(x(fb,0.09,rb,0,rbf),x(fe,.12,rbf,0,rd),x(.09,.46,r,0,rd))
 # second retainer relieved at pinion, pilot does not protrude into gear teeth
 part('nose', 'cap',front)
 rear=fuse(x(ab-.22,ae,rb,0,rbr),x(ab-.22,ab,rbr,0,rd),cylx(b-.22,a+ab-.22,rb,0,rd),cylx(b-.38,b-.22,5.04 if big else 3.0,0,1.54 if not big else rd))
 part('backPilot','cap',rear)
 t=-7.42 if big else -6.25
 end=b-.38
 baseRad=R+.04
 sleeve=x(t,.09,r,0,baseRad)
 if big:sleeve=sleeve.cut(box(b-1,b+1.5,-10,-4,-1.75,1.75))
 else:sleeve=sleeve.cut(box(b-1,b+.47,-9,-4,-1.7,1.7))
 sleeve=fuse(sleeve,x(0,.09,R+.04,0,rb))
 # pilot over stator OD by annular bond at continuous stator land
 part('statorBond','film',x(-3.94,-1.91,baseRad,0,R))
 if big:
  tail=cylx(end,a+t,r,0,5.04).cut(box(b-1,b+1.5,-10,-4,-1.75,1.75))
  tail=fuse(tail,cylx(b-2.08,end,r,0,5.04).cut(box(b-1,b+1.5,-10,-4,-1.75,1.75)),cylx(b-2.48,b-2.08,r,0,6.09),cylx(b-2.77,b-2.48,r,0,5.4))
 elif last:
  tail=cylx(end,a+t,5.52,0,3.0).cut(box(b-1,b+1.5,-10,-4,-1.75,1.75))
  rim=x(t,t+.45,r,0,5.52).cut(box(b-1,b+.47,-9,-4,-1.7,1.7))
  rim=rim.cut(x(t-.1,t+.46,baseRad))
  tail=fuse(tail,cylx(end,a+t,6.18,0,5.50).cut(box(b-1,b+1.5,-10,-4,-1.75,1.75)),cylx(b-1.78,end,2.70,0,1.91))
  # join at short end, with a seat for the PCB
  tail=fuse(tail,cylx(end-.17,end,3.50,0,2.60),cylx(b-1.81,b-1.78,2.71,0,2.49),cylx(a+t-.13,a+t,r,0,6.1).cut(box(b-1,b+.47,-9,-4,-1.7,1.7)))
 else:
  tail=cylx(b-1.75,a+t,r,0,5.05)
  tail=fuse(tail,cylx(end,a+t,5.08,0,3.0),cylx(b-2,b-1.75,r,0,5.79))
  tail=tail.cut(box(b-.65,b+.47,-9,-4,-1.80,1.80))
 sleeve=fuse(sleeve,tail)
 if not big and not last:sleeve=sleeve.cut(box(b-1.76,b-1.46,4.39,7.,-.07,1.28))
 if big:sleeve=sleeve.cut(box(b-2.081,b-1.79,-9,-4.54,-.1,1.31))
 split('barrel',sleeve)
 if not big:
  part('magGlue','film',cylx(b-.32,b-.29,.70),g,'rotor')
  part('shaftNew','shaft',cylx(b-.29,a+.16,.745),g,'rotor')
  part('magNew','mag',cylx(b-.90,b-.32,1.00 if not last else 1.34),g,'rotor')
  if not last:part('ICNew','sensor',box(b-1.75,b-1.17,-1,1,-1,1))
 # Spindle axial thrust lands against the bearing races.
 for nm,l,h in [('A',fb-(.15 if big else .12),fb-.025),('B',ae+.025,ae+.15)]:
  part('race'+nm,'pin',x(l,h,rd-.08,0,ri),g,'rotor')
 # carrier rails from stator face, on each side of spur
 z=4.65 if big else 3.4
 u=a+(2 if big else 1.90);v=u+1.49
 h=2.66 if big else 2.37
 rr=4.10 if big else 3.16
 webs=[]
 for side in [-1,1]:
  c,e=(rr,rr+.80) if side>0 else (-rr-.80,-rr)
  webs.append(box(a+.46,v,c,e,-1.05,2.87))
 cross=box(u,v,-rr-.80,rr+.80,1.4,z+1.82).cut(cylx(u-.1,v+.1,1.45,z))
 cross=fuse(cross,*webs)
 part('thrustBridge','frame',cross)
 # cheeks join main bridge, worm-tip bushing and output-race shoulders
 if not big:
  for sign in [-1,1]:
   c,e=(3.78,5.08) if sign>0 else (-5.08,-3.78)
   plate=box(v,0,c,e,-1.94,2.32)
   endcap=cyly(0,0,c,e,2.43)
   plate=fuse(plate,endcap).cut(y(c-.1,e+.1,2.13))
   if sign<0:
    plate=fuse(plate,y(-3.78,-3.31,2.38,1.38),y(-3.31,-3.02,2.42,2.33))
   part('cheek'+str(int(sign>0)),'frame',plate)
   lo,hi=(-5.32,-3.78)if sign<0 else (3.78,5.32)
   part('seat'+str(int(sign>0)),'bush',y(lo,hi,2.13,.953))
   lo,hi=(-5.59,-5.35)if sign<0 else (5.35,5.59)
   part('stop'+str(int(sign>0)),'fix',y(lo,hi,1.47,.94),k,'joint')
  tip=box(h,h+1,-2.22,2.22,1.76,z+1.78).cut(cylx(h-.1,h+1.1,1.45,z))
  for aa,bb in [(1.93,2.22),(-2.22,-1.93)]:
   tip=fuse(tip,box(.40,h+.45,aa,bb,2.58,3.58),box(-1.21,1.,aa if aa>0 else -3.78,3.78 if aa>0 else bb,2.56,3.58),box(-1.21,-.08,3.78 if aa>0 else -4.25,4.25 if aa>0 else -3.78,2.32,3.58))
  tip=tip.cut(y(-5.1,-3.78,2.43)).cut(y(3.78,5.1,2.43))
  part('endBridge','lid',tip)
  part('jointHead','sensor',box(-.66,.66,-2.99,-2.49,1.32,2.15))
  part('magBond','film',y(-1.58,-1.53,1.42,.98),k,'joint')
 else:
  p=fuse(box(v,0,-4.70,-3.,-2.2,2.47),y(-4.70,-3,2.58)).cut(y(-4.8,-2.9,2.13))
  part('palmStrut','frame',p)
  tip=box(h,3.37,-3.8,1.77,3.77,6.37).cut(cylx(h-.1,3.5,1.45,z))
  tip=fuse(tip,box(.40,3.37,-3.79,-3.1,2.42,3.94))
  tip=tip.cut(y(-5.1,-3.78,2.43)).cut(y(3.78,5.1,2.43))
  tip=tip.cut(p)
  part('endBridge','lid',tip)
  part('stopA','fix',y(-4.88,-4.73,1.35,.94),0,'crank')
  part('stopB','fix',y(-2.97,-2.68,1.35,.94),0,'crank')
def build():
 add.clear();omit.clear()
 for i in range(4):mechanism(i)
 for p in ['L3','L4','L5']:
  omit.update(p+'_'+s for s in ['inputAxis','tailHub','outputSeatA','outputSeatB','jointIC'])
  if p!='L5':omit.add(p+'_tailSensor')
 omit.add('CENTER_sharedPCB')
 for i,(x,w) in enumerate([(18.55,.20),(18.85,.20)]):put('C_card'+str(i),'pcb',2,cylx(x,x+w,5.75))
 put('C_screen','shim',2,cylx(18.75,18.85,4.0))
 put('C_epoxy','film',2,cylx(18.75,18.85,5.75,0,4.0))
 import links
 links.links(sys.modules[__name__])
 import guard
 guard.install(sys.modules[__name__])
 return add
def emit():
 build()
 a={};records=[]
 for n,(c,g,s,r) in add.items():
  vs,fs=s.tessellate(.002,.115)
  a[n+'_v']=np.array([p.toTuple() for p in vs]);a[n+'_f']=np.array(fs)
  records.append([n,c,g,r,len(s.Solids()),s.Volume()])
 print('made',len(records),'multiple',[(n,k)for n,c,g,r,k,v in records if k!=1])
 np.savez('new.npz',**a)
 Path('new.json').write_text(json.dumps([records,sorted(omit),paint]))
if __name__=='__main__':emit()
