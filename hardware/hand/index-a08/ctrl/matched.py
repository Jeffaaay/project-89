from cases import *
from statistics import median
def read(file):return list(csv.DictReader((D/(file+'.csv')).open()))
def key(r):return tuple(float(r[k])for k in 'Hz jit temp efficiency gap_deg latency key_N mass_factor dt count'.split())
orig={key(r):r for r in read('oldhull')}
mux={key(r):r for r in read('frozen') if r['hull']=='1'}
pair={key(r):r for r in read('pair')+read('pairslow')}
assert len(pair)==240 and pair.keys()==mux.keys()==orig.keys()
head='set Hz groups N old_ok mux_ok pair_ok group_gain_vs_old group_loss_vs_old F_old_med F_pair_med F_old_max F_pair_max dF_med dF_worst W_old_med W_pair_med dW_med dW_worst max_pair_vs_mux_abs_dF max_pair_vs_mux_abs_dW'.split()
with open(D/'matched.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(head)
 for tag,hz in product(['legacy','new','mass80','mass120','dt50','hard'],[1,4,8]):
  keys=[k for k in pair if k[0]==hz and orig[k]['case']==tag]
  def vals(data,c):return [float(data[k][c])for k in keys]
  def diff(data,c):return [v-o for v,o in zip(vals(pair,c),vals(data,c))]
  def med(data,c):return median(vals(data,c))
  def ok(data):return int(sum(vals(data,'hold_pass')))
  n=diff(orig,'hold_pass')
  F='peak_contact_N';W='Wmean'
  row=[tag,hz,len(keys),len(keys)*5,ok(orig),ok(mux),ok(pair),sum(v>0 for v in n),sum(v<0 for v in n)]
  stats=[med(orig,F),med(pair,F),max(vals(orig,F)),max(vals(pair,F)),median(diff(orig,F)),max(diff(orig,F)),med(orig,W),med(pair,W),median(diff(orig,W)),max(diff(orig,W)),max(map(abs,diff(mux,F))),max(map(abs,diff(mux,W)))]
  w.writerow(row+[round(v,6) for v in stats])
for r in read('pairloads')+read('pairstress'):
 if float(r['nonpad_N'])>0:
  print(r['Hz'],r['key_N'],r['efficiency'],r['hold_pass'],r['nonpad_N'])
