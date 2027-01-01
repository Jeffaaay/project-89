"""Re-evaluate frozen control with split output-equivalent play inferred from A05 phase scans."""
import key9 as k
from test9 import law
import csv, numpy as np, os
from pathlib import Path
from itertools import product
from multiprocessing import Pool
D=Path(__file__).resolve().parent
A5=D.parents[1]/'A05'
lash=list(csv.DictReader(open(A5/'lash.csv')))
def ranges(mode):
 if mode=='old':return np.array([2.85]*4)
 col,fn={'low':('plus_050_deg',min),'mid':('plus_050_deg',np.median),'high':('plus_050_deg',max),'tight':('plus_020_deg',np.median),'tooth':('tooth_only_deg',np.median),'wheel':('wheel_deg',np.median)}[mode]
 return np.array([fn([float(row[col])for row in lash if row['part']=='L'+i]) for i in '1345'])
def split(case):
 mode,h,f,b,t,e,l,save=case
 r=ranges(mode)
 mdl=k.c.model(1.,2.85,.0001,f,1)
 old=mdl.tendon_range.copy()
 assert old.shape==(4,2)
 mdl.tendon_range[:]=np.radians(r[:,None]*np.array([[-.5,.5]]))
 orig=k.np.savetxt
 def export(fn,*args,**kw):
  return orig(D/('gear_aux_'+save if Path(fn).name.startswith('aux_') else save),*args,**kw)
 k.np.savetxt=export
 try:
  vals=k.run((mode,h,f,b,t,e,2.85,l,5,law,.0001,save,1.,0.))
 finally:
  mdl.tendon_range[:]=old
  k.np.savetxt=orig
 return vals[:6]+[*r]+vals[7:]
head=k.head[:6]+['full_l1_deg','full_l3_deg','full_l4_deg','full_l5_deg']+k.head[7:]
if __name__=='__main__':
 import sys
 if sys.argv[1]=='trace':
  k.init9()
  with open(D/'gear_example.csv','w',newline='')as fp:
   w=csv.writer(fp);w.writerow(head)
   for m in ('old','mid','low','high','tight','tooth','wheel'):
    path={'mid':'gear_trace.csv','low':'gear_low.csv','tight':'gear_tight.csv'}.get(m)
    r=split((m,8,.8,-.16,60,.65,1,path))
    w.writerow(r);print(m,np.round(r[6:21],5))
 if sys.argv[1]=='grid':
  jobs=[(m,8,F,b,60,e,l,None)for m,F,b,e,l in product(['old','mid','low','high','tight','tooth','wheel'],[.50,.60,.65,.70,.75,.80,3.],[-.16,.16],[.65,.78],[0,1])]
  with open(D/'gear_grid.csv','w',newline='') as f,Pool(4,initializer=k.init9) as pool:
   w=csv.writer(f);w.writerow(head)
   for r in pool.imap(split,jobs):w.writerow(r);f.flush()
