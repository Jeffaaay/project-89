import csv
from collections import defaultdict
def read(n):return list(csv.DictReader(open(n+'.csv')))
r=read('move')
sel=[]
for b in sorted(set(v['board']for v in r)):
 d=[b]
 for mode in ['axial','lateral','clock','tilt']:
  q=[v for v in r if v['board']==b and v['mode']==mode]
  for axis in sorted(set(v['axis']for v in q)):
   for sign in [-1,1]:
    v=[row for row in q if row['axis']==axis and sign*float(row['value'])>0 and int(row['hits'])>0]
    val=float(v[0]['value']) if v else None
    d.append(val or '-')
    sel.append([b,mode,axis,sign,val,v[0]['peer']if v else None])
 print(*d)
with open('first_hit.csv','w',newline='')as fd:
 w=csv.writer(fd);w.writerow(['board','mode','axis','sign','first_at_mm_or_deg','peer']);w.writerows(sel)
for n in ['insert','anchor_path','rail_corner','grip']:
 try:r=read(n)
 except FileNotFoundError:continue
 if n=='insert':print(n,sum(float(v['near'])for v in r if not int(v['closed'])))
 elif n=='anchor_path':print(n,[(k,sum(int(v['pairs'])for v in r if v['kind']==k),sum(int(v['hits']) for v in r if v['kind']==k))for k in ['A10','A11','delta']])
 elif n=='rail_corner':
  for mode in ('A10','A11'):
   l=[v for v in r if v['kind']==mode]
   print(n,mode,min(float(v['ymin_mm'])for v in l),max(float(v['ymax_mm'])for v in l),sum(int(v['hits'])for v in l),max(abs(float(v['chip_dy']))for v in l),set(v['peer']for v in l))
 else:print(n,sum(float(v['checked'])for v in r if 'wider'in v['part']))
