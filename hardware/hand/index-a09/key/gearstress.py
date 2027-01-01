"""Secondary stress tests. Frozen 8 Hz control without retuning."""
from gearverify import *
from gearaudit import out
from gearsummary import extend
def rerun(args):
 m,f,b,t,e,l,dt,y,tm=args
 mdl=k.c.model(1.,2.85,dt,f,1);old=mdl.tendon_range.copy()
 r=ranges(m);mdl.tendon_range[:]=np.radians(r[:,None]*np.array([[-.5,.5]]))
 try:
  x=k.run((m,8,f,b,t,e,2.85,l,5,best,dt,'timing' if tm else None,1.,y))
 finally:mdl.tendon_range[:]=old
 if tm:return [m,*x[:5],*x[6:]]
 return [dt,y,*x[:6],*r,*x[7:]]
def main():
 ref=list(csv.DictReader(open(D/'gear_hold.csv')))
 a=[(r['case'],float(r['F_N']),float(r['bias_deg']),int(r['temp']),float(r['eff']),int(r['lat']),1.e-4,0.,True)for r in ref if r['policy']=='best' and r['hz']=='8' and float(r['F_N'])<1]
 assert len(a)==192
 b=[(m,f,i,60,e,l,dt,y,False) for m,f,i,e,l,(dt,y)in product(('mid',),(.5,.8),(-.16,.16),(.65,.78),(0,1),[(.0001,0.),(.0001,.5),(.0001,-.5),(.00005,0.),(.000025,0.)])]
 c=[(m,f,i,t,e,l,.0000025,0.,False)for m,f,i,t,e,l in [('mid',.5,.16,60,.78,1),('low',.5,.13,20,.77,1),('mid',.8,-.16,60,.65,0),('high',.8,-.13,20,.66,0)]]
 with Pool(4,initializer=k.init9) as pp:
  for fn,jobs,cols in [
   ('gear_timing',a,'mode hz F_N bias_deg temp eff lat press1_ms press2_ms press3_ms press4_ms press5_ms rel1_ms rel2_ms rel3_ms rel4_ms rel5_ms min_ms max_ms worst_ms repeats'.split()),
   ('gear_stress',b+c,['step_s','key_up_mm',*head])]:
   with open(D/(fn+'.csv'),'w',newline='') as fp:
    w=csv.writer(fp);w.writerow(cols)
    for row in pp.imap(rerun,jobs):
     assert len(row)==len(cols)
     w.writerow(row);fp.flush()
 timing=list(csv.DictReader(open(D/'gear_timing.csv')))
 ts=np.array([[float(r['press%d_ms'%i])for i in range(1,6)]for r in timing])
 intervals=np.diff(ts,axis=1)
 print('spacing',intervals.min(),intervals.max(),'abs med',np.median(abs(intervals-125.)),'over 5ms',sum((abs(intervals-125.)>5.000001).flatten()),'double',sum(int(r['repeats'])for r in timing))
 stress=list(csv.DictReader(open(D/'gear_stress.csv')))
 tab=[]
 for dt,y in dict.fromkeys((r['step_s'],r['key_up_mm'])for r in stress):
  g=[r for r in stress if (r['step_s'],r['key_up_mm'])==(dt,y)]
  extend(tab,8,dt+'s_'+y+'mm',g)
  print(dt,y,*list(tab[-3].values())[3:17])
 out('sensitivity',tab)
if __name__=='__main__':main()
