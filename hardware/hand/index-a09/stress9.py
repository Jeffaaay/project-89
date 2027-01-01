"""Diagnostics, not a training set. Same controller. Vary key height, room temperature and supply-loss proxy."""
from phase9 import *
law=tuple(float(s) for s in (P/'alt.csv').read_text().strip().split(','))
def work(job):
 b,t,e,l,f,shift=job
 args=('alt',8,f,b,t,e,2.85,l,5,law,.0001,None,1.,shift)
 a=k.run(args);a[6]='CAD96'
 return [shift]+a
def timing(job):
 b,t,e,l,f=job
 return k.run(('alt',8,f,b,t,e,2.85,l,5,law,.0001,'timing',1.,0.))
if __name__=='__main__':
 grid=list(product([-.09,.09],[20,60],[.68,.755],[0,1],[.5,.6,.65,.7,.75,.8],[0,-.1,.1,-.5,.5]))
 with Pool(4,initializer=init)as pool:
  with open(P/'sensitivity.csv','w',newline='')as f:
   w=csv.writer(f);w.writerow(['height_mm']+k.head[:6]+['lash_map']+k.head[7:]);w.writerows(pool.imap(work,grid))
  with open(P/'times.csv','w',newline='')as f:
   jobs=list(product([-.13,.13],[20,60],[.66,.77],[0,1],[.5,.6,.65,.7,.75,.8]))
   w=csv.writer(f);w.writerow('hz F_N bias temp eff gap lat t1 t2 t3 t4 t5 re1 re2 re3 re4 re5 shortest longest maxerr rehit'.split())
   for v in pool.imap(timing,jobs):v[5]='CAD96';w.writerow(v)
