from lash import *
def wheel(half):
 p=piv[2];t=M['L4_wheel'].copy()
 v=t.vertices-p
 a,b,c=v.T
 rr=np.hypot(a,c);th=np.arctan2(c,-a);fr=(th+.25*b/2.6)*26/(2*np.pi)
 th+=np.where(rr>2.,np.sign(fr-np.round(fr))*(half-.209)*2*np.pi/26,0.)
 t.vertices=np.c_[-rr*np.cos(th),b,rr*np.sin(th)]+p
 assert t.is_volume
 return fm(t)
def sample(w,h,j,offset):
 p=piv[2];d=p+[0,0,3.40+offset]
 left=turn('L4_worm',d,np.array([1.,0.,0.]),180*j)
 if offset:
  r=rot('x',180*j);c=p+[0,0,3.40];left=obj(BV('L4_worm'),d-r@c,r)
 def collide(v):
  t=rot('y',360*j/26+v);return fcl.collide(left,obj(w,p-t@p,t),fcl.CollisionRequest(),fcl.CollisionResult())>0
 if collide(0):return [np.nan]*2
 return [onset(collide,s,360/26)for s in [-1,1]]
rows=[]
for h in [.209,.238,.245,.248,.250,.252,.254]:
 w=wheel(h)
 for offset in [0.,-.01,.01,-.02,.02]:
  v=np.array([sample(w,h,j/16,offset) for j in range(16)])
  m=np.isfinite(v).all(1)
  low,high,side=(np.min(v[m].sum(1)),np.max(v[m].sum(1)),np.min(v[m]))if m.any()else(np.nan,np.nan,np.nan)
  spur=max(float(r['spur_deg'])for r in csv.DictReader(open('lash.csv'))if r['part']=='L4')/13.
  for gapmm in [.05,.02,.012,.01,0.]:
   total=high+spur+np.degrees(gapmm/2.6)
   rows.append([h,offset,gapmm,len(v),sum(~m),low,high,side,total,int(m.all() and total<1)])
 print(rows[-25],flush=True)
with open('loop.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['half_tooth_pitch','offset_mm','endplay_mm','phases','clash','wheel_min_deg','wheel_max_deg','min_side_deg','upper_deg','nominal_screen']);w.writerows(rows)
for h in [.238,.245,.248,.250,.252,.254]:
 print(h,[(r[1],int(r[4]),round(r[8],4))for r in rows if r[0]==h and r[2]==.012],flush=True)
