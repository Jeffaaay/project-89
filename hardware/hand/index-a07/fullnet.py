"""Check all A07 external copper nodes including T2, wrist and the paired rear boards."""
from entry7 import *
from net7 import nearby
import networkx as nx
ck,gr=model()
e=json.load(open('electronics/endpoints.json'))
cu={**load('copper'),**load('tailCu'),**load('busCu'),**make_entry()}
acf=sorted(ck.mesh("X4_ACF").decompose(),key=lambda a:a.bounding_box()[2])
assert len(acf)==15
rows=[]
for i,k in enumerate(acf,1):
 z='J3.'+str(i)
 t=asmesh(k)
 for n in ['M3','M4']:
  a=e[n]['pads'][z];x,y,b=a['xyz']
  r=patch(t,0,x);box=sh.box(y-.235,b-.080,y+.235,b+.080)
  assert a['net']==e['M3']['pads'][z]['net'] and box.intersection(r).area>.06
  for q,h in e[n]['pads'].items():
   if q==z or q[:2]!='J3': continue
   _,u,v=h['xyz'];assert sh.box(u-.235,v-.080,u+.235,v+.080).intersection(r).area==0
  rows.append([n,z,a['net'],round(box.intersection(r).area,7)])
 cu['bridge_'+a['net']]=t
assert len(cu)==373
models={n:obj(fm(t)) for n,t in cu.items()}
name=lambda n:n.rsplit('_',1)[1]
print('pieces',len(cu),flush=True)
count=cross=joins=0;nearest=(1,'','');bad=[]
graph=nx.Graph()
graph.add_nodes_from(cu)
for a,b in itertools.combinations(cu,2):
 count+=1
 same=name(a)==name(b)
 if not same:cross+=1
 if nearby(cu[a].bounds,cu[b].bounds)<-.03:continue
 dd=gap(models[a],models[b])
 if not same:
  nearest=min(nearest,(dd,a,b))
  if dd<1e-6:bad.append([a,b,float(dd)])
 elif dd<1e-6:joins+=1;graph.add_edge(a,b)
print(count,cross,joins,nearest,bad[:8],flush=True)
alias=list(csv.DictReader(open('electronics/wrist23.csv')))
assert {r['wrist_alias']for r in alias}=={name(n)for n in cu if n.startswith('Port_')}
# Merge through the appropriate board net. Traces, passives and internal IC pins on those boards are checked separately.
for r in csv.DictReader(open('dynamic/pcb7.csv')):
 n=r['board'];k=r['wire'];t=name(k);assert e[n]['pads'][r['ref']]['net']==t
 graph.add_edge(k,n+'-'+t)
for n,j,t,area in rows: graph.add_edge('bridge_'+t,n+'-'+t)
for z in ('GND','3V3','SDA','SCL'):graph.add_edge('Tap_'+z,'T2-'+z)
for n in sorted(cu):
 if n.startswith('Port_'):graph.add_edge(n,'W-'+name(n))
results=[]
for cc in nx.connected_components(graph):
 ports=sorted(n for n in cc if n.startswith('W-'))
 results.append([len(cc),','.join(ports),','.join(sorted(n for n in cc if n not in cu)),','.join(sorted(cc))])
print('component count',len(results),'no port',[(r[0],r[2],r[-1][:50]) for r in results if not r[1]],flush=True)
with open('fullnet.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['nodes','wrist','board_net','members']);w.writerows(results)
json.dump(dict(checks=count,different=cross,joins=joins,min_mm=nearest,wrong=bad,ACF=rows),open('fullnet.json','w'),indent=1)
assert not bad and len(results)==23 and all(r[1] and ',' not in r[1] for r in results)
