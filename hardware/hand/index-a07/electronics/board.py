import os,sys,itertools,ctypes,collections,math,json,random
from endpoints import *
from shapely.geometry import Point, LineString, Polygon, box
from shapely.affinity import rotate,translate
from shapely import contains_xy
from shapely.ops import unary_union
from collections import OrderedDict,defaultdict
from ctypes import c_int,c_void_p
import networkx as nx
from functools import lru_cache
@lru_cache()
def engine():
 lib=ctypes.CDLL(str(D/'path.dll')).search_c
 lib.argtypes=[c_int,c_int,c_void_p,c_int,c_int,c_int,c_int,c_void_p]
 lib.restype=c_int
 return lib
class Board:
 def __init__(self,tag,outline,t,grid=.025,gap=.055,edge=.10,via=.2,drill=.08):
  self.name=tag;self.outline=outline; self.t=t;self.grid=grid;self.gap=gap;self.edge=edge;self.via=via;self.drill=drill
  self.pads={};self.tracks=[];self.vias=[];self.parts={};self.width={};self.default=.065
 def pad(self,id,net,layer,x,y,w,h,k='rect',ang=0,cut=None):
  p=Point(x,y).buffer(w/2,quad_segs=40) if k=='circle' else box(x-w/2,y-h/2,x+w/2,y+h/2)
  if cut:
   a,b=cut;u=x+a*w/2;v=y+b*h/2
   p=p.difference(Polygon([(u,v),(u-.1*a,v),(u,v-.1*b)]))
  if ang:p=rotate(p,ang,origin=(x,y))
  self.pads[id]=dict(n=net,l=layer,p=p,c=(x,y),wh=(w,h),k=k,ang=ang,cut=cut)
 def track(self,n,l,a,b,width=None):
  w=width or self.width.get(n,self.default)
  self.tracks.append(dict(n=n,l=l,p=LineString([a,b]).buffer(w/2,quad_segs=18),a=a,b=b,w=w))
 def hole(self,n,c):
  self.vias.append(dict(n=n,l='*',p=Point(*c).buffer(self.via/2,quad_segs=40),c=c))
 def geom(self):
  return [*self.pads.items(),*[('v'+str(i),p) for i,p in enumerate(self.vias)],*[('s'+str(i),p) for i,p in enumerate(self.tracks)]]
 def check(self):
  xx=self.geom();g=nx.Graph();g.add_nodes_from([n for n,p in xx]); mn=(100,'~','~');viaedge=(100,'~','~');bad=[]
  import shapely
  sp=shapely.STRtree([p['p'] for _,p in xx])
  for i,(a,p) in enumerate(xx):
   for j in sp.query(p['p'],predicate='dwithin',distance=.55):
    if i>=j:continue
    b,q=xx[j]
    if p['l']!=q['l'] and '*' not in [p['l'],q['l']]:continue
    d=p['p'].distance(q['p'])
    if p['n']==q['n']:
     if d<1e-6:g.add_edge(a,b)
    else:
     mn=min(mn,(d,a,b))
     if d<self.gap-1e-5:bad.append((round(d,5),a,b))
    if '*' in [p['l'],q['l']] and not (a.startswith('s') or b.startswith('s')): viaedge=min(viaedge,(d,a,b))
  edge=min((p['p'].distance(self.outline.boundary) if self.outline.contains(p['p']) else -1,a) for a,p in xx)
  netcc=defaultdict(list);geo=dict(xx)
  for s in nx.connected_components(g):netcc[geo[next(iter(s))]['n']].append(sorted(a for a in s if a in self.pads))
  opens={n:v for n,v in netcc.items() if len(v)>1}
  return dict(opens=opens,clear_min=mn,edge_min=edge,bad=bad,via_pad_min=viaedge,pads=len(self.pads),vias=len(self.vias),segments=len(self.tracks),nets=len(netcc))
 def save(self):
  def meta(p):return {k:v for k,v in p.items() if k!='p'}
  d=dict(n=self.name,t=self.t,outline=[list(self.outline.exterior.coords)]+[list(p.coords) for p in self.outline.interiors],pads={a:meta(p)for a,p in self.pads.items()},tracks=list(map(meta,self.tracks)),vias=list(map(meta,self.vias)),via=self.via,drill=self.drill,grid=self.grid,gap=self.gap,edge=self.edge,parts=self.parts)
  (D/(self.name+'.json')).write_text(json.dumps(d,indent=1))
 @staticmethod
 def load(name):
  d=json.loads((D/(name+'.json')).read_text())
  b=Board(name,Polygon(d['outline'][0],d['outline'][1:]),d['t'],d['grid'],d['gap'],d['edge'],d['via'],d['drill']);b.parts=d['parts']
  for a,p in d['pads'].items():b.pad(a,p['n'],p['l'],*p['c'],*p['wh'],p['k'],p['ang'],p['cut'])
  for p in d['tracks']:b.track(p['n'],p['l'],p['a'],p['b'],p['w'])
  for p in d['vias']:b.hole(p['n'],p['c'])
  return b
