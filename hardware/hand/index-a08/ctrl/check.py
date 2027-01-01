"""Independent postprocessing of the saved animation traces and input fingerprints."""
from cases import *
import hashlib,numpy as np
def rows(f):return list(csv.DictReader((D/f).open()))
agg=rows('pair.csv')+rows('pairslow.csv')
assert len(agg)==240 and len(rows('frozen.csv'))==480 and len(rows('matched.csv'))==18
for r in agg:
 assert float(r['Imax'])<=.25
 if float(r['key_N'])==.6:
  assert int(r['hold_pass'])==5 and float(r['nonpad_N'])==0
 else:
  assert int(r['hold_pass'])==0
with (D/'tracecheck.csv').open('w',newline='')as f:
 w=csv.writer(f)
 w.writerow('Hz note first9_7_ms peak_mm return_mm time9_7_ms peak_N nonpad_N max_A max_encoder_step_deg'.split())
 for hz,fn in [(1,'tracePair1.csv'),(4,'tracePair4.csv'),(8,'tracePair.csv')]:
  a=np.loadtxt(D/fn,delimiter=',',skiprows=1)
  assert np.allclose(np.diff(a[:,0]),.0001)
  peakstep=np.max(abs(np.diff(np.vstack([np.zeros(4),a[np.rint(a[:,0]*1e4).astype(int)%10==0,11:15]]),axis=0)*[104,52,52,52]))*180/np.pi
  assert peakstep<180.
  for j,z in enumerate(a[a[:,0]>0].reshape(5,-1,18)):
   y=z[:,1]
   peak=max(y)
   ret=max(y[int(.94*len(y)):])
   ms=sum(y>=9.70)*.1
   first=z[np.flatnonzero(y>=9.70)[0],0]*1000
   assert 9.7<=peak<=10.5 and ret<=.5 and ms>=5 and np.max(abs(z[:,7:11]))<=.25
   w.writerow([hz,j+1,*np.round([first,peak,ret,ms,max(z[:,2]),max(z[:,16]),np.max(abs(z[:,7:11])),peakstep],6)])
base=Path(os.environ.get('WUJI_BODY',A.parent/'r26verify/motion/wuji'))
files=[A/name for name in ['strike.py','chord7.py','inertia7.py','mass7.json','chord_mux.csv','electronics/drive_dc.csv']]+[base/'mjcf/left.xml']+sorted((base/'meshes/left').glob('l_index*.STL'))
with (D/'inputs.sha256').open('w')as f:
 for path in files:
  label='A07/'+path.relative_to(A).as_posix() if path.is_relative_to(A) else 'WUJI_BODY/'+path.relative_to(base).as_posix()
  f.write(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+label+'\n')
print('ok')
