from cofeed import *
from exact import read
def measure():
 r=preset()
 x=np.load('../dynamic/continuous.npz')
 cu=[n for n,*_ in json.load(open('../dynamic/continuous.json'))]
 for n in cu:Z[n]=x
 def copper(g):
  return list(g)+[n for n in cu if any(s in g and n.startswith(c)for s,c in [('B2_out','distal_'),('X4_tail','X4_'),('X5_tail','X5_'),('X3_tail','X3_')])]
 group=copper(r[196]['fixed']);assert 'L5_board'in group
 rows=[];cache={}
 for name in group:
  shifted='g5@'+name
  M[shifted]=mesh(name).copy().apply_translation([.040,0,0])
  cache[name]=shifted
 for i in [197,198,199,208,226]:
  d=r[i-1].copy()
  for k in ('moving','fixed'):d[k]=[cache.get(n,n)for n in copper(d[k])]
  ff,n,q=test(d,.025 if i==226 else .10,True)
  flags=[u for u in ff if u[-1]in ('blocked','unresolved') and u[1:3]!=['ARM4_drive','g5@L5_barrel0']]
  rows.append([i,d['label'],q,n,len(flags),str(flags)])
  print(rows[-1],flush=True)
 fixed=[a for a in copper(r[225]['fixed']+r[225]['moving'])if a not in group]
 d=dict(id=226.5,label='close M5 face',fixed=fixed,moving=group,start=[.04,0,0],path='slide')
 ff,n,q=test(d,.005)
 flags=[u for u in ff if u[-1]in ('blocked','unresolved') and u[1:3]!=['L5_barrel0','ARM4_drive']]
 rows.append([226.5,d['label'],q,n,len(flags),str(flags)])
 dumpcsv('gap5.csv','id operation samples events count failed',rows)
 print(rows[-1],flush=True)
 print('limits',gap(obj('g5@X5_tail'),obj('ARM4_drive')),gap(obj('g5@L5_board'),obj('B3_out_pad')),flush=True)
 raw=read();a=raw['L5_barrel0'];b=raw['ARM4_drive']
 check=[]
 for dx,dy in [(.04,u)for u in [0,.005,.01,.02,.05,.2]]+[(u,0)for u in np.arange(.0,.04,.005)]:
  check.append([dx,dy,a.translate((dx,dy,0)).intersect(b).Volume()])
 print('worst STEP',max(v[2]for v in check))
 dumpcsv('gap5-step.csv','dx dy volume_mm3',check)
if __name__=='__main__':measure()
