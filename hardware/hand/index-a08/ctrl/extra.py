from cases import *
from statistics import median
from itertools import groupby
def describe(file,field):
 rows=list(csv.DictReader(open(D/(file+'.csv'))))
 with open(D/(file+'_summary.csv'),'w',newline='')as out:
  w=csv.writer(out)
  w.writerow(['Hz',field,*'groups N pass fail min_mm max_mm return_mm bottom_ms Fmax_N Fmed_N Wmed Wmax nonpad_N depth_mm pre_mm worstF_jit_T_eta_gap_lat'.split()])
  for val,rs in groupby(sorted(rows,key=lambda r:(r['Hz'],r[field])),key=lambda r:(r['Hz'],r[field])):
   rs=list(rs)
   def stat(key,fn=max):return round(fn([float(x[key])for x in rs]),4)
   n=int(stat('count',sum));valid=int(stat('hold_pass',sum))
   peak=max(rs,key=lambda x:float(x['peak_contact_N']))
   line=[*val,len(rs),n,valid,n-valid,stat('min_mm',min),stat('max_mm'),stat('return_mm'),stat('bottom_ms',min),stat('peak_contact_N'),stat('peak_contact_N',median),stat('Wmean',median),stat('Wmean'),stat('nonpad_N'),stat('penetration_mm'),stat('pre_mm'),'/'.join(peak[k]for k in 'jit temp efficiency gap_deg latency'.split())]
   w.writerow(line);print(*line)
describe('pair','case')
describe('stress','key_N')
if (D/'pairstress.csv').exists():describe('pairstress','key_N')
if (D/'pairslow.csv').exists():describe('pairslow','case')
if (D/'pairloads.csv').exists():describe('pairloads','key_N')
