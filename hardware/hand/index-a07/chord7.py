"""Test coordinated MCP/PIP key press on geometry-based link inertias. Same 0.25 A, same scoring; no physical acceptance."""
from inertia7 import D,worker,init7
from multiprocessing import Pool
from itertools import product
import csv,sys
if __name__=='__main__':
 head=['mass_factor']+next(csv.reader(open(D/'strike_eval.csv')))+['peak_contact_N','pip_delta','mcp_delta']
 if len(sys.argv)==1:
  tag='screen'
  pitch=[(0.,0.),(.028,0.),(.052,0.),(.073,0.),(0.,.015),(.024,.009)]
  cases=[(h,err,60,eta,2.80,lat,.6,1.,p,u,adv,.017,.0001,3) for h,(p,u),adv,(eta,lat,err) in product([1,4,8],pitch,[.02,.09],[(.63,1,-.2),(.80,0,.2)])]
 else:
  tag='test'
  pitch,over,adv=map(float,sys.argv[1:4])
  cases=[(h,b,t,e,g,l,.6,1.,pitch,over,adv,.017,.0001,5) for h,b,t,e,g,l in product([1,4,8],[-.16,.16],[20,60],[.65,.78],[2.55,2.85],[0,1])]
  cases.extend((h,b,60,.65,2.85,l,.6,m,pitch,over,adv,.017,.0001,5)for h,b,m,l in product([1,4,8],[-.16,.16],[.8,1.2],[0,1]))
  cases.extend((h,b,60,.65,2.85,l,v,1.,pitch,over,adv,.017,dt,5)for h,b,l,(v,dt) in product([1,4,8],[-.16,.16],[0,1],[(.6,.00005),(3.,.0001)]))
 if 'mux' in sys.argv:cases=[c+(1,) for c in cases];tag='mux'
 with open(D/('chord_'+tag+'.csv'),'w',newline='')as f, Pool(5,initializer=init7) as p:
  w=csv.writer(f);w.writerow(head)
  for job,r in zip(cases,p.imap(worker,cases)):w.writerow(r+list(job[8:10]));f.flush()
 print(tag,len(cases))
