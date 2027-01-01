"""Frozen before evaluation. Params c.d. e #1. Paired old and held-out new settings."""
from key9 import *
law=policy(-.575,2.,-.734,.33,.083,.32,13,.1,.04,1.90,-.5,.115,35,.007,.35,1.1,.018)
assert list(law)==json.loads((D/'e.json').read_text())[1] if (D/'e.json').exists() else True
testF=[.50,.60,.65,.70,.75,.80,3.]
def hold(h):
 return [(b,t,e,g,l)for b,t,e,g,l in product([-.13,.13],[20,60],[.66,.77],[2.57,2.83],[0,1]) if h==8 or t==60 and g==2.83]
def trial(h):
 return [(b,60,e,2.85,l)for b,e,l in product([-.16,.16],[.65,.78],[0,1])]
def jobs():
 for h in [8,4,1]:
  for f in testF:
   for b,t,e,g,l in hold(h):
    for name,p in [('A08',None),('A09',law)]:
     yield (name,h,f,b,t,e,g,l,5,p)
def stress():
 # secondary grids for diagnostics, not part of the blind holdout.
 for f,(b,t,e,g,l) in product([.5,.6,.7,.8],trial(8)):
  for tag,p,dt,m,y in [('A08',None,.0001,1.,0.),('A09',law,.0001,1.,0.),('plain',(*law[:14],0.,0.,.018,0.),.0001,1.,0.),('speed',(*law[:14],0.,*law[15:]),.0001,1.,0.),('dt50',law,.00005,1.,0.),('mass80',law,.0001,.8,0.),('mass120',law,.0001,1.2,0.),('key-up',law,.0001,1.,.5),('key-down',law,.0001,1.,-.5)]:
   yield (tag,8,f,b,t,e,g,l,5,p,dt,None,m,y)
if __name__=='__main__':
 if sys.argv[1]=='trace':
  init9()
  for f in [.8,.6,3.]:
   r=run(('A09',8,f,-.16,60,.65,2.85,1,5,law,.0001,'trace.csv' if f==.8 else 'trace_'+str(f)+'.csv',1.,0.))
   print(dict(zip(head,r)))
 if sys.argv[1]=='hold':batch('hold',list(jobs()))
 if sys.argv[1]=='stress':batch('stress',list(stress()))
 if sys.argv[1]=='corner':batch('corner',[(n,h,f,b,t,e,g,l,5,p)for h in [8,4,1] for f in testF for b,t,e,g,l in trial(h)for n,p in [('A09',law),('A08',None)]])
 if sys.argv[1]=='sensitivity':
  batch('sensitivity',[(n,8,f,b,t,e,g,l,5,law,.0001,None,1.,0.) for n in ['damp50','damp150','damp200'] for f in [.50,.60,.70,.80]for b,t,e,g,l in trial(8)]+[('dt2u5',8,f,-.16,60,e,2.85,1,5,law,.0000025,None,1.,0.)for e,f in product([.65,.78],[.5,.8])])
