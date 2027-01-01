from pathlib import Path
import csv,numpy as np
D=Path(__file__).resolve().parent
z=np.loadtxt(D/'trace.csv',delimiter=',',skiprows=1)
assert np.isfinite(z).all() and z.shape==(9250,18) and np.allclose(np.diff(z[:,0]),.0001)
assert np.max(abs(z[:,7:11]))<=.25 and np.max(z[:,16])==0 and np.min(np.rad2deg(z[:,6]))>=-35
assert np.max(z[:3000,1])<.5
with (D/'notes.csv').open('w',newline='')as f:
 w=csv.writer(f)
 w.writerow('note first9_7_ms peak_mm return_mm hold_ms peak_N peakI1 peakI3 peakI4 peakI5'.split())
 for n,y in enumerate(z[3000:].reshape(5,-1,18)):
  where=np.flatnonzero(y[:,1]>=9.70)
  assert len(where)>=50 and max(y[:,1])<=10.5 and max(y[int(len(y)*.94):,1])<=.5
  w.writerow([n+1,*np.round([y[where[0],0]*1000,max(y[:,1]),max(y[int(len(y)*.94):,1]),.1*len(where),max(y[:,2]),*np.max(abs(y[:,7:11]),axis=0)],6)])
for file,n in [('hold',672),('corner',336),('stress',288),('sensitivity',100),('dry',128)]:
 rows=list(csv.DictReader(open(D/(file+'.csv'))));assert len(rows)==n
 for r in rows:
  if r['case']=='A08':continue
  assert float(r['dlo'])>=-35 and float(r['dhi'])<=79 and float(r['mlo'])>=-58 and float(r['mhi'])<=78 and float(r['plo'])>=-60 and float(r['phi'])<=120
  assert float(r['max_other_N'])==0 and float(r['pre_mm'])<=.5
print('verified')
