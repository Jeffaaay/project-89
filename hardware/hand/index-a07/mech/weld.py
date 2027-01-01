from integral import *
# Ray-access screen only. 0.12 mm diameter at workpiece, 30 mm inspection standoff.
def beam(o,d,active,off=.0):
 q=o+d*off;r=o+d*30
 x=np.eye(3)[np.argmin(abs(d))];x=np.cross(x,d);x/=np.linalg.norm(x)
 rot=np.column_stack([x,np.cross(d,x),d])
 t=fcl.CollisionObject(fcl.Cylinder(.060,30-off),fcl.Transform(rot,(q+r)*.5))
 box=np.vstack((np.minimum(q,r)-.061,np.maximum(q,r)+.061))
 mind=100.;name=''
 for a in active:
  if (np.minimum(box[1],bb(a)[1])-np.maximum(box[0],bb(a)[0])).min()<-.5:continue
  z=gap(t,obj(a))
  if z<mind:mind=z;name=a
  if z<1e-7:break
 return max(0.,mind),name
def trial(scenario,x,y,r,h,sense,parts,off):
 for a in range(0,360,5):
  z=math.radians(a);dir=np.array([math.cos(z),0.,math.sin(z)])
  v=np.array([x,y,-1.2])+dir*r
  u=math.radians(h)
  d=np.cos(u)*dir+sense*np.array([0.,math.sin(u),0.])
  gap,n=beam(v,d,parts,off)
  rows.append([scenario,x,y,r,h,a,off,gap,n,int(gap>1e-7)])
def check():
 from cofeed import preset
 r=preset();d=next(u for u in r if u['label']=='join rockers to axle ends')
 active=d['fixed']+d['moving']
 for x,car in [(-31,'PALM_301'),(-14.5,'MCP_303')]:
  for h in [15,25,35,45,60]:
   trial('stock_side',x,2.2,.94,h,-1,active,.30)
  for radius in [.55,.75,.825]:
   trial('stock_through',x,3.,radius,90,1,[n for n in active if n!=car],.0)
 r=preset(True);d=next(u for u in r if u['label']=='integral sleeve and elbow onto spindle')
 active=d['fixed']+d['moving']
 for h in [60,75,90]:trial('sleeve_end',-14.5,-7.64,.94,h,-1,[n for n in active if n not in ['L2_sleeve','L2_keyshaft']],.0)
 for a,r in [('stock_through',.8),('sleeve_end',.94)]:
  for w in [.1,.2,.25]:
   for T in (126.2489253,346.8189312):
    # annular fusion zone width w in the radial direction or axial bond depth w over post OD
    req=T/(2*math.pi*r*r*w)
    stress.append([a,r,w,T,req])
 for a,r,w in [('plain_post',.94,0),('sleeve_side',.94,1.17)]:
  for T in (126.2489253,346.8189312):
   req=T/(2*math.pi*r*r*w)if w>0 else 2*T/(math.pi*r**3)
   stress.append([a,r,w,T,req])
 dumpcsv('optical.csv','scenario x y r tilt_deg azimuth_deg ignored_mm nearest_limit_0p5mm blocker clear',rows)
 dumpcsv('joint-demand.csv','scenario r_mm thickness_mm T_Nmm required_MPa',stress)
 for sel in dict.fromkeys(tuple(r[:5])for r in rows):
  s=[q for q in rows if tuple(q[:5])==sel]
  print(sel,'clear',sum(q[-1]for q in s),len(s),'offenders',Counter(q[-2]for q in s if q[-1]==0))
if __name__=='__main__':
 rows=[];stress=[];check()
