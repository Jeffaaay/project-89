"""Collect paired and off-grid results. No pooling across sensitivity tests."""
from pathlib import Path
from statistics import median
import csv,json,hashlib,os
from itertools import groupby
D=Path(__file__).resolve().parent
E=D.parents[1]/'A08'/'ctrl'
def read(a):
 return list(csv.DictReader(a.open(encoding='utf-8-sig')))
def key(x):
 return tuple(float(x[k]) for k in 'hz F_N bias_deg temp eff gap lat'.split())
def oldkey(x):
 return tuple(float(x[k]) for k in 'Hz key_N jit temp efficiency gap_deg latency'.split())
def splitk(x):
 return (int(x['hz']),float(x['F_N']),x['case'])
def outcsv(name,rows):
 with open(D/name,'w',newline='')as f:
  wr=csv.DictWriter(f,list(rows[0].keys()));wr.writeheader();wr.writerows(rows)
summary=[];paired=[];total=[];extreme=[]
for test,N in [('hold',672),('corner',336),('stress',288),('sensitivity',100),('dry',128)]:
 data=read(D/(test+'.csv'))
 assert len(data)==N
 for r in data:
  assert max(float(r[k])for k in 'pk1_A pk3_A pk4_A pk5_A'.split())<=.25 and float(r['maxstep_deg'])<180
 idx={(r['case'],key(r)):r for r in data};assert len(idx)==N
 if test=='corner':
  old=[x for nm in ['pair','pairslow','pairstress','pairloads'] for x in read(E/(nm+'.csv'))]
  earlier={oldkey(x):x for x in old if x['mass_factor'] in ['1','1.0'] and x['dt']=='0.0001'}
  replayed=0
  for (name,k),r in idx.items():
   if name=='A08' and k in earlier:
    replayed+=1;o=earlier[k]
    for a,b in [('passes','hold_pass'),('min_mm','min_mm'),('max_mm','max_mm'),('return_mm','return_mm'),('Wmean','Wmean'),('peak_N','peak_contact_N')]:
     assert float(r[a])==float(o[b]),(r,o,a,b)
  print('replayed',replayed)
 for (hz,f,n),seq in groupby(sorted(data,key=splitk),key=splitk):
  g=list(seq)
  def st(k,func=max):return round(func(float(x[k]) for x in g),6)
  def sm(k):return int(st(k,sum))
  def cond(k,fun=max):
   x=fun(g,key=lambda r:float(r[k]))
   return '/'.join(x[c]for c in 'bias_deg temp eff gap lat'.split())
  m=len(g);N=sm('cycles');ok=sm('passes');first=sm('first_ok')
  s=dict(set=test,hz=hz,F_N=f,case=n,groups=m,N=N,ok=ok,miss=N-ok,first_ok=first,first_miss=m-first,rest_ok=ok-first,rest_N=N-m,all_five_ok=sum(int(x['passes'])==5 for x in g),press_fail=sm('fail_press'),return_fail=sm('fail_ret'),min_mm=st('min_mm',min),max_mm=st('max_mm'),return_mm=st('return_mm'),bottom_ms=st('bottom_ms',min),Fmax_N=st('peak_N'),Fmed_N=st('peak_N',median),other_N=st('max_other_N'),pre_mm=st('pre_mm'),pre_N=st('pre_N'),min_X_mm=st('min_x_mm',min),overlap_mm=st('skin_mm'),Wmed=st('Wmean',median),Wmax=st('Wmean'),Eprep_max_J=st('Eprep_J'),worst_force=cond('peak_N'),worst_ret=cond('return_mm'),worst_depth=cond('min_mm',min))
  summary.append(s)
  if n=='A09' and test in ['hold','corner']:
   old=[idx['A08',key(x)]for x in g]
   def diff(k,fun=median):
    a=[float(x[k])-float(o[k])for x,o in zip(g,old)]
    return round(fun(a),6)
   paired.append(dict(set=test,hz=hz,F_N=f,groups=m,N=N,A08=sum(int(o['passes'])for o in old),A09=ok,A08_first=sum(int(o['first_ok'])for o in old),A09_first=first,dFmed_N=diff('peak_N'),dFworst_N=diff('peak_N',max),dWmed=diff('Wmean'),dWworst=diff('Wmean',max),depthmed_mm=diff('min_mm'),depthworst_mm=diff('min_mm',min)))
 for n in sorted(set(r['case']for r in data)):
  for hz in sorted(set(r['hz']for r in data)):
   g=[r for r in data if r['case']==n and r['hz']==hz and float(r['F_N'])<3.]
   if not g:continue
   total.append(dict(set=test,hz=hz,case=n,groups=len(g),N=sm('cycles'),passes=sm('passes'),first_ok=sm('first_ok'),min_peak=st('min_mm',min),max_peak=st('max_mm'),return_mm=st('return_mm'),min_bottom_ms=st('bottom_ms',min),Fmax=st('peak_N'),Fmed=st('peak_N',median),Wmed=st('Wmean',median),Wmax=st('Wmean'),session_Jmed=round(median(float(x['Eprep_J'])+float(x['cycles'])/int(hz)*float(x['Wmean'])for x in g),6),pre_J=st('Eprep_J'),pre_mm=st('pre_mm'),min_x=st('min_x_mm',min),other_N=st('max_other_N'),penetration=st('skin_mm'),**{k:st(k,min if k.endswith('lo')else max)for k in 'mlo mhi plo phi dlo dhi pk1_A pk3_A pk4_A pk5_A maxstep_deg'.split()}))
outcsv('summary.csv',summary);outcsv('paired.csv',paired);outcsv('rollup.csv',total)
PY=E.parents[1]/'A07'
base=Path(os.environ.get('WUJI_BODY',E.parents[1]/'r26verify/motion/wuji'))
with (D/'inputs.sha256').open('w')as f:
 for folder,tag,files in [(E,'A08/ctrl',['control.py','cases.py','press.c','batch.py','pair.csv','pairslow.csv','pairstress.csv','pairloads.csv','tracePair.csv']),(PY,'A07',['mass7.json','inertia7.py','strike.py','electronics/drive_dc.csv']),(base,'WUJI_BODY',['mjcf/left.xml',*sorted(p.relative_to(base).as_posix()for p in base.glob('meshes/left/l_index*.STL'))])]:
  for name in files:f.write(hashlib.sha256((folder/name).read_bytes()).hexdigest()+'  '+tag+'/'+name+'\n')
print('summarized',len(summary),'paired',len(paired))