def sensor(tag):
 m=specs()[tag];i=int(tag[1])
 outline=Point(0,0).buffer(m['outer_r'],quad_segs=128)
 if m['hole_r']>0: outline=outline.difference(Point(0,0).buffer(m['hole_r'],quad_segs=128))
 b=Board(tag,outline,m['t'])
 for a,p in m['pads'].items():b.pad(a,p['net'],p['face'],*p['xy'],*p['wh'],ang=p['deg'])
 if tag[0]=='T':
  for j,n in zip(['A1','A2','B1','B2','C1','C2'],['3V3',m['strap'],'NC_INT','GND','SDA','SCL']):
   x=(ord(j[0])-66)*.4
   y=1.735+(-.2 if j[1]=='1' else .2)
   b.pad('U1.'+j,n,'F',x,y,.23,.23,'circle')
  for j,n in enumerate(['3V3','GND'],1): b.pad('C1.'+str(j),n,'F',-1.67,.605+(1.5-j)*.47,.32,.28)
  b.parts={'U1':'TMAG3001A2YBGR','C1':'100nF_0201_6V3','J1':'ACF_4'}
 else:
  for j,n in enumerate(['SCLK','NC_MGL','GND','GND','MISO','NC_ERR','CS'+str(i),'MOSI','NC_NVM','NC_IRQ','NC_MGH','NC12','3V3','NC14'],1):
   if j<=3 or 8<=j<=10:
    x,y=(-1,(2-j)*.4) if j<=3 else (1,(j-9)*.4)
    w,h=.7,.2;cut=(-x,1 if y>0 else -1)if y else None
   else:
    x,y=((j-5.5)*.4,-1)if j<=7 else ((12.5-j)*.4,1)
    w,h=.2,.7;cut=(1 if x>0 else -1,-y)if abs(x)>.5 else None
   b.pad('U1.'+str(j),n,'F',x,y,w,h,cut=cut)
  c=m['parts']['C1']
  for j,n in enumerate(['3V3','GND'],1):b.pad('C1.'+str(j),n,c['face'],c['xy'][0]-(j-1.5)*.47,c['xy'][1],.28,.32)
  b.parts={'U1':'MA736GGU','C1':'1uF_0201_6V3'}
  for name in [v.split('.')[0] for v in b.pads if v.startswith('J')]:b.parts[name]='ACF_'+str(sum(k.startswith(name+'.') for k in b.pads))
  b.width.update({n:.10 for n in set(p['n'] for p in b.pads.values()) if n[0] in 'UVW'})
 return b
