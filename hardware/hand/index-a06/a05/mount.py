from check import *
import networkx as nx
hits,touch,skip,neighbors=json.load(open('raw.json'))
G=nx.Graph()
G.add_nodes_from(N)
G.add_edges_from(x[:2]for x in hits+touch)
pairs=[]
def edge(n,b,process):
 z=gap(obj(BV(n)),obj(BV(b)))
 pairs.append([n,b,process,round(z,6),int(z<1.e-4)])
for a in ['L1','L3','L4','L5']:
 for x,y,process in [('statorBond','stator','radial bond'),('statorBond','barrel0','radial bond'),('statorBond','barrel1','radial bond'),('nose','barrel0','shoulder'),('nose','barrel1','shoulder'),('backPilot','barrel0','shoulder'),('backPilot','barrel1','shoulder'),('frontBearing','nose','bore+shoulder'),('rearBearing','backPilot','bore+shoulder'),('thrustBridge','nose','landing'),('support1','thrustBridge','retaining fit'),('support2','endBridge','retaining fit'),('wormBack','spur','integral or welded'),('wormBack','collar1','swage'),('wormBack','collar2','integral'),('wheel','hub','integral'),('hub','output'if a=='L1'else 'keyshaft','hub joint')]:
  edge(a+'_'+x,a+'_'+y,process)
 if a=='L1':
  edge('L1_endBridge','L1_palmStrut','landing')
  edge('L1_palmStrut','L1_thrustBridge','landing')
 else:
  for k in '01':
   edge(a+'_cheek'+k,a+'_thrustBridge','landing')
   edge(a+'_cheek'+k,a+'_endBridge','landing')
   edge(a+'_seat'+k,a+'_cheek'+k,'retaining fit')
   edge(a+'_keyshaft',a+'_stop'+k,'collar')
  edge(a+'_magGlue',a+'_magNew','bond')
  edge(a+'_magGlue',a+'_shaftNew','bond')
  edge(a+'_jointPCB',a+'_cheek0','backer')
  edge(a+'_jointHead',a+'_jointPCB','chip')
for a,b in [('L3','C_card0'),('L4','C_card1'),('L1','L1_palmPCB'),('L5','L5_board')]:
 for k in '01':edge(a+'_barrel'+k,b,'lip')
for a,b in [('C_card0','C_epoxy'),('C_card1','C_epoxy'),('L2_keyshaft','ARM2_elbow'),('L3_keyshaft','ARM2_elbow'),('L4_keyshaft','ARM4_drive'),('L5_keyshaft','ARM5_drive'),('ARM4_drive','L5_barrel0'),('MCP_rail','MCP_bushing'),('MCP_rail','L1_palmStrut')]:edge(a,b,'joint')
with open('contact.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['part','support','connection','mesh_gap_mm','contact_0p1um']);w.writerows(pairs)
print('interfaces',len(pairs),'not touching',[(x,y,z)for x,y,t,z,v in pairs if not v])
def span(n,ax):
 d=bb[n][:,ax];return d[1]-d[0]
checks=[]
for i,p in enumerate(['L1','L3','L4','L5']):
 def dx(a,b):return bb[p+'_'+a][0,0]-bb[p+'_'+b][1,0]
 g1,g2=(dx('support1','collar1'),dx('collar2','support1')) if i!=1 else (dx('collar1','support1'),dx('support1','collar2'))
 j=2 if i==1 else 1
 def side(a,b):return bb[p+'_'+a][0,j]-bb[p+'_'+b][1,j]
 if i:g3,g4=side('seat0','stop0'),side('stop1','seat1')
 else:g3,g4=side('outputSeatA','stopA'),side('stopB','outputSeatA')
 print(p,np.round([g1,g2,g3,g4],5))
 for g,n in [(g1+g2,'worm'),(g3+g4,'output')]:
  for tolerance in [.005,.01,.02,.03]:
   errors=tolerance*np.array(list(itertools.product([-1.,1.],repeat=3)))
   cc=g+errors[:,0]-errors[:,1]-errors[:,2]
   checks.append([p,n,g,tolerance,cc.min(),cc.max(),int((cc<=1.e-8).sum()),len(cc)])
with open('tolerance.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['module','axis','nominal_mm','tolerance_per_dimension_mm','min_mm','max_mm','bind','corners']);w.writerows(checks)
