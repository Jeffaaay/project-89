from fixed import *
def remap(n,u,v):
 m=M[n].copy()
 p=np.array(m.vertices)
 for j in range(0,len(p),4):
  q=p[j:j+4];ax=1 if u==2 else 2
  q[:,ax]=q[:,ax].mean()+(q[:,ax]-q[:,ax].mean())*v/.11
 m.vertices=p
 return m
def bus():
 # loft fixed rails 1.20 x 0.075
 def rail(n,g,P,u):
  P=np.array(P);v=np.eye(3)[u]*.6;t=np.eye(3)[3-u]*.0375
  z=np.array([P-v-t,P+v-t,P+v+t,P-v+t]).transpose(1,0,2).reshape(-1,3)
  q=np.arange(len(z)-4);w=q//4*4+(q+1)%4
  f=np.vstack([np.array([q,w,w+4]).T,np.array([q,w+4,q+4]).T,[[0,2,1],[0,3,2]],np.array([[0,1,2],[0,2,3]])+len(z)-4])
  s=tm.Trimesh(z,f,process=False)
  if s.volume<0:s.invert()
  add7(n,'flex',g,s)
 rail('B0_palm',0,[[-53.28,-8.75,-.6],[-42,-8.20,-.6],[-28,-6.35,-.6],[-23,-3.90,-.6],[-17.27,-3.90,-.6]],2)
 add7('B1_turn','clip',1,rect(-8.71,-8.31,-5.95,1.2,6.125,7.325))
 rail('B1_roof',1,[[-8.31,.6,7.27],[-2.77,.6,7.27]],1)
 rail('B2_in',2,[[5.79,.6,5.235],[7.42,.6,5.235],[9.80,.6,6.50],[18.35,.6,6.50]],1)
 rail('B2_out',2,[[19.25,6.5,.6],[27.8,6.5,.6],[30.18,5.235,.6],[34.83,5.235,.6]],2)
 rail('B3_out',3,[[43.39,7.065,.6],[44.70,7.065,.6],[46.6,5.85,2.62],[48.43,4.35,4.35]],2)
 for n,i in [('B2_in_pad',3),('B2_out_pad',4)]:
  bl=local(i,'barrel1')
  op=rect(-18.58,-18.30,4.17,6.8,-.85,2.08)
  bl-=op
  bl-=disk(0,-18.59,-18.475,5.81,5.01,axis='x')
  pads=disk(0,-18.55,-18.475,5.67,5.2,axis='x')^rect(-19,-18,.01,3.61,-6.,6.)
  add7('X%d_Mseat1'%i,'adh',2,pads.transform(tx(i)[:3,:]))
  add7('L%d_barrel1'%i,'lid',2,bl.transform(tx(i)[:3,:]))
  pad=rect(-18.55,-18.35,3.07,4.68,-.69,1.89)+rect(-18.55,-18.35,4.30,6.55,0,1.20)
  add7(n,'junction',2,pad.transform(tx(i)[:3,:]))
  # center pad under straight run
  bd=rect(-16.0,-11.9,6.25,6.4625,.10,1.10)-bl
  add7('X%d_busBond'%i,'adh',2,bd.transform(tx(i)[:3,:]))
 # diagonal fanout backs M5, shift away from local capacitor
 ad=rect(48.43,48.67,.55,2.05,.55,2.05)
 ad=ad.rotate((45,0,0)).translate((0,1.21,-.31))
 # define diamond in the plane using actual pad locations
 poly=shp.Polygon([(0.18,1.38),(1.38,.18),(1.70,.50),(2.17,.97),(.97,2.17),(.50,1.70)])
 m=tm.creation.extrude_polygon(poly,.24,engine='manifold')
 t=np.eye(4);t[:3,:3]=np.eye(3)[:,[1,2,0]];t[0,-1]=48.43
 add7('B3_out_pad','junction',3,V('B3_out_pad')+solid(m.apply_transform(t)))
 # same face for power and clocks in M1
 add7('B0_palm_pad','junction',0,V('B0_palm_pad'))
 # interposer with conductive ACF land stack in annular zone
 E=V('C_epoxy')
 dots=[]
 for j in range(15):
  z=(j-7)*.26
  dots.append(rect(18.75,18.85,-4.87,-4.43,z-.075,z+.075))
 dots=md.Manifold.batch_boolean(dots,md.OpType.Add)
 add7('C_epoxy','film',2,E-dots)
 add7('X4_ACF','metal',2,dots)
 # branch to palm output encoder at MCP, bridge under a formed flange
 # wrap the top of the rail; avoid slotting its narrow load-bearing section
 a=np.linspace(0,np.pi/2,20)
 cross=np.vstack(([ -3.9,-.75],[-3.9,-.16],np.c_[-3.27-.63*np.cos(a),-.14+.63*np.sin(a)],np.c_[-1.45+.67*np.sin(a),-.18+.67*np.cos(a)],[-.78,-1.38]))
 f=strip(cross,-18.27,.92,.08)
 f=f.transform(np.eye(4)[[2,0,1],:])
 f=f+rect(-18.65,-16.0,-.82,-.74,-1.695,-.705)
 f=f-rect(-18.85,-17.7,-4.02,-3.57,-.9,0)
 f=f+rect(-18.72,-17.82,-3.9375,-3.8625,0,.06)
 f=f-rect(-18.85,-17.7,-4.02,-3.8625,-1.,0.)
 f+=rect(-18.68,-17.86,-4.04,-3.9375,-1.12,.04)
 add7('X2_tail','flex',0,f)
 add7('X2_foot','adh',0,rect(-18.65,-17.89,-3.24,-3.075,-.05,.45))
 # branch on L1 support, local retaining pads for motor PCB and output bus
 for i in range(2):
  rim=disk(0,-53.529,-53.48,6.,5.38,axis='x').translate((0,0,-1.2))
  rim=rim ^ rect(-54,-53,-3.6,3.6,-8,6)
  rim=rim ^ rect(-54,-53,-7.9 if not i else .01,-.01 if not i else 7.9,-8,6)
  # rear retaining surface alternative
  bl=V('L1_barrel%d'%i)
  groove=disk(0,-53.94,-53.87,6.09,5.34,axis='x').translate((0,0,-1.2))
  add7('L1_barrel%d'%i,'frame' if not i else 'lid',0,bl-groove)
  face=(bl^groove)^rect(-54,-53.88,-3.6,3.6,-8,6)
  add7('X1_Mseat%d'%i,'adh',0,face)
 # L5 upper secondary retaining contact
 bl=local(5,'barrel1')
 a=disk(0,-18.09,-17.975,2.56,1.96,axis='x')
 add7('L5_barrel1','lid',3,(bl-a).transform(tx(5)[:3,:]))
 add7('X5_Mseat1','adh',3,((disk(0,-18.03,-17.975,2.46,2.06,axis='x')^rect(-19,-17,.01,3,-3,3))).transform(tx(5)[:3,:]))
def construct():
 build();bus()
if __name__=='__main__':
 construct();save7('fixed',X7,G7,C7,rot7)
 from trial import mods,Scan
 mods();t=Scan()
 print('full',len(t.t)); errs,near=t.query('ALL',False)
 for l in errs:
  if not ('rotorBond' in l[0] or 'rotorBond' in l[1] or 'statorBond' in l[1] or 'endBridge' in l[1]):print('BAD',*l)
 for n in ['X2_tail','X4_ACF','B3_out_pad','X5_tail','X4_tail','B2_in_pad','X1_Mseat1','X4_Mseat1']:
  print(n,len(t.t[n].split(only_watertight=False)),near[n])
