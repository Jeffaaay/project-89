"""Check archived evidence using just the Python standard library, without modifying it."""
from pathlib import Path
from collections import Counter
import json,csv
D=Path(__file__).resolve().parent
def data(n):
 with (D/(n+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def doc(n):return json.loads((D/(n+'.json')).read_text(encoding='utf-8-sig'))
def nsum(r,k):return sum(int(x[k])for x in r)
def check():
 q=sum([data('q_s_'+str(i))for i in range(4)],[])
 assert sorted(int(t['idx'])for t in q)==list(range(705))
 assert len({tuple(t[k]for k in ['mcp','abd','pip','dip'])for t in q})==705
 assert nsum(q,'pairs')==470660 and nsum(q,'checked')==40313 and not any(t['wire_contacts']+t['other_contacts'] for t in q)
 assert min(float(x['min_mm'])for x in q)==.0775
 x=data('containment')
 assert len(x)==257 and [sum(float(t[k])>1e-6 for t in x)for k in ['raw_outside_mm3','after_shaft_mm3','after_seam_mm3']]==[39,6,0]
 arcs=data('arcs')
 assert len(arcs)==564
 for key in ['stock_away_from_seat','sample_away_from_seat']:
  assert [sum(float(t[key])>1e-7 for t in arcs if int(t['joint'])==j)for j in range(2,6)]==[15,0,0,36]
 assert abs(max(float(t['stock'])for t in arcs)-8.91012)<.00001
 assert len(data('case-swing'))==705 and all(all(s.startswith('skin3_')and ' skin4_' in s for s in r['hit'].split(';'))for r in data('case-swing'))
 r=data('neighbor7')
 assert len(r)==705 and nsum(r,'stock_hit')==nsum(r,'A07_hit')==55 and nsum(r,'added_only')==nsum(r,'clipped_A07_hit')==0
 print('705 internal samples, shell limits retained, 55 adjacent collisions')
 x=data('dynamic/validation7')
 assert Counter(r['N']for r in x)=={'720':413,'1080':384} and nsum(x,'ok')==797
 s=data('dynamic/seating7')
 assert Counter(t['mode'] for t in s)=={'flat':331,'axial':339} and Counter(t['mode']for t in s if int(t['wrong']))=={'flat':36}
 for s,l,z,y in [('staged',143,7254,191669),('integral-staged',141,7149,193084)]:
  r=data('mech/cofeed-'+s);v=data('mech/cofeed-'+s+'-cu')
  assert (len(r),nsum(r,'poses'),nsum(v,'bbox_pairs'),nsum(r,'failures'),nsum(v,'fail'))==(l,z,y,0,0)
 t=data('fitLids');u=[r for r in t if r['phase']=='release']
 assert len(u)==22 and nsum(u,'tested_pairs_offsets')==21287 and not nsum(u,'hits')
 assert [(int(r['tested_pairs_offsets']),int(r['hits']))for r in t if r['phase']=='static']==[(425,2)]
 print('143 internal slides and 22 outer portions, two static overlaps retained')
 dr=data('electronics/drc'); assert len(dr)==len(list((D/'electronics').glob('*.kicad_pcb')))==9 and [nsum(dr,f) for f in ['pads','segments','vias','active_nets']]==[633,1626,282,193]
 b=data('electronics/reverse')
 assert len(b)==9 and all(int(t['injected_short_pairs']) and int(t['injected_open_nets']) for t in b)
 assert len(data('connections'))==27
 z=doc('fullnet');assert len(data('fullnet'))==len(data('electronics/wrist23'))==23 and not z['wrong'] and z['checks']==69378 and z['different']==65787 and len(z['ACF'])==30
 rr=[t for t in data('electronics/rail_fix')if t['mode']=='one'and t['nom_V']=='3.53']
 assert len(rr)==nsum(rr,'ok')==48 and abs(min(float(r['M5_V'])for r in rr)-3.029)<1e-4
 print('9 board files, 23 wrist nets, minimum 3.029 V on 48 static corners')
 for name,expected in [('strike_mass',[114,136,0]),('chord_test',[160,154,76]),('chord_mux',[160,124,64])]:
  q=data(name)
  r=[v for v in q if float(v['mass_factor'])==1 and float(v['dt'])==.0001 and float(v['key_N'])==.6]
  assert len(r)==96 and all(int(v['count'])==5 for v in r)
  assert [sum(int(v['hold_pass'])for v in r if int(v['Hz'])==i)for i in [1,4,8]]==expected
  print(name,expected,'out of 160 per speed')
 assert sum(int(t['hold_pass'])for t in q if float(t['key_N'])==3)==0 and sum(int(t['count'])for t in q if float(t['key_N'])==3)==60
 v=doc('visual/readback');assert v['frames']==97 and v['keys']==3 and v['packed']==18 and max(v['max_error_mm'].values())<.00001
 print('Stored evidence consistent. No physical validation.')
if __name__=='__main__':check()
