"""Standard-library consistency checks for the retained tables. Never writes to the project."""
from pathlib import Path
import csv,json
P=Path(__file__).resolve().parent
def data(name):
 with open(P/(name+'.csv'),encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def total(r,k):return sum(int(t[k])for t in r)
def count(n,col='mm3'):return sum(float(x[col])>1e-7 for x in data(n))
def choose(r,**kw):return [t for t in r if all(t[k]==str(v)for k,v in kw.items())]
def score(r,n,ok):
 assert (len(r),total(r,'cycles'),total(r,'passes'))==(n//5,n,ok),(len(r),n,total(r,'passes'))
def light(r):return [t for t in r if float(t['F_N'])<2]
def heavy(r):return [t for t in r if float(t['F_N'])==3]
r=data('assembly');p=choose(data('palm/paths'),trial='split',role='body')
assert (len(r),total(r,'samples'),total(r,'pairs'),total(r,'failed'))==(139,7147,18997,0)
assert (len(p),total(p,'stations'),total(p,'narrow_pairs'),total(p,'fail_pairs'))==(2,1602,480,0)
assert len(data('stock'))==5 and count('palm/roundtrip','stator_overlap_mm3')==0
q=data('lines')
assert (len(q),len(set(t['stage']for t in q)),total(q,'pairs'),total(q,'failed'))==(35,30,193238,0)
r=data('closure')
assert len(r)==26 and total(r,'tests')==84716 and total(r,'failures')==0
assert total(data('tool'),'narrow_pairs')==740 and total(data('tool'),'hits')==0
assert len(data('tool_seated'))==34 and count('tool_seated')==0
assert count('final_seats')==2
r=data('end/seats_summary')
assert [(t['positions'],t['failed'],t['seated']) for t in r if float(t['standoff'])in(0,.15)]==[('331','36','11'),('361','0','11')]
for u,k in [(30,0),(50,14)]:
 t=choose(data('end/registration'),um=u,deg=.5)[0]
 assert int(t['n'])==176 and int(t['cross'])==k
assert total(data('end/jig'),'pairs')==2100 and total(data('end/jig'),'fail')==0
for i,(n,m) in enumerate([(151,15),(81,0),(181,0),(151,36)]):
 h='origin/joint'+str(i)
 assert len(data(h))==n and count(h,'volume_mm3')==m
assert any(float(t['deg'])==90 and abs(float(t['total'])-.172023)<.00002 for t in data('origin/independent/dip'))
r=sum((data('grid'+str(i))for i in range(3)),[])
assert sorted(int(t['i'])for t in r)==list(range(705))
assert total(r,'candidates')==24110295 and total(r,'hits')==total(r,'unknown')==0
assert sum(int(t['neighbour_surface'])>0 for t in r)==55
for nm,h,fr in [('play',556,215),('real',393,200),('exact',42,41)]:
 r=data(nm);v=choose(data(nm+'_events'),kind='vol')
 assert (len(r),total(r,'hits'),len(v),len(set(t['i']for t in v)))==(223,h,h,fr)
 assert total(r,'unknown')==total(r,'neighbour_surface')==0
 assert all(t['a'].endswith(('driver','worm'))for t in v)
 assert min(float(t['min_capped_mm'])for t in r)>.0774
assert len(data('contact'))==223
assert all(count('contact',f)==0 for f in ('nonpad_overlap_mm3','away01','away12','away23','away34'))
assert len(data('flank'))==768 and all(len(data('envelope'+str(i)))==96 for i in range(4))
for key,h,old in [('best',8,960),('best',4,960),('best',1,960),('orig',8,880)]:
 x=choose(data('key/gear_summary'),policy=key,hz=h,F_N='.50-.80')[0]
 assert int(x['tests'])==960 and int(x['ok'])==old
 x=choose(data('key/gear_summary'),policy=key,hz=h,F_N='3.0')[0]
 assert int(x['tests'])==160 and int(x['ok'])==0
assert [int(t['ok']) for t in data('key/gear_steps')]==[152,142,128]
for file,n in [('phasegrid',440),('phasegridalt',480),('refine',480)]:
 r=data(file);score(light(r),480,n);score(heavy(r),80,0)
for off,n in [('0',480),('0.1',480),('-0.1',480),('0.5',480),('-0.5',440)]:
 score(choose(data('sensitivity'),height_mm=off),480,n)
r=data('times')
assert len(r)==96 and total(r,'rehit')==0
assert min(float(t['shortest'])for t in r)>124.39 and max(float(t['longest'])for t in r)<125.61
score(light(data('lategrid')),480,480)
score(heavy(data('lategrid')),80,0)
score(data('key/late'),640,640)
score(choose(data('key/lead_trials'),grid='main'),160,128)
v=json.loads((P/'visual/readback.json').read_text())
assert (v['frames'],v['feed_count'],v['pcb_images'],v['coils'],v['checked_worm_states'])==(1588,141,18,3,892)
assert max(v[k]for k in ('worst_offset_mm','key_max_mm','encoder_max_rad','reference_max_mm','installed_max_mm','max_worm_error_mm_or_rad'))<1e-5
print('A09 archive verified | 141 feeds | 705 poses | 223 replay frames | 41 residual mesh frames | 480/480 matched-light | 0/80 heavy')
