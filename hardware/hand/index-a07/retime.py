"""Keep strike.py thresholds, geometry and current. Evaluate changing lift and timing, including a disjoint sensitivity grid."""
from strike import *
from itertools import product
from multiprocessing import Pool
def job(t):
 hz,lift,adv,dt,lat,bias,t,eta,gap=t
 return sim(hz,.6,gap,.25,'flank',dt,t,eta,cycles=5,lift=lift,advance=adv,latency=lat,jit=bias)
if __name__=='__main__':
 q=list(csv.reader(open('strike_repeat.csv')))[0]
 if len(sys.argv)==1:
  f='timing';cases=list(product([4,8],[.017,.026,.034],[.00,.06,.11],[.0001],[0,1],[-.2,.2],[60],[.628],[2.8]))
 else:
  f='timing_check'
  # independently vary temperature and backlash, servo lag and bias, plus repeat at 50 us
  l,t=map(float,sys.argv[1:]);cases=list(product([1,4,8],[l],[t],[.0001],[0,1],[-.18,.18],[20,60],[.64,.79],[2.60,2.88]))
  cases+= [(hz,l,t,.0001,lat,err,T,eff,gap) for hz,lat,err,(T,gap),eff in product([1,4,8],[0,1],[-.2,.2],[(60,2.55),(20,2.85)],[.628,.809])]
  cases+=list(product([4,8],[l],[t],[.00005],[0,1],[-.18,.18],[60],[.64],[2.88]))
 with open(f+'.csv','w',newline='')as out,Pool(5)as pool:
  wr=csv.writer(out);wr.writerow(q)
  for ans in pool.imap(job,cases):wr.writerow(ans);out.flush()
 print('complete',f,len(cases))
