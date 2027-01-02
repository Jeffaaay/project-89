"""Cycles explainer. All geometry dimensional, except indicated exploded offsets and teaching aids."""
from pathlib import Path
D=Path(__file__).resolve().parent
A=D.parent/'A07/visual'
exec((A/'studio.py').read_text(encoding='utf8').replace("Z/'colors.json'","A/'colors.json'"))
Z=D/'render'
sc.name='P89 A11  /  F4'
sc.cycles.samples=12
sc.cycles.use_denoising=False
sc.view_settings.exposure=-.56
data=np.load(D/'motion.npz')
tracks=json.loads((D/'tracks.json').read_text())
from math import sin,cos,pi
def tone(n,s,mt=.2):
 m=mat[n]=bpy.data.materials.new(n);m.use_nodes=True
 u=m.node_tree.nodes.get('Principled BSDF').inputs
 u['Base Color'].default_value=color(s);u['Metallic'].default_value=mt;u['Roughness'].default_value=.39
for a,b in dict(honey='F79F12',tape11='DA7106',foam='F14256',navy='193A54',iBlue='116DB6',iGreen='06AC89',cu11='D56526',signal='BB5124',poly='FFE2A0',pale='D6E0EB',stone='97ABBD',dot='FFFBF5',bolt='596D82',tint='E18A1B').items():tone(a,b)
stage=col('Stage')
def clean():
 for o in list(stage.objects):
  d=o.data;bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(d)
def solid(n,v,f,c,fil=0):
 o=mesh(n,np.array(v),np.array(f),c,stage)
 if fil:
  m=o.modifiers.new('small radius','BEVEL');m.width=fil;m.segments=3;m.limit_method='ANGLE'
  o.modifiers.new('normals','WEIGHTED_NORMAL')
 return o
def box(n,c,r,m,fil=0):
 v=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5*r+c
 F=[]
 for a,b,d,e in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:F.extend([[a,b,d],[a,d,e]])
 return solid(n,v,F,m,fil)
def post(n,x,y,z,r,h,c,b=.04):
 p=np.arange(96)*2*pi/96;q=np.column_stack([r*np.cos(p)+x,r*np.sin(p)+y,np.zeros_like(p)])
 v=np.vstack([q+[0,0,z-h/2],q+[0,0,z+h/2]])
 f=[]
 for i in range(96):
  j=(i+1)%96
  f.extend([[i,j,i+96],[j,j+96,i+96]])
  if i>0 and j:f.extend([[0,j,i],[96,i+96,j+96]])
 return solid(n,v,f,c,b)
def strip(p):
 t=np.diff(p,axis=0)
 t=t/np.linalg.norm(t,axis=1)[:,None]
 t=np.vstack([t[0],t[:-1]+t[1:],t[-1]])
 t=t/np.linalg.norm(t,axis=1)[:,None]
 n=np.column_stack([-t[:,1],t[:,0]])*.0375
 l=np.column_stack([p-n,np.full(len(p),-.75)])
 r=np.column_stack([p+n,np.full(len(p),-.75)])
 v=np.stack((l,r,r+[0,0,1.5],l+[0,0,1.5]),axis=1).reshape(-1,3)
 i=np.arange(len(v)-4);j=i//4*4+(i+1)%4
 f=np.vstack([np.c_[i,j,j+4],np.c_[i,j+4,i+4],[[0,2,1],[0,3,2]],np.array([[0,1,2],[0,2,3]])+len(v)-4])
 o=solid('FPC',v,f,'tape11');o.data.materials.append(mat['tint'])
 for k in range(4,len(f)-4,8):
  o.data.polygons[k].material_index=1;o.data.polygons[k+1].material_index=1
def part(n,c,offset=(0,0,0),angle=0.):
 o=solid(n,data[n+'_v'],data[n+'_f'],c)
 o.location=offset;o.rotation_euler.z=angle
 return o
def smooth(x):
 return .5-.5*np.cos(pi*min(max(x,0.),1.))
def shot(n,eye,ctr,w):
 snap(n,eye,ctr,w,1240,570)
