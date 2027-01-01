"""Check denominators, match A10's retained rigid cases, then aggregate input-matched runs."""
from tracecheck import P,T,np,csv,emit
from itertools import product
from statistics import median
def read(tag):
 with tag.open()as fp:return list(csv.DictReader(fp))
def key(r):return tuple(float(r[k])for k in ('load_N','bias_deg','T_C','eta','delay_ms'))
def summarize(rows):
 def stat(col,fn=max):return fn([float(r[col])for r in rows])
 def extreme(col,fn=max):return '/'.join(map(str,key(fn(rows,key=lambda r:float(r[col])))))
 return dict(groups=len(rows),tests=5*len(rows),passed=int(stat('pass',sum)),all_five=sum(int(r['pass'])==5 for r in rows),press_fail=int(stat('n_press_fail',sum)),return_fail=int(stat('n_return_fail',sum)),faults=sum(int(r['ctrl_fault'])!=0 for r in rows),
  shallow_mm=stat('min_depth_mm',min),deep_mm=stat('max_depth_mm'),min_bottom_ms=stat('min_bottom_ms',min),worst_return_mm=stat('max_return_mm'),max_peak_N=stat('peak_N'),median_peak_N=median(float(r['peak_N'])for r in rows),
  median_W=stat('W',median),max_W=stat('W'),peak_A=stat('Ipk_A'),max_step_deg=stat('peak_step_deg'),pre_mm=stat('pre_mm'),nonpad_N=stat('other_N'),extra_entries=int(stat('noncontiguous',sum)),max_iters=int(stat('max_iter')),residual_rad=stat('max_constraint_rad'),float_excess_um=stat('float_excess_um'),peak_case=extreme('peak_N'),return_case=extreme('max_return_mm'),min_bottom_case=extreme('min_bottom_ms',min),shallow_case=extreme('min_depth_mm',min))
def main(complete):
 g=read(P/'grid.csv');ref=read(T/'drive/rigidgrid.csv')
 cols=list(ref[0])
 required=set(product((.5,.6,.65,.7,.75,.8,3.),(-.13,.13),(20,60),(.66,.77),(0,1)))
 modes=['ideal','C11']
 groups={t:{key(r):r for r in g if r['mode']==t} for t in modes}
 if complete:
  assert len(g)==224 and len(ref)==48
  assert all(set(grp)==required for grp in groups.values())
 for r in g:
  assert (float(r['Ipk_A'])<=.25 and int(r['n'])==5 and int(r['max_iter'])<32 and float(r['max_constraint_rad'])<1e-10 and float(r['dt_us'])==2.5 and float(r['lead_ms'])==4)
 pairs=[];audit=[]
 for row in ref:
  values=groups['ideal'].get(key(row))
  if not values:continue
  err=max(abs(float(row[c])-float(values[c]))for c in cols)
  assert err<=1e-7
  audit.append({**{c:row[c]for c in cols[:5]},'max_abs_24_columns':err})
 for k in sorted(required):
  if any(k not in groups[t]for t in modes):continue
  a,b=[groups[t][k]for t in modes]
  delta={c:a[c]for c in cols[:5]}
  for c in ('pass','max_return_mm','min_bottom_ms','peak_N','W','peak_step_deg'):
   delta[c+'_ideal']=a[c];delta[c+'_C11']=b[c]
   delta[c+'_change']=round(float(b[c])-float(a[c]),8)
  pairs.append(delta)
 summary=[]
 for t in modes:
  for f in (.50,.60,.65,.70,.75,.80,3.,'light'):
   rows=[r for k,r in groups[t].items() if (k[0]<=.8 if f=='light' else k[0]==f)]
   if len(rows)!=(96 if f=='light'else 16):continue
   item=dict(mode=t,load_N=f,**summarize(rows));summary.append(item)
   print(t,f,*[item[c]for c in 'passed tests faults max_peak_N worst_return_mm min_bottom_ms deep_mm'.split()])
 if complete:
  assert len(audit)==48 and len(pairs)==112 and len(summary)==16
  emit('summary.csv',summary);emit('paired.csv',pairs);emit('reproduced.csv',audit)
  emit('failures.csv',[r for r in g if r['pass']!='5' or int(r['ctrl_fault'])])
if __name__=='__main__':
 import sys
 main('preview'not in sys.argv)
