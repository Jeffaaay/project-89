from gearverify import *
def main():
 def rows(name):return list(csv.DictReader(open(D/('gear_'+name+'.csv'))))
 raw=rows('hold');assert len(raw)==1344
 for group,g in groupby(raw,key=lambda r:(r['policy'],r['hz'],r['F_N'])):
  data=list(g);assert len(data)==32
  ids={tuple(r[f]for f in ['case','bias_deg','eff','temp','lat'])for r in data}
  assert len(ids)==32 and all(r['cycles']=='5' for r in data)
  for r in data:
   rg=ranges(r['case'])
   assert np.array_equal(rg,np.array([float(r[f'full_l{i}_deg'])for i in [1,3,4,5]]))
   assert all(float(r[f'pk{i}_A'])<=.25000001 for i in [1,3,4,5])
 print('groups checked',len(raw))
 for r in rows('best_examples'):
  tag=''if r['case']=='mid'else '_'+r['case']
  z=np.loadtxt('gear_best'+tag+'.csv',delimiter=',',skiprows=1)
  assert z.shape==(9250,18)
  assert np.allclose(z[:,0],np.arange(-2999,6251)*.0001)
  pos=z[3000:,1].reshape(5,1250)
  assert np.min(pos.max(1))>=9.7 and np.max(pos)<=10.5
  assert np.min((pos>=9.7).sum(1))>=50 and np.max(pos[:,1175:])<=.5
  assert abs(float(r['peak_N'])-max(z[3000:,2]))<1e-6
  print(tag or 'mid', 'trace checked')
 for r in rows('summary'):
  if r['F_N']=='.50-.80':
   print(*[r[key]for key in 'policy hz ok peak_N min_mm max_mm bottom_ms return_mm maxstep_deg dlo dhi'.split()])
 if (D/'gear_timing.csv').exists():
  g=rows('timing')
  ts=np.array([[float(r['press%d_ms'%i])for i in range(1,6)]for r in g])
  spacing=np.diff(ts,axis=1)
  print(len(g),len(spacing.flatten()),np.min(spacing),np.max(spacing),np.median(abs(spacing-125.)),sum((abs(spacing-125.)>5.000001).flatten()),sum(int(r['repeats'])for r in g))
if __name__=='__main__':main()
