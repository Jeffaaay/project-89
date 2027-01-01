from board import *
from dc import save
def field(a,b,obs):
 u=b-a; l=np.linalg.norm(u)
 if l<1e-9:return np.zeros(3)
 u/=l; r=obs-a; d=r@u; s=r-d*u; ss=s@s
 if ss<1e-14:return np.zeros(3)
 return .1*np.cross(u,s)/ss*(d/np.sqrt(d*d+ss)-(d-l)/np.sqrt((d-l)**2+ss))
def lines(tag):
 b=Board.load(tag);S=specs()[tag]
 T=np.vstack([S[k]for k in ['u','v','N']])
 def world(q):return P(q)@T+S['origin']
 def point(p,l):return tuple(np.round([*p,0 if l=='F'else -b.t],6))
 for n in sorted(set(p['n']for p in b.pads.values()if p['n'][0]in 'UVW')):
  g=nx.Graph()
  phases=[p for p in b.tracks if p['n']==n]
  for p in phases:g.add_edge(point(p['a'],p['l']),point(p['b'],p['l']))
  for p in b.vias:
   if p['n']==n:g.add_edge(point(p['c'],'F'),point(p['c'],'B'))
  names={a[:2]:p for a,p in b.pads.items()if p['n']==n}
  j='J3'if tag=='M4'else 'J1'
  def nearest(p):return min(g,key=lambda q:math.dist(q,point(p['c'],p['l'])))
  path=nx.shortest_path(g,nearest(names[j]),nearest(next(p for k,p in names.items()if k!=j)))
  assert len(path)==len(g) and len(g)==len(phases)+sum(p['n']==n for p in b.vias)+1
  for a,c in zip(path,path[1:]):yield n,world(a),world(c)
def run():
 routes=[]
 for k in ['M3','M4','M5']:routes.extend(list(lines(k)))
 for n,p in specs()['M3']['pads'].items():
  if n.startswith('J3') and p['net'][0]in'UVW':routes.append((p['net'],P(p['xyz']),P(specs()['M4']['pads'][n]['xyz'])))
 rows=[]
 for k,obs in [('M3',[18.29,0,0]),('M4',[19.31,0,0]),('M5',[49.33,0,0])]:
  byphase={n:sum((field(a,b,P(obs)) for label,a,b in routes if n==label),start=np.zeros(3))for n in mph(3)}
  for phasepairs in itertools.product(['UV','VU','VW','WV','WU','UW'],repeat=3):
   total=sum((byphase[pair[0]+i]-byphase[pair[1]+i] for pair,i in zip(phasepairs,'345')),start=np.zeros(3))
   f=np.linalg.norm(total[1:])
   rows.append(dict(reader=k,M3=phasepairs[0],M4=phasepairs[1],M5=phasepairs[2],By_mT_per_A=total[1],Bz_mT_per_A=total[2],inplane_mT_per_A=f,B025=f*.25,B055=f*.55,B165=f*1.65))
  g=[r for r in rows if r['reader']==k]
  print('worst',max(g,key=lambda p:p['B055']),'budget .165mT',sum(r['B055']>.165 for r in g))
 save('phasebias',rows)
if __name__=='__main__':run()
