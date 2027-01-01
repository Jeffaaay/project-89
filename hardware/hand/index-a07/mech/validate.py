from scan import *
from collections import Counter
def posed(d,seed,role):
 if role=='moving' and seed.startswith('Rivet'):
  return seed+{'form_inside':'0','form_outside':'1'}.get(d['path'],'')
 if role=='fixed' and '_Tcap' in seed and d['label']=='joint sensor onto ledge':return seed+'straight'
 return seed
def special(a,b,ix):
 # Nominal coaxial pairs, only in the explicitly specified free-entry direction of steps().
 p,n=a.split('_',1);q,m=b.split('_',1)
 axial={'frontBearing':'nose','rearBearing':'backPilot','support1':'thrustBridge','support2':'endBridge','collar1':'wormBack','spur':'wormBack'}
 if p==q and ix==0:
  if axial.get(n)==m:return 'axial'
  if n in ('raceA','raceB','rotorBond') and m in ('inputAxis','shaftNew'):return 'axial'
 if p==q and ix==(2 if p=='L3'else 1):
  if (n,m) in [('seat0','cheek0'),('seat1','cheek1'),('output','hub'),('outputSeatA','palmStrut'),('bushing','rail'),('keyshaft','hub'),('hub','keyshaft')]:return 'axial'
  if n in ('stopA','stopB','stop0','stop1') and m in ('output','keyshaft'):return 'axial'
 if ix==1 and a in ('MCP_stop0','MCP_stop1') and b=='L2_keyshaft':return 'axial'
 if a=='L3_keyshaft' and b=='ARM2_elbow' and ix==2:return 'axial'
 if n.startswith('barrel') and ((p==q and m in ('nose','backPilot','stator','statorBond','palmPCB','board')) or q=='C' and m.startswith('card')):return 'barrel'
 if p==q and n in ('palmStrut','cheek0','cheek1') and m=='endBridge':return 'arc'
 if (a,b) in [('MCP_rail','L1_palmStrut'),('ARM4_drive','L5_barrel0'),('ARM4_drive','L4_keyshaft'),('ARM5_drive','L5_keyshaft'),('ARM2_elbow','L2_keyshaft')]:return 'arc'
 return ''
def test(d,h,offset=False):
 st=np.array(d['start']);L=np.linalg.norm(st);n=math.ceil(L/h);ix=np.argmax(abs(st)); ff=[];nc=0
 v=st/L
 # shifted samples (not used in geometry selection)
 lengths=np.arange(n)*h+.5*h if offset else np.arange(n)*h
 lengths=np.unique(np.r_[0.,lengths[lengths<L],L])[::-1]
 ts=lengths[:,None]*v
 for seed in d['moving']:
  a=posed(d,seed,'moving'); ja=bb(a)
  for ob in d['fixed']:
   b=posed(d,ob,'fixed');jb=bb(b)
   if np.any((np.minimum(ja[1]+np.maximum(0.,st),jb[1])-np.maximum(ja[0]+np.minimum(st,0.),jb[0]))<1e-7): continue
   ov=np.minimum(ja[1]+ts,jb[1])-np.maximum(ja[0]+ts,jb[0])
   ind=np.nonzero((ov>1.e-7).all(axis=1))[0]
   if len(ind)==0:continue
   classification=special(a,b,ix);nc+=len(ind)
   points=[];vols=[];err=False
   for j in ind:
    t=ts[j]
    if not fcl.collide(tr(a,t),obj(b),fcl.CollisionRequest(),fcl.CollisionResult()):continue
    points.append(lengths[j])
    if classification:continue
    if V(a).is_empty() or V(b).is_empty():err=True;continue
    u=V(a).translate(t)^V(b)
    if u.status()!=md.Error.NoError:err=True;continue
    vols.append((max(0.,float(u.volume())),lengths[j]))
   if points:
    mv,where=max(vols) if vols else (None,None)
    flag=classification or ('unresolved' if err else 'blocked' if mv>1.e-7 else 'face')
    ff.append([d['id'],a,b,len(points),min(points),max(points),mv,where,flag])
 return ff,nc,len(lengths)
def run(r,h,stem,offset):
 rows=[];allhits=[];allpairs=set(); totals=[0,0,0,0]
 for d in r:
  for pair in itertools.product(d['fixed'],d['moving']):
   pair=tuple(sorted(pair));assert pair not in allpairs;allpairs.add(pair)
  if d['path']=='preformed': continue
  ff,nc,n=test(d,h,offset);allhits+=ff
  failed=[row for row in ff if row[-1]in ('blocked','unresolved')]
  if failed:print('failed',d['id'],d['label'],failed,flush=True)
  rows.append([d['id'],d['label'],d['path'],len(d['moving']),len(d['fixed']),*d['start'],n,nc,len(ff),len(failed)])
  totals=np.add(totals,[n,nc,len(ff),int(len(failed)>0)])
 assert len(allpairs)==math.comb(len(r)+1,2)
 print(stem,'groups',len(r)+1,'operations',len(r),'pairs',len(allpairs),'slides',len(rows),'samples,pair_poses,contacts,failed_slides',totals,'flags',Counter(a[-1] for a in allhits),flush=True)
 dumpcsv(stem+'.csv','id step class moving fixed dx dy dz samples all_bbox_hits pairs_contact pairs_failed',rows)
 dumpcsv(stem+'-pairs.csv','id moving installed samples_hit first_offset_mm last_offset_mm max_mm3 at_mm treatment',allhits)
def build():
 full();r=steps()
 Path('sequence.json').write_text(json.dumps(r,indent=1))
 paths=[A4/'a4.json',A4/'a4.npz',A5/'new.json',A5/'new.npz',A5/'flex/flex.npz',A4.parent.parent/'outputs/P89-A05/A05.step']
 paths+=[Path(x+'.'+y) for x in ['../fixed','../electronics/mcp','../dynamic/dynamic','delta']for y in ('npz','json')]
 Path('hashes.json').write_text(json.dumps({os.path.relpath(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in paths},indent=2))
 return r
if __name__=='__main__':
 r=build()
 run(r,.25,'selected',False)
 run(r,.10,'held',True)
