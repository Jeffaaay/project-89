from ref import *
from functools import lru_cache
B=D/'base'
A=np.load(B/'a4.npz');C=np.load('new.npz')
new,omit,paint=json.load(open('new.json')); old=[r for r in json.load(open(B/'a4.json')) if r[0]not in omit]
fl=json.load(open('flex/flex.json'));T=dict(np.load('flex/flex.npz'))
if Path('flex/pads.json').exists():
 fl+=json.load(open('flex/pads.json'));T.update(dict(np.load('flex/pads.npz')))
meta=old+new+[[n,c,g,'flex',1,0.]for n,g,c in fl]
Fset=set(n for n,*_ in fl);oldset=set(n for n,*_ in old)
def read(n):
 p=A if n in oldset else T if n in Fset else C
 v=p[n+'_v'];f=p[n+'_f']
 t=tm.Trimesh(v,f,process=False);t.merge_vertices(digits_vertex=6)
 t.update_faces(t.nondegenerate_faces(height=1e-8));t.remove_unreferenced_vertices()
 if t.volume<0:t.invert()
 return t
M={n:read(n)for n,*_ in meta}
N=list(M); bb={n:m.bounds for n,m in M.items()};neighbors=[]
@lru_cache(None)
def BV(n):return fm(M[n])
@lru_cache(None)
def V(n):return solid(M[n])
def check():
 hits=[];touch=[];skip=[]
 for n,k in itertools.combinations(N,2):
  if n in oldset and k in oldset:continue
  a,c=bb[n],bb[k]
  if np.any(np.minimum(a[1],c[1])-np.maximum(a[0],c[0])<-.000001):continue
  neighbors.append((n,k))
  if np.any(np.minimum(a[1],c[1])-np.maximum(a[0],c[0])<.000001):
   if gap(obj(BV(n)),obj(BV(k)))<1e-5:touch.append((n,k))
   continue
  if V(n).is_empty()or V(k).is_empty():skip.append((n,k));continue
  if gap(obj(BV(n)),obj(BV(k)))>.00001:
   if not ((a[0]>=c[0]).all()and(a[1]<=c[1]).all()or(c[0]>=a[0]).all()and(c[1]<=a[1]).all()):continue
  v=(V(n)^V(k)).volume()
  if v>1.e-5:hits.append((n,k,round(v,7)))
  elif gap(obj(BV(n)),obj(BV(k)))<1.e-5:touch.append((n,k))
 print('hits',len(hits),*hits,sep='\n',flush=True)
 print('skip',skip,flush=True)
 json.dump([hits,touch,skip,neighbors],open('raw.json','w'))
def fill():
 E=[solid(m)for m in hand()]
 for p,ix,axis,h in [(piv[0],0,'y',10),(piv[1],2,'z',11.94),(piv[2],2,'y',11.94),(piv[3],3,'y',11.94)]:
  t=np.eye(4);t[:3,3]=p
  if axis=='y':t[:3,:3]=rot('x',90)
  E[ix]=E[ix]+solid(tm.creation.cylinder(radius=1.17,height=h,sections=80,transform=t))
 for j,(p,ax)in enumerate(zip(piv,['y','z','y','y'])):
  t=np.eye(4);t[:3,3]=p;t[:3,:3]=rot('x',90)if ax=='y'else np.eye(3)
  plug=solid(tm.creation.cylinder(radius=1.15,height=[15.94,16.1,15.9,15.9][j],sections=80,transform=t))
  E[1+j]=E[1+j]+plug
  if j==1:E[1]=E[1]+plug
 return E
def shell():
 e=fill()
 def bvh(u):
  a=u.to_mesh64()
  return obj(fm(tm.Trimesh(a.vert_properties[:,:3],a.tri_verts,process=False)))
 refs=[bvh(o) for o in e]; host={'L3':2,'L4':2,'L5':3,'C':2,'L1':0,'MCP':0}
 gauges={}
 for n,c,g,*_ in new:
  if n.endswith('keyshaft'):continue
  if n.startswith('Cover'):
   j=int(n[5]);base=e[j-1]+e[j-2]
   gauges[n]=[g,-1.,round((V(n)-base).volume(),6)]
   continue
  if n.startswith('Rivet'):g=0
  i=host.get(n.split('_')[0],g);d=gap(obj(BV(n)),refs[i])
  out=(V(n)-e[i]).volume() if d<.0001 else 0.
  if d>.0001 and not V(n).is_empty():
   r=V(n).bounding_box()
   if (V(n).simplify(.1)-e[i]).volume()>.01:out=(V(n)-e[i]).volume()
  gauges[n]=[i,round(d,5),round(out,5)]
 print('near',[(n,v)for n,v in gauges.items()if v[1]<.47 or v[-1]>.0001])
 json.dump(gauges,open('gauges.json','w'))
if __name__=='__main__':
 check();shell()
