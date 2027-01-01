from cofeed import *
from access import fixture
import access
def copper(r,stem):
 path='../dynamic/continuous'
 x=np.load(path+'.npz')
 conductors=[u[0] for u in json.load(open(path+'.json'))];rows=[];counts=[]
 for n in conductors:
  Z[n]=x
  assert not V(n).is_empty(),n
 def cu(assembly):
  prefixes=[]
  for key,pfx in [('B0_palm','proximal'),('B2_out','distal'),('X3_tail','X3'),('X4_tail','X4'),('X5_tail','X5')]:
   if key in assembly:prefixes.append(pfx)
  return [n for n in conductors if n.split('_')[0] in prefixes]
 count=0;allidx=set()
 for d in r:
  if d['path']=='preformed':continue
  mov=d['moving'];fix=d['fixed']
  movcu=cu(mov);fixcu=cu(fix)
  for a,b in [(movcu,fix+fixcu),(mov,fixcu)]:
   if not a or not b:continue
   ix=d['id'];count+=len(a)*len(b)
   h,n,num=test({**d,'moving':a,'fixed':b},.10,True)
   fail=[j for j in h if j[-1]in ('blocked','unresolved')]
   if fail:print('hit',d['id'],d['label'],len(fail),fail[:5],flush=True)
   rows+=h;counts.append([ix,d['label'],len(a),len(b),n,num,len(fail)])
   allidx.add(ix)
 dumpcsv(stem+'-cu-pairs.csv','id moving installed samples_hit first_offset_mm last_offset_mm max_mm3 at_mm treatment',rows)
 dumpcsv(stem+'-cu.csv','id label moving installed bbox_pairs samples fail',counts)
 Path(stem+'-cu.sha256').write_text(hashlib.sha256(Path(path+'.npz').read_bytes()).hexdigest())
 print('copper',len(conductors),'slide ids',len(allidx),'pairs',count,'pair poses',sum(q[4]for q in counts),'failed pairs',sum(q[6]for q in counts),flush=True)
if __name__=='__main__':
 use='--integral'in sys.argv
 stem='cofeed-integral' if use else 'cofeed'
 r=preset(use)
 if '--cofeed' not in sys.argv:sys.argv.append('--cofeed')
 Path('sequence-'+stem+'.json').write_text(json.dumps(r,indent=1))
 paths=[A4/'a4.json',A4/'a4.npz',A5/'new.json',A5/'new.npz',A5/'flex/flex.npz',A5/'flex/flex.json',A4.parent.parent/'outputs/P89-A05/A05.step']
 paths+=[Path(x+'.'+y)for x in ['../fixed','../electronics/mcp','../dynamic/dynamic','../dynamic/continuous','../shell7','delta']+(['integral'] if use else [])for y in ('npz','json')]
 Path(stem+'-hashes.json').write_text(json.dumps({os.path.relpath(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in paths},indent=2))
 run(r,.25,stem+'-select',False);run(r,.1,stem+'-held',True)
 access.rows=[];fixture(r)
 copper(r,stem)
