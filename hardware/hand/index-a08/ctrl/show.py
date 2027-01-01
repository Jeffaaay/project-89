import csv,sys
from itertools import groupby
for p in sys.argv[1:]:
 rows=list(csv.DictReader(open(p+'.csv')))
 scores=[]
 for val,g in groupby(rows,lambda x:x['case']):
  gg=list(g)
  def ext(k,f=max):return round(f(float(x[k]) for x in gg),3)
  scores.append((sum(int(x['hold_pass']) for x in gg),-ext('peak_contact_N'),val,ext('min_mm',min),ext('return_mm'),ext('bottom_ms',min),ext('Wmean'),*[float(gg[0]['u'+str(i)]) for i in range(1,12)]))
 for r in sorted(scores,reverse=True)[:16]:print(r)
