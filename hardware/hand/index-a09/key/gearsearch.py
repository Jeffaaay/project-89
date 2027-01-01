from gearaxis import *
import gearaxis
from itertools import groupby
import time
def task(args):
 name,mode,f,h,b,t,e,l,n,settings,path=args
 gearaxis.law=settings
 if n==5:
  return [name,*split((mode,h,f,b,t,e,l,path))]
 mdl=k.c.model(1.,2.85,.0001,f,1);old=mdl.tendon_range.copy()
 r=ranges(mode);mdl.tendon_range[:]=np.radians(r[:,None]*np.array([[-.5,.5]]))
 try:x=k.run((mode,h,f,b,t,e,2.85,l,n,settings))
 finally:mdl.tendon_range[:]=old
 return [name,*x[:6],*r,*x[7:]]
def batch(name,seq):
 with open(D/(name+'.csv'),'w',newline='')as fp,Pool(4,initializer=k.init9)as pp:
  w=csv.writer(fp);w.writerow(['policy',*head])
  for r in pp.imap(task,seq):w.writerow(r);fp.flush()
def show(name):
 rows=list(csv.DictReader(open(D/(name+'.csv'))));p=[list(map(float,row)) for row in csv.reader(open(D/(name+'_params.csv')))]
 res=[]
 for j,gg in groupby(rows,lambda x:x['policy']):
  g=list(gg)
  def st(key,fn=max):return round(fn([float(x[key]) for x in g]),3)
  res.append((st('passes',sum),-st('peak_N'),st('return_mm'),st('min_mm',min),st('bottom_ms',min),st('max_other_N'),st('pre_mm'),j,[round(x,4) for x in p[int(j)]]))
 print(*sorted(res,reverse=True)[:12],sep='\n')
def sweep(name,p,configs):
 with open(D/(name+'_params.csv'),'w',newline='')as fp:csv.writer(fp).writerows(p)
 batch(name,[(i,m,f,8,b,60,e,l,3,v,None) for i,v in enumerate(p) for m,f,b,e,l in configs])
 show(name)
if __name__=='__main__':
 import sys
 name=sys.argv[1]
 if name=='gears1':
  from scipy.stats import qmc
  z=qmc.scale(qmc.Sobol(10,scramble=True,seed=8991).random_base2(8),[-.616,-.75,.28,.372,.24,7,.07,.065,15,.003],[-.575,-.727,.37,.42,.34,18,.18,.12,85,.009])
  params=[k.policy(m,2.,m0,d,hh-d,u,kp,c,.04,1.9,-.5,dd,lead,sh,.35,1.1,.018)for m,m0,d,hh,u,kp,c,dd,lead,sh in z]
  sweep(name,params,[('mid',.5,-.2,.795,0),('mid',.8,.2,.645,1)])
 if name=='show':show(sys.argv[2])
