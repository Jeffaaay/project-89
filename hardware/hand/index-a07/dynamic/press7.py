from cofeed7 import *
from scipy.spatial import ConvexHull
import fcl
def tool(ax,sign):
 xy=[pt['xyz'][1:]for n,pt in json.load(open(D.parent/'electronics/endpoints.json'))['M5']['pads'].items()if n.startswith('J1')]
 poly=sh.MultiPoint(xy).convex_hull.buffer(.11,join_style=2)
 t=np.eye(4);t[:3,:3]=np.eye(3)[:,[1,2,0]];t[0,-1]=48.
 head=tm.creation.extrude_polygon(poly,.43,engine='manifold').apply_transform(t)
 p=np.array([48.,.79,.79]);q=np.array([48.27,1.38,1.38])
 q[ax]=sign*10.
 if sign<0:p[ax]=1.30
 bar=box(p,q)
 return tm.boolean.union([head,bar],engine='manifold')
def main():
 seq=json.load(open(D.parent/'mech/sequence-cofeed.json'))
 r=next(r for r in seq if r['label']=='distal preform')
 active=list(set(r['fixed']+r['moving']))
 rows=[]
 for ax,sgn in [(2,-1),(2,1),(1,-1),(1,1)]:
  press=tool(ax,sgn)
  tag='M5_stamp'+('y'if ax==1 else'z')+str(sgn)
  Z[tag]=press;bb[tag]=press.bounds
  vectors=[-.10*np.eye(3)[0]+p*sgn*np.eye(3)[ax] for p in np.arange(10,-.001,-.05)]+[-p*np.eye(3)[0]for p in np.arange(.095,-.0001,-.005)]
  for n,v in enumerate(vectors):
   close=[]
   for other in active:
    if nearby(press.bounds+v,bb[other])<-.20:continue
    d=gap(obj(trans(tag),v),fixed(other))
    if d<.2:close.append((d,other))
   hit=sorted(set(o for d,o in close if d<1e-7 and o!='B3_out_pad'))
   low=min((a for a in close if a[1]!='B3_out_pad'),default=(.20,''))
   rows.append([tag,ax,sgn,n,*v,*low,' '.join(hit)])
  print(tag,press.is_volume,sum(bool(row[-1])for row in rows[-len(vectors):]),min(rows[-len(vectors):],key=lambda v:v[7]))
  if ax==2 and sgn==-1:
   m=sh.Polygon(press.vertices[press.vertices[:,0]>48.4299,1:]).convex_hull
   q=patch(Z['B3_out_pad'],0,48.43)
   print('bearing area',m.intersection(q).area,m.area,flush=True)
   write7('pressTool',{tag:(3,'tool',press)})
 table('press7.csv','name axis sign step x y z nearest_mm peer collision',rows)
if __name__=='__main__':main()