class Search:
 def __init__(self,b):
  self.b=b;g=b.grid;self.g=g;self.hole=b.via/2
  x,y,r,t=b.outline.bounds
  self.x=np.arange(math.floor(x/g)-3,math.ceil(r/g)+4)*g
  self.y=np.arange(math.floor(y/g)-3,math.ceil(t/g)+4)*g
  self.w=len(self.x);self.h=len(self.y);self.wh=self.w*self.h;self.path=np.zeros(self.wh*2,dtype=np.int32)
  self.base={};self.obs={}; self.pads=defaultdict(list)
  for k,p in b.pads.items():self.pads[p['n']].append(k)
  self.fixed=b.geom()
 def coords(self,m):
  u=m%self.wh
  return tuple(np.round([self.x[u%self.w],self.y[u//self.w]],6))
 def idx(self,p):
  x,y=p['c'];return (p['l']=='B')*self.wh+round((y-self.y[0])/self.g)*self.w+round((x-self.x[0])/self.g)
 def stamp(self,p,r):
  poly=p.buffer(r,quad_segs=9)
  a,b,c,d=poly.bounds
  u,v=self.x.searchsorted([a-.0001,c+.0001]);s,t=self.y.searchsorted([b-.0001,d+.0001])
  row,col=np.nonzero(contains_xy(poly,self.x[None,u:v],self.y[s:t,None]))
  return ((row+s)*self.w+col+u).astype(np.int32)
 def init(self,n,w):
  b=self.b
  if w not in self.base:
   def mask(r):return (~contains_xy(b.outline.buffer(-b.edge-r-.003),self.x[None,:],self.y[:,None])).ravel().astype('uint8')
   f=mask(w/2);v=mask(self.hole);self.base[w]=np.concatenate([f,f,v])
   cache=[]
   for a,p in self.fixed:
    j=self.stamp(p['p'],w/2+b.gap+.002);v=self.stamp(p['p'],self.hole+b.gap+.002)
    q=np.concatenate([j,self.wh+j]) if p['l']=='*' else j+(self.wh if p['l']=='B' else 0)
    cache.append((p['n'],q,v+2*self.wh))
   self.obs[w]=cache
  occ=self.base[w].copy()
  for net,f,v in self.obs[w]:
   if net!=n:occ[f]=1
   occ[v]=1
  return occ
 def route(self,n,w,prev,via_cost=160,turn=12):
  b=self.b;occ=self.init(n,w)
  for k,(_,m) in prev.items():
   if w not in m:
    j=[]
    for layer,p in m['mix'].items():
     f=self.stamp(p,w/2+b.gap+.002);v=self.stamp(p,self.hole+b.gap+.002)+2*self.wh
     if layer in ('F','*'):j.append(f)
     if layer in ('B','*'):j.append(f+self.wh)
     j.append(v)
    m[w]=np.concatenate(j)
   occ[m[w]]=1
  group=self.pads[n];pts={k:self.idx(b.pads[k]) for k in group}
  G=nx.Graph()
  for k,j in itertools.combinations(group,2):
   a,c=b.pads[k],b.pads[j]
   G.add_edge(k,j,weight=math.dist(a['c'],c['c'])+(.38 if a['l']!=c['l']else 0))
  edges=sorted(nx.minimum_spanning_tree(G).edges(data=True),key=lambda e:e[2]['weight'])
  start,end=len(b.tracks),len(b.vias)
  for k,j,d in edges:
   s,t=pts[k],pts[j]
   length=engine()(self.w,self.h,occ.ctypes.data,s,t,via_cost,turn,self.path.ctypes.data)
   if not length:
    b.tracks=b.tracks[:start];b.vias=b.vias[:end];return None
   p=self.path[:length];dv=np.diff(p);p=p[np.r_[True,dv[1:]!=dv[:-1],True]]
   for f,h in zip(p,p[1:]):
    a=self.coords(f);c=self.coords(h)
    if f//self.wh!=h//self.wh:
     b.hole(n,a);occ[self.stamp(b.vias[-1]['p'],self.hole+.06)+2*self.wh]=1
    else:b.track(n,'B' if f>=self.wh else 'F',a,c,w)
  tr=b.tracks[start:];vs=b.vias[end:];b.tracks=b.tracks[:start];b.vias=b.vias[:end]
  mix=defaultdict(list)
  for p in tr+vs:mix[p['l']].append(p['p'])
  return ((tr,vs),dict(mix={l:unary_union(pl) for l,pl in mix.items()}))
 def run(self,attempts=20,seed=1,first=None):
  b=self.b;r=random.Random(seed);best=None
  order=[n for n,v in self.pads.items()if len(v)>1]
  order.sort(key=lambda n:(first.index(n) if first and n in first else 100, -b.width.get(n,0),-len(self.pads[n])))
  self.log=[]
  for j in range(attempts):
   prev={};fail=[]
   for n in order:
    ans=self.route(n,b.width.get(n,b.default),prev,via_cost=160 if j%2==0 else 300)
    if ans:prev[n]=ans
    else:fail.append(n)
   nvia=sum(len(vs) for (_,vs),_ in prev.values())
   self.log.append([b.name,seed,j,' '.join(order),' '.join(fail),len(fail),nvia])
   if best is None or (len(fail),nvia)<best[:2]:
    best=(len(fail),nvia,prev,fail,order)
    print(b.name,j,'fail',fail,'via',nvia,flush=True)
   if not fail:break
   order=fail+[n for n in order if n not in fail]
   if j%3==2:
    rest=order[len(fail):];r.shuffle(rest);order=fail+rest
  for (tr,vs),_ in best[2].values(): b.tracks+=tr;b.vias+=vs
  return best[-2]
