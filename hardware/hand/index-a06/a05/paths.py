from check import *
rows=[]
@lru_cache(None)
def bodies():
 from assembly import make
 return make()
qc=[]
def trial(label,moving,static,normal,distance,step=.125,mode='entry'):
 failures=[];allowed=[];events=0
 s=set(moving)
 distances=np.linspace(0.,distance,1+int(round(distance/step)))[1:]
 for a in s:
  for b in static:
   if b in s:continue
   A1=bb[a];B1=bb[b]
   dirs=distances[:,None]*np.array(normal)
   ok=np.all(np.minimum(A1[1]+dirs,B1[1])-np.maximum(A1[0]+dirs,B1[0])>1e-7,1)
   for j in np.where(ok)[0]:
    tr=dirs[j];events+=1
    if not fcl.collide(obj(BV(a),tr),obj(BV(b)),fcl.CollisionRequest(),fcl.CollisionResult()):continue
    if mode=='entry' and a.endswith('stop1') and b.endswith('keyshaft'):
     # Positive end of the shaft is a smooth Ø1.88 cylinder up to the shoulder.
     allowed.append((a,b));continue
    if mode=='entry' and 'barrel' in a and b=='L1_stator':
     u=bodies()[a][2].translate(tuple(tr))
     h=u.intersect(bodies()[b][2]).Volume()
     qc.append([a,b,float(distances[j]),h])
     if h<1.e-6:continue
    if a.endswith('keyshaft') and b.endswith(('stop0','stop1','_hub')) and mode=='entry' and ((normal[1]==-1 and a!='L3_keyshaft') or (normal[2]==-1 and a=='L3_keyshaft')):
     allowed.append((a,b));continue
    if a.endswith('barrel0') or a.endswith('barrel1'):
     if b.endswith(('statorBond','backPilot','stator','nose','board','palmPCB','card0','card1','barrel0','barrel1')) and mode=='entry':
      if not V(b).is_empty() and (V(a).translate(tr)^V(b)).volume()<1.e-6:continue
    failures.append((a,b,round(float(distances[j]),4)));break
 rows.append([label,mode,len(moving),len(static),len(distances),events,len(set(allowed)),len(failures),str(failures)])
 print(label,len(failures),failures[:5],flush=True)
for p in ['L1','L3','L4','L5']:
 grp=[n for n in N if n.startswith(p+'_')or(p in ('L3','L4')and n.startswith('C_'))]
 for k in (0,1):
  n=p+'_barrel'+str(k);v=np.eye(3)[2 if p=='L3' else 1]*(2*k-1)
  trial(n,[n],grp,v,9.)
  trial(n,[n],grp,-v,1.,mode='reverse')
 if p=='L1':continue
 out=[p+'_keyshaft',p+'_stop0']
 q=np.eye(3)[2 if p=='L3' else 1]
 trial(p+'_post',out,grp,-q,16.)
 trial(p+'_cap',[p+'_stop1'],grp,q,4.)
 trial(p+'_post_wrong',out,grp,q,3.,mode='reverse')
 # worm cartridge with both bearings, shaft stops and gear installed,
 # before cheeks. Negative control has end support already closed.
 drive=[p+'_'+c for c in ('thrustBridge','collar1','collar2','support1','wormBack','wormTip','worm','spur','support2')]
 motor=[n for n in grp if n.split('_')[1] in 'magGlue shaftNew driver rotor nose magNew raceA raceB stator barrel0 barrel1 frontDriver frontBearing rearBearing ICNew statorBond backPilot'.split()]
 trial(p+'_axial',drive,motor,[(-1 if p=='L3'else 1),0,0],4.)
 trial(p+'_axial_wrong',drive,motor+[p+'_endBridge'],[(-1 if p=='L3'else 1),0,0],4.,mode='late')
for p in ('L4','L3'):
 j=[n for n in N if n.startswith(p+'_') and 'barrel'not in n]
 trial(p+'_board',[n for n in N if n.startswith('C_')],j,[-1 if p=='L4'else 1,0,0],5.)
print('contact BREP',len(qc),max((v[-1]for v in qc),default=None))
json.dump(qc,open('sliding.json','w'))
with open('paths.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['test','mode','moved','context','offsets','bbox_events','fitting_contacts','failures','pairs']);w.writerows(rows)
