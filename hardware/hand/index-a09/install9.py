"""Integrate one-piece shafts, unchanged continuous feeds, plate cutout and new actuator closure."""
import os, sys, csv, json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'end'))
from feed9 import *
from collections import Counter
def write(stem,cols,rows):
 with (D/(stem+'.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def start():
 os.chdir(A/'mech')
 s.preset(True)
 s.Z['feed_motor']=s.Z['feed_signal']=np.load(A/'shell7.npz')
 os.chdir(D)
 reg()
 wires=np.load(D/'palm/leads9.npz')
 for n in ['L1_lead1','L1_lead2','L1_lead3']:
  s.Z[n]=wires;s.M.pop(n,None)
 u=np.load(D/'drive.npz')
 for n in ['L2_keyshaft','L2_sleeve','L2_fill']:
  s.Z[n]=u;s.M.pop(n,None)
 invalidate()
 r=json.loads((A/'mech/sequence-cofeed-integral-staged.json').read_text())
 subst={v['id']:v for v in json.load(open(E/'stages9_integral.json'))}
 assert set(subst)=={212,213,214,222,223,241,241.5},set(subst)
 for i,z in enumerate(r):
  if z['id'] in subst:
   row=subst[z['id']]
   assert z['moving']==row['moving'] and z['fixed']==row['fixed']
   r[i]=row
  if z['id'] in (206,208):
   z.update(path='preformed',label='single stock arm and shaft',start=[0,0,0])
  if z['id']>249:
   for role in ('moving','fixed'):
    if 'L2_sleeve'in z[role]:z[role].append('L2_fill')
 idx=next(i for i,t in enumerate(r)if t['id']==249)
 v=r[idx]
 r.insert(idx+1,dict(id=249.5,label='cure cylindrical joint at elbow',moving=['L2_fill'],fixed=v['moving']+v['fixed'],path='preformed',start=[0,0,0]))
 return r
def run():
 r=start();attached=conductors()
 json.dump(r,open(D/'stages.json','w'),separators=(',',':'))
 names=r[-1]['moving']+r[-1]['fixed']
 print('names',len(names),'stages',len(r),flush=True)
 # Two integral feed tails enter with B0, 241.5 is repositioning within an existing assembly.
 assert len(set(names))==len(names)==len(r)+2
 assert set(names)=={n for n,*_ in json.load(open(A/'visual/assembly.json')) if not n.startswith(('ref','case','skin','bench'))}|{'L2_sleeve','L2_fill'}
 rec=[];bb=[];hits=[]
 for d in r:
  if d['path']=='preformed':continue
  def check(a,b,kind,off=True,ds=.1):
   h,ct,n=s.shift({**d,'moving':a,'fixed':b},ds,off)
   bad=[u for u in h if u[-1]in ('blocked','unresolved')]
   for u in h:hits.append([kind,*u])
   if bad:print('FAIL',kind,d['id'],bad[:4],flush=True)
   return [d['id'],kind,d['label'],len(a),len(b),n,ct,len(h),len(bad)]
  m,b=d['moving'],d['fixed'];a,c=attached(m),attached(b)
  rec.append(check(m,b,'core'))
  for first,second,kind in [(a,b+c,'lines'),(m,c,'vs_lines')]:
   if first and second:bb.append(check(first,second,kind))
  if d['id'] in (42,212,241.5,249,255):print('progress',rec[-1],flush=True)
 for n,rows in [('assembly',rec),('lines',bb)]:
  write(n,'stage scope label moving fixed samples pairs contacts failed',rows);print(n,len(rows),len(set(t[0] for t in rows)),np.sum(np.array([t[5:]for t in rows]),axis=0),flush=True)
 write('fit','scope stage moved fixed samples first last mm3 at_mm type',hits)
 print('contact types',Counter(x[-1]for x in hits))
 # Model all nominally preformed bodies and moving names in the declared order, including previously omitted rivet blanks.
 for n in ('Rivet_0','Rivet_1'):
  print(n,s.bb(n).flatten())
 q={k:v for n in list(s.M) if n.endswith('straight') or n.startswith('Rivet_')for k,v in [(n+'_v',s.mesh(n).vertices),(n+'_f',s.mesh(n).faces)]}
 np.savez_compressed(D/'visual'/'formed.npz',**q)
if __name__=='__main__':run()
