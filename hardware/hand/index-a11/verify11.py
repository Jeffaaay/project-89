"""Fast offline consistency test of published A11 tables. No geometry or controller replay."""
from pathlib import Path
import json,csv
D=Path(__file__).resolve().parent
assert __debug__
def read(n):
 with open(D/(n+'.csv'),encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def total(x,c):return sum(int(v[c]) for v in x)
def one(x,**cond):
 selected=[v for v in x if all(v[k]==str(j) for k,j in cond.items())]
 assert len(selected)==1
 return selected[0]
def hits(x,k):return sum(float(i[k])>1.e-7 for i in x)
def near(x,k,d=1.e-7):return sum(float(i[k])<d for i in x)
def wrap(x,n):assert sorted(int(i['i'])for i in x)==list(range(n))
x=read('assembly');y=read('lines')
assert len(x)==139 and len(y)==35 and len({t['stage']for t in y})==30
assert total(x,'pairs')==30884 and total(y,'pairs')==301175 and total(x+y,'failed')==0
assert total(read('closure'),'tests')==84802 and total(read('closure'),'failures')==total(read('tool'),'hits')==0
a=read('sensor/rail');assert len(a)==251 and hits(a,'mesh_mm3')==66 and hits(a,'STEP_mm3')==0
for step,k in [(.02,16),(.025,8),(.035,0)]:
 a=[r for r in read('sensor/align_error') if float(r['step_mm'])==step]
 assert len(a)==16 and near(a,'hits')==k
assert not total(read('sensor/anchor_path'),'hits')
for mode,n in [('720',413),('1080',384)]:
 a=[u for u in read('flex/summary') if u['N']==mode]
 assert total(a,'n')==total(a,'passed')==n
assert len(read('flex/networks'))==23 and len(read('flex/joins'))==303 and len(read('flex/pads'))==80
for k,n in [('fan11',(72,12,12)),('thin12',(72,11,9))]:
 for mode,N in zip(['two','all','stress'],n):
  w=one(read('flex/power'),case=k,mode=mode,V='3.53')
  assert int(w['passed'])==N
for mode in ['C11','ideal','clock']:
 a=[w for w in read('control/clocksummary')if w['mode']==mode and w['load_N']!='light']
 assert len(a)==7 and total(a,'n')==560 and total(a,'passed')==480
 assert one(a,load_N='3.0')['passed']=='0'
a=read('control/notes');assert len(a)==5 and min(float(i['bottom_ms'])for i in a)>10.88
assert 2.578<max(float(i['peak_N'])for i in a)<2.580 and hits(a,'nonpad_N')==0
assert int(read('scene')[0]['samples'])==193243 and len(read('scene_corners'))==16
for a,n,k in [(read('grid0')+read('grid1')+read('grid2'),705,55),(read('exact'),223,0)]:
 wrap(a,n)
 assert total(a,'hits')==total(a,'unknown')==0 and hits(a,'neighbour_surface')==k
 assert min(float(i['min_capped_mm'])for i in a)>.07749
a=read('contact')
assert len(a)==223 and hits(a,'g01')==hits(a,'g34')==223
for k in ['nonpad_overlap_mm3','away01','away12','away23','away34']:assert hits(a,k)==0
for n,k in [('mcp',15),('tip',36)]:
 a=read('shell/'+n)
 assert len(a)==374 and hits(a[:223],'outside_seam')==0 and hits(a[223:],'outside_seam')==k
for tag,n,t,h,l,m in [('fixed',705,55,61,63,45),('reserve',256,21,24,24,35)]:
 a=read('shell/'+tag+'_path0')+(read('shell/fixed_path1') if tag=='fixed' else [])
 wrap(a,n)
 assert near(a,'end_mid')==t and near(a,'fixed_path')==h and near(a,'fixed_path',.2)==l
 assert max(abs(float(i['mid_deg']))for i in a)==m and not total(a,'fail')
 assert near(a,'after_path',.2)==near(a,'other_fine',.2)==0
a=read('shell/playing');assert len(a)==223 and not hits(a,'any_failed') and not hits(a,'needs_move')
z=json.loads((D/'visual/readback.json').read_text())
assert (z['feed_count'],z['checked_worm_states'],z['frames'],z['coils'],z['pcb_images'],z['position_checks'])==(141,892,1588,3,18,11852)
assert max(z[k]for k in ['reference_max_mm','installed_max_mm','key_max_mm','worst_offset_mm','max_worm_error_mm_or_rad'])<1.e-5
print('A11 tables agree, including failures. No physical validation.')
