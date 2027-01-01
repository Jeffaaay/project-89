"""Check archived A10 tables offline using the Python standard library. No simulation runs here."""
from pathlib import Path
import csv,json,math
P=Path(__file__).resolve().parent
assert __debug__, 'Do not disable assertions.'
def read(n):
 with open(P/(n+'.csv'),encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def total(t,k):return sum(int(r[k]) for r in t)
def count(t,k):return sum(float(r[k])>1.e-7 for r in t)
def one(t,**cond):
 selected=[r for r in t if all(r[k]==str(v) for k,v in cond.items())]
 assert len(selected)==1
 return selected[0]
def score(t,n,passed):
 assert total(t,'n')==n and total(t,'pass')==passed
 assert all(float(x['Ipk_A'])<=.25 and float(x['other_N'])==0 for x in t)
 if n==passed:
  assert all(9.7<=float(x['min_depth_mm'])<=float(x['max_depth_mm'])<=10.5 and float(x['min_bottom_ms'])>=5 and float(x['max_return_mm'])<=.5 for x in t)
for mode,n in [('grid',480),('rigidgrid',160)]:
 t=read('drive/'+mode)
 l=[x for x in t if float(x['load_N'])<1]
 h=[x for x in t if float(x['load_N'])==3]
 score(l,n,n);score(h,80,0)
 print(mode,'light',n,'/',n,'max peak N',max(float(x['peak_N'])for x in l),'heavy 0/80')
t=read('drive/mount')
for height in ['-0.14','0.0','0.14']:score([x for x in t if x['key_height_mm']==height],160,160)
for key,n in [('scene',5),('impulse',5),('probe',30),('hardsteps',20)]:score(read('drive/'+key),n,n)
g=[x for i in range(3) for x in read('grid'+str(i))]
assert len(g)==705 and total(g,'hits')==total(g,'unknown')==0
assert sum(int(x['neighbour_surface'])>0 for x in g)==55
for tag,frames,hits,touch in [('exact',141,204,732),('hard',0,0,270)]:
 t=read(tag);e=read(tag+'_events')
 assert len(t)==223 and total(t,'hits')==hits and total(t,'neighbour_surface')==total(t,'unknown')==0
 assert len(e)==touch and count(e,'mm3')==hits
 assert len({v['i'] for v in e if float(v['mm3'])>1e-7})==frames
 assert all('_driver'in v['a'] and '_spur'in v['b'] for v in e if float(v['mm3'])>1e-7)
 print(tag,'above threshold',frames,'/ 223 frames',hits,'pairs, peak',max(float(x['mm3'])for x in e))
c=read('contact');assert len(c)==223 and sum(count(c,k) for k in ['nonpad_overlap_mm3','away01','away12','away23','away34'])==0
u=read('closure');assert (len(u),total(u,'tests'),total(u,'failures'))==(26,84802,0)
assert total(read('final_seats'),'hit')==2
assert total(read('tool'),'narrow_pairs')==740 and total(read('tool'),'hits')==0
wet=[r for r in read('pad/wet_check')if int(r['id'])]
assert len(wet)==total(wet,'fill_pass')==32 and total(wet,'fixed_adhesive_pass')==0
assert len(read('pad/scene_corners'))==16
assert abs(float(read('pad/scene')[0]['peak_N'])-float(read('drive/scene')[0]['peak_N']))<1e-7
t=read('seat/overlay_stress')
for v,n in [('A09',14),('A10',0)]:
 a=one(t,option=v,mask_shift_um=0);assert int(a['n'])==176 and int(a['wrong'])==n
g=[x for x in read('seat/grid') if float(x['offset_um'])<=50]
assert total(g,'n')==43659 and total(g,'wrong')==total(g,'open')==total(g,'weak_own')==0
assert int(one(read('seat/cap_error'),cap_error_um=10)['wrong'])==14
for d,N,n in [('0',331,39),('0.15',361,0)]:
 t=[x for x in read('seat/path3d') if x['offset_mm']==d];assert len(t)==N and sum(int(x['wrong'])>0 for x in t)==n
a=read('bus/faults');assert len(a)==127 and total(a,'latched')==122 and total(a,'inhibited_real_output')==127
t=read('bus/split_summary');score(t,10,10)
for k,v in read('drive/scene')[0].items():assert abs(float(one(t,sensor='ideal')[k])-float(v))<1e-7
r=json.loads((P/'visual/readback.json').read_text())
assert (r['feed_count'],r['checked_worm_states'],r['frames'],r['coils'],r['pcb_images'],r['position_checks'])==(141,892,1588,3,18,11852)
assert max(r[k]for k in ['reference_max_mm','installed_max_mm','key_max_mm','worst_offset_mm','max_worm_error_mm_or_rad'])<1.e-5
print('A10 recorded successes and failures match. This check does not simulate the mechanism or certify hardware.')
