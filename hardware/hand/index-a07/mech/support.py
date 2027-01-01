from validate import *
import networkx as nx
from collections import Counter
def audit(r):
 allparts=r[-1]['fixed']+r[-1]['moving']
 rows=[];G=nx.Graph();G.add_nodes_from(allparts)
 for n,b in itertools.combinations(allparts,2):
  if np.min(np.minimum(bb(n)[1],bb(b)[1])-np.maximum(bb(n)[0],bb(b)[0]))<-.3:continue
  z=gap(obj(n),obj(b))
  if z>.3:continue
  if z<1e-6:G.add_edge(n,b)
  rows.append((n,b,z))
 dumpcsv('mounts.csv','part peer nominal_gap_mm',rows)
 print('components',sorted(map(len,nx.connected_components(G))))
 print('isolated',list(nx.isolates(G)))
 for q in sorted(nx.connected_components(G),key=len):print(len(q),' '.join(sorted(q)[:25]))
 d=[]
 for n in allparts:
  z,b=min([(z,u if x==n else x)for x,u,z in rows if n in(x,u)]or [(None,'')])
  d.append([n,G.degree(n),b,z,' '.join(sorted(G.neighbors(n)))])
 dumpcsv('mounts-parts.csv','part contact_degree nearest gap_mm mesh_touch',d)
 # Join subassemblies only through specific clearance interfaces and ideal journal fits
 links=[]
 def edge(a,b,reason):
  z=gap(obj(a),obj(b))
  links.append([a,b,reason,z]);G.add_edge(a,b)
 for m in ['L1','L3','L4','L5']:
  k=lambda s:m+'_'+s
  for a,b in [('frontBearing','inputAxis' if m=='L1' else 'shaftNew'),('rearBearing','inputAxis' if m=='L1' else 'shaftNew'),('support1','wormBack'),('support2','wormTip')]:edge(k(a),k(b),'journal')
  if m=='L1':
   edge(k('outputSeatA'),k('output'),'single journal')
  else:
   for j in '01':edge(k('seat'+j),k('keyshaft'),'journal')
 for j in '01':edge('PALM_302','Rivet_'+j,'captured pin')
 edge('MCP_bushing','L2_keyshaft','journal')
 print('supported',sorted(map(len,nx.connected_components(G))))
 dumpcsv('clearance-links.csv','support part type mesh_gap_mm',links)
def torque():
 rows=[]
 for p in '1345':
  L=2.90 if p=='1' else 2.30;R=1.995 if p=='1'else .745
  for motor_torque in ([3.,10.5]if p=='1'else [1.2,4.2]):
   for coverage in [.25,.5,1.]:
    area=math.pi*R*2*L*coverage
    rows.append([p,motor_torque,L,R,coverage,area,motor_torque/area/R])
 dumpcsv('retention.csv','motor torque_Nmm length_mm ri_mm coverage wetted_mm2 required_MPa',rows)
def check_shaft():
 n='L1_frontDriver';s='L1_spur';r=Z[n];m='A04stock';Z[m]=A
 M[m]=tm.Trimesh(A[n+'_v'],A[n+'_f']);M[m].merge_vertices(digits_vertex=6)
 results=[]
 for a in [m,n]:
  for shift in [-.05,-.025,0,.025,.05]:
   z=gap(tr(a,[shift,0,0]),obj(s))
   v=(V(a).translate([shift,0,0])^V(s)).volume()
   results.append([a,shift,z,v])
 dumpcsv('shoulder.csv','driver relative_dx_mm nearest_mesh_mm overlap_mesh_mm3',results)
 print(results)
if __name__=='__main__':
 full();r=steps();audit(r);torque();check_shaft()
