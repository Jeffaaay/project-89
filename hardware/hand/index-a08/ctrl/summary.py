from cases import *
from statistics import median
def rows(path):
 return list(csv.DictReader(open(path,encoding='utf8')))
def key(r):
 return tuple(float(r[c]) for c in 'Hz jit temp efficiency gap_deg latency key_N mass_factor dt count'.split())
ref={key(r):r for r in rows(A/'chord_mux.csv')}
new=rows(D/'frozen.csv')
orig=rows(D/'replay.csv')
for r in orig:
 if r['case']!='new':
  old=ref[key(r)]
  assert all(float(old[k])==float(r[k]) for k in old if k!='law')
baseline={key(r):r for r in orig}
baseh={key(r):r for r in rows(D/'oldhull.csv')} if (D/'oldhull.csv').exists() else {}
def vals(rs,k):return [float(r[k]) for r in rs]
def peak(rs,k):return round(max(vals(rs,k)),4)
def minv(rs,k):return round(min(vals(rs,k)),4)
def med(rs,k):return round(median(vals(rs,k)),4)
def total(rs):return int(sum(vals(rs,'hold_pass')))
def diff(r,s,k):return [float(a[k])-float(b[k])for a,b in zip(r,s)]
def desc(r):return '/'.join(r[k] for k in 'jit temp efficiency gap_deg latency'.split())
head='case Hz hull pairs N base_ok ok group_all_ok pair_gain pair_loss min_mm max_mm return_mm bottom_ms Fprev_max_N Fmax_N Fprev_med_N Fmed_N Fpaired_med_delta_N Fpaired_worst_delta_N Wprev_med Wmed Wmax Wpaired_med_delta nonpad_N penetration_mm Imax pre_mm pre_N worst_F_jit_T_eff_gap_delay worst_ret worst_depth'.split()
with open(D/'summary.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(head)
 for case,hz,hull in product(['legacy','new','mass80','mass120','dt50','hard'],[1,4,8],[0,1]):
  r=[x for x in new if x['case']==case and int(x['Hz'])==hz and int(x['hull'])==hull]
  store=baseh if hull else baseline
  if not r:continue
  s=[store[key(x)] for x in r if key(x) in store]
  if len(r)!=len(s):
   print('pending',case,hz,hull,len(r),total(r),len(s));continue
  df=diff(r,s,'peak_contact_N');dw=diff(r,s,'Wmean');dok=diff(r,s,'hold_pass')
  line=[case,hz,hull,len(r),len(r)*5,total(s),total(r),sum(x['hold_pass']=='5' for x in r),sum(x>0 for x in dok),sum(x<0 for x in dok),minv(r,'min_mm'),peak(r,'max_mm'),peak(r,'return_mm'),minv(r,'bottom_ms'),peak(s,'peak_contact_N'),peak(r,'peak_contact_N'),med(s,'peak_contact_N'),med(r,'peak_contact_N'),round(median(df),4),round(max(df),4),med(s,'Wmean'),med(r,'Wmean'),peak(r,'Wmean'),round(median(dw),4),peak(r,'nonpad_N'),peak(r,'penetration_mm'),peak(r,'Imax'),peak(r,'pre_mm'),peak(r,'pre_N'),desc(max(r,key=lambda x:float(x['peak_contact_N']))),desc(max(r,key=lambda x:float(x['return_mm']))),desc(min(r,key=lambda x:float(x['min_mm'])))]
  assert len(head)==len(line)
  w.writerow(line);print(*line[:16])
print('record count',len(new),len(orig),len(baseh))
