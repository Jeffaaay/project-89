"""Standard library only. Cross-check archived successes and retained failures without running CAD."""
from pathlib import Path
from collections import Counter
import csv,json
D=Path(__file__).resolve().parent
def rows(p):
 with open(D/(p+'.csv'),encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def total(v,col):return sum(int(x[col])for x in v)
def pos(v,col):return sum(float(x[col])>1e-7 for x in v)
for f,n,k in [('path',26,41863),('tool',40,740)]:
 v=rows(f)
 assert len(v)==n and total(v,'hits')==len(rows(f+'_fail'))==0
 assert total(v,'narrow_pairs')==k
assert len(rows('rejected_tool'))==2 and len(rows('pad_fail'))==21
v=rows('root/path')
assert sum(x['hit_count']=='1' for x in v if x['test']=='sequential')==4
assert not total([x for x in v if x['test']=='together'],'hit_count')
assert len(rows('pickup'))==10 and len(rows('tool_seated'))==34 and total(rows('tool_seated'),'hit')==0
a=rows('seated')
assert len(a)==622 and total(a,'hit')==2
assert abs(sum(float(t['mm3'])for t in a if t['hit']=='1')-.028968)<.000001
a=rows('glue')
for k in {x['film']for x in a}:
 for s in ('inward','outward'):
  assert sum(float(v[s+'_projection_mm2'])for v in a if v['film']==k)>.50
assert abs(sum(float(t['mass_mg'])for t in rows('weight'))-5163.85567)<.01
r=rows('sweep/checked')
assert len(r)==705 and total(r,'same_seam')==705 and not total(r,'extra_hit_count')
assert total(r,'broad_pairs')==4253970 and total(r,'live_flex_pairs')==10603
r=rows('sweep/incremental')
assert total(r,'exact_booleans')==6954 and not total(r,'hits')
r=rows('sweep/seams705')
assert [pos(r,n)for n in ('tip_a08_mm3','tip_a08_away_mm3','palm_ref_a08_away_mm3')]==[705,165,71]
assert total(rows('sweep/middle'),'a08_block')==55
r=rows('sweep/angles')
assert len(r)==564 and max(abs(float(t['diff_mm3'])) for t in r)<1.e-8
r=rows('contact')
assert len(r)==172 and not pos(r,'nonpad_overlap_mm3') and not pos(r,'away34') and pos(r,'g34')==172
v=json.loads((D/'rail/verify.json').read_text())
assert [v[k]for k in ['pieces','changed','nets','wrong']]==[373,28,23,[]]
v=rows('rail/install')
assert len(set(t['id']for t in v))==34 and total(v,'pair_positions_A08')==191669 and not total(v,'fail')
for mode,n,err in [('axial',339,0),('flat',331,36)]:
 v=[x for x in rows('rail/seating') if x['mode']==mode]
 assert len(v)==n and pos(v,'wrong')==err and int(v[-1]['right'])==11
v={(t['design'],t['mode']):t for t in rows('rail/summary')if t['V']=='3.53'}
assert float(v['A08','two']['M5'])>3.085 and int(v['A08','two']['ok'])==72
assert int(v['A08','all']['ok'])==12 and int(v['A07','all']['ok'])==6
r=rows('ctrl/pair')+rows('ctrl/pairslow')
assert len(r)==240 and max(float(t['Imax'])for t in r)<=.25
for h in [1,4,8]:
 for k in ['pair_legacy','pair_new','pair_hard']:
  a=[t for t in r if int(t['Hz'])==h and t['case']==k]
  assert (total(a,'count'),total(a,'hold_pass'))==((20,0) if k=='pair_hard' else (160,160))
r=rows('ctrl/pairstress')
for n,ok in [(.60,40),(.65,36),(.70,20),(.80,10)]:
 a=[x for x in r if float(x['key_N'])==n]
 assert total(a,'count')==40 and total(a,'hold_pass')==ok
assert len(rows('ctrl/tracecheck'))==15
v=json.loads((D/'visual/readback.json').read_text())
assert v['frames']==268 and v['pcb_images']==18 and v['coils']==3
assert v['reference_max_mm']<.00005 and v['installed_max_mm']<.00005 and v['key_max_mm']<.00001
print('Archive arithmetic verified. Physical validation and full-range shell fit remain open.')
