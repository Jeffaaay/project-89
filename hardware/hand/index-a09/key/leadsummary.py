"""Aggregate the isolated comparison and pair on every physical input."""
from pathlib import Path
from statistics import median
from itertools import groupby,product
import csv
D=Path(__file__).resolve().parent
def read(name):
 with open(D/(name+'.csv')) as fp:return list(csv.DictReader(fp))
def write(name,data):
 if not data:return
 with open(D/(name+'.csv'),'w',newline='')as fp:
  w=csv.DictWriter(fp,data[0].keys());w.writeheader();w.writerows(data)
def idkey(r):
 return tuple(r[k]for k in ['grid','case','F_N','bias_deg','temp','eff','lat'])
def case(r):
 return '/'.join(idkey(r)[1:])
def summarize(complete=True):
 base=[dict(r,grid='main',advance_ms='6')for r in read('gear_step')if float(r['step_s'])==2.5e-6]
 assert len(base)==32
 vec=base+read('lead_trials')
 cases=read('lead_cycles')
 byid={}
 for c in cases:
  key=(idkey(c),c['advance_ms'])
  byid.setdefault(key,[]).append(c)
 stats=[];pair=[];assembled=[]
 for tag,f in [('main','0.5'),('independent','0.5'),('independent','0.8')]:
  jobs={}
  for adv in ['6','5']:
   g=[r for r in vec if r['grid']==tag and r['F_N']==f and r['advance_ms']==adv]
   if complete:assert len(g)==32
   if len(g)!=32:continue
   b,eff=(.13,[.66,.77]) if tag=='main' else (.11,[.675,.76])
   target=set(product([tag],['low','high'],[f],[str(-b),str(b)],['20','60'],map(str,eff),['0','1']))
   assert set(map(idkey,g))==target
   for r in g:
    assert int(r['cycles'])==5 and int(r['hz'])==8 and float(r['step_s'])==2.5e-6 and float(r['key_up_mm'])==0
    assert all(float(r[f'pk{i}_A'])<=.25 for i in [1,3,4,5])
    assert float(r['max_other_N'])==0.
   assembled.extend(g)
   def stat(k,fn=max):return fn(float(r[k])for r in g)
   def worst(k,fn=max):return case(fn(g,key=lambda r:float(r[k])))
   summary=dict(grid=tag,F_N=f,advance_ms=adv,groups=len(g),all_five=sum(r['passes']=='5'for r in g),count=5*len(g),passed=int(stat('passes',sum)),first=int(stat('first_ok',sum)),fail_press=int(stat('fail_press',sum)),fail_return=int(stat('fail_ret',sum)),min_mm=stat('min_mm',min),max_mm=stat('max_mm'),bottom_ms=stat('bottom_ms',min),return_mm=stat('return_mm'),median_peak_N=stat('peak_N',median),peak_N=stat('peak_N'),max_other_N=stat('max_other_N'),pre_mm=stat('pre_mm'),pre_N=stat('pre_N'),Wmedian=stat('Wmean',median),Wpeak=stat('Wmean'),J5median=median(float(r['Eprep_J'])+.625*float(r['Wmean'])for r in g),edge_mm=stat('min_x_mm',min)-44.461913,dip_lo=stat('dlo',min),dip_hi=stat('dhi'),worst_return=worst('return_mm'),worst_force=worst('peak_N'),shallowest=worst('min_mm',min),shortest=worst('bottom_ms',min))
   spacing=[];notes=[]
   if tag!='main' or adv=='5':
    for r in g:
     grp=byid[(idkey(r),adv)]
     assert len(grp)==5 and [int(x['cycle'])for x in grp]==[1,2,3,4,5]
     assert int(r['passes'])==sum(int(x['ok'])for x in grp)
     assert max(abs(float(r[k])-max(float(x[k])for x in grp))for k in ['return_mm','peak_N'])<1e-6
     for x in grp:
      ok=9.7<=float(x['peak_mm'])<=10.5 and float(x['bottom_ms'])>=5 and float(x['return_mm'])<=.5
      assert ok==bool(int(x['ok']))
     spacing.extend(125+float(v['hit_ms'])-float(u['hit_ms'])for u,v in zip(grp,grp[1:])if u['hit_ms'] and v['hit_ms'])
     notes.extend(grp)
   summary.update(spacings=len(spacing),min_interval_ms=round(min(spacing),5)if spacing else '',max_interval_ms=round(max(spacing),5)if spacing else '',over5ms=sum(abs(s-125.)>5. for s in spacing)if spacing else '',double_hits=sum(int(x['double_hit'])for x in notes)if notes else '',peak_at_end=sum(float(x['return_at_ms'])==125. for x in notes)if notes else '')
   stats.append(summary);print(*list(summary.values())[:17],summary['worst_return'])
   jobs[adv]={idkey(r):r for r in g}
  if len(jobs)==2:
   for key,ref in jobs['6'].items():
    test=jobs['5'][key];assert all(ref[k]==test[k]for k in ['step_s','key_up_mm','full_l1_deg','full_l3_deg','full_l4_deg','full_l5_deg','hz'])
    z=dict(grid=tag,F_N=f,case=case(ref))
    for k in ('passes','first_ok','min_mm','max_mm','return_mm','bottom_ms','peak_N','Wmean'):
     z[k+'_6']=ref[k];z[k+'_5']=test[k];z[k+'_5minus6']=round(float(test[k])-float(ref[k]),8)
    pair.append(z)
 if complete:
  assert len(pair)==96 and len(assembled)==192 and len(cases)==800
  write('lead_summary',stats);write('lead_pair',pair);write('lead_full',assembled)
if __name__=='__main__':
 import sys
 summarize(len(sys.argv)==1)
