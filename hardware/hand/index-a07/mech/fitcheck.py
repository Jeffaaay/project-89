from exact import read,cq
from base import *
ss=read()
for r,s in zip(json.load(open('delta.json')),cq.importers.importStep('delta.step').solids().vals()):
 assert abs(r[-1]-s.Volume())<1e-7;ss[r[0]]=s
r=json.load(open('sequence.json'))
raw=list(csv.DictReader(open('held-pairs.csv',encoding='utf-8-sig')))
rows=[]
for v in raw:
 if v['treatment'] not in ('barrel','arc','axial'):continue
 a=v['moving'];b=v['installed'];i=int(v['id']);start=np.array(r[i-1]['start'])
 assert a in r[i-1]['moving'] and b in r[i-1]['fixed']
 d=start/np.linalg.norm(start)
 hi=float(v['last_offset_mm'])
 for t in sorted(set([0.,hi,round(hi/2,5)])):
  x=ss[a].translate(tuple(d*t));w=ss[b]
  ov=x.intersect(w).Volume()
  rows.append([i,a,b,v['treatment'],t,ov,int(ov>1e-7)])
  if ov>1e-7:print(rows[-1],flush=True)
 if len(rows)%15==0:print(len(rows),flush=True)
dumpcsv('stepfit.csv','id moving installed contact shift_mm overlap_mm3 failed',rows)
print('fitted',len(set((o[1],o[2])for o in rows)),'checks',len(rows),'max',max(t[-2]for t in rows),flush=True)