def layers(i):
 clean()
 e=1-smooth((i-5)/20)
 for s,l in [(1,'P'),(-1,'S')]:
  for n,k,x0,x1 in tracks:
   if k==l:box(n,[(x1+x0)/2,0,s*(.015+e*.314)],[x1-x0,4.,.018],'cu11' if s==1 else 'signal',.003)
  box('cover',[0,0,s*(.03075+e*.615)],[1.5,4.,.0135],'honey',.003)
 box('core',[0,0,0],[1.5,4.,.012],'poly',.002)
 for j in [-1,1]:
  if e<.03:box('end',[0,1.999*j,0],[1.5,.003,.075],'tape11')
 shot('l%03d'%i,(.965,-.66,.37+.23*(1-e)),(0,0,0),6.18-(1-e)*.73)
def reel(a):
 post('mandrel',0,0,-.25,2.29,2.28,'stone',.075)
 post('bore',0,0,.922,.95,.085,'navy',.028)
 post('boreCentre',0,0,.973,.527,.06,'pale',.02)
 post('mark',1.65*cos(a),1.65*sin(a),.93,.265,.094,'dot',.027)
def wind(i):
 clean()
 k,a,x,y,_,_=data['wind_info'][i]
 p=data['wind%d'%i]
 strip(p);reel(a)
 part('clip0','iBlue',angle=a)
 post('driver',x,y-.72,0,.675,2.,'iGreen',.045)
 post('driverBore',x,y-.72,1,.28,.075,'navy',.024)
 post('target',x-.468*cos(k/7.7),y-.72+.468*sin(k/7.7),1.012,.08,.04,'dot',.01)
 shot('w%03d'%i,(.002,-.73,1),(0.,-.68,-.13),27.9)
def bond(i):
 clean()
 e=1-smooth((i-4)/12)
 s=1-smooth((i-17)/13)
 # Split CAD for inspection only. At closure the pink areas are embedded in the jaws.
 part('jaw0','iBlue',(0,0,.61*s))
 part('jaw1','iBlue',(0,0,-.61*s))
 box('tail',[0,-.45,0],[1.5,2.18,.075],'honey',.009)
 for n,side in [('plus',1),('minus',-1)]:
  part(n,'foam',(0,0,side*(.255*e+.001)))
 shot('b%03d'%i,(1.15,-1.36,.65+.62*(1-s)),(0,.10,0),5.65-1.46*(1-s))
def flex(i):
 clean()
 p=data['play%d'%i];q=float(data['angles'][i]);a=-q*pi/180
 strip(p)
 post('pivot',0,0,-.22,2.26,1.9,'stone',.05)
 post('bearing',0,0,.78,1.73,.15,'pale',.04)
 post('shaft',0,0,.88,.86,.20,'navy',.05)
 post('shaftCap',0,0,.995,.42,.042,'bolt',.02)
 aa=np.array([cos(a),sin(a)])
 o=box('moving segment',[0,0,0],[8.0,1.34,.52],'iGreen',.18)
 o.location=(*list(aa*4),-1.3);o.rotation_euler.z=a
 post('end',*(aa*7.24),-1.,.38,.16,'dot')
 box('parent',[-4.7,0,-1.37],[7.8,1.74,.61],'iBlue',.21)
 part('clip0','iBlue');part('clip1','iGreen',angle=a)
 post('fixed',-2.80,.44,1.015,.218,.23,'iBlue',.024)
 post('mobile',5.5*cos(a)-.42*sin(a),5.5*sin(a)+.42*cos(a),1.015,.218,.23,'iGreen',.024)
 shot('f%03d'%i,(.01,-.4,1),(0,-1.,0),32.9)
if 'test' in sys.argv:
 for fun,indices in [(layers,[0,26]),(wind,[0,33,68]),(bond,[0,16,31]),(flex,[0,24,56])]:
  for i in indices:fun(i)
else:
 for fun,count,tag in [(layers,26,'l'),(wind,69,'w'),(bond,32,'b'),(flex,73,'f')]:
  if tag in sys.argv:
   for i in range(count):fun(i)
