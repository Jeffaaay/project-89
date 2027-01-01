from control import *
from multiprocessing import Pool
def batch(tag,jobs):
 with (D/(tag+'.csv')).open('w',newline='') as f,Pool(4,initializer=init8) as pool:
  w=csv.writer(f); w.writerow(header)
  for r in pool.imap(run,jobs):
   w.writerow(r);f.flush()
if __name__=='__main__':
 if sys.argv[1]=='scan':
  aa=[(.10,.18),(.12,.14),(.145,.09),(.17,.07),(.07,.25),(.04,.32)]
  params=[(r,p,s,d,h,u,11,.12,.05,-.026,-.025)for (r,p),s,(d,h,u) in product(aa,[-.016,-.005],[(.27,.16,.28),(.32,.12,.31),(.35,.08,.28),(.38,.05,.32)])]
  batch('scan',[(str(j),(8,b,60,e,2.8,l,.6,1,.0001,4),p)for j,p in enumerate(params)for e,b,l in [(.645,-.2,1),(.8,.2,0)]])

 if sys.argv[1]=='curve':
  params=[(r,.055,s,d,h,u,11,.12,.05,-.04,c)for r,s,(d,h,u),c in product([.066,.082,.102],[-.09,-.066],[(.29,.14,.31),(.35,.08,.31),(.37,.04,.32)],[.67,.86,1.05])]
  batch('curve',[(str(j),(8,b,60,e,2.8,l,.6,1,.0001,4),p)for j,p in enumerate(params)for e,b,l in [(.645,-.2,1),(.8,.2,0)]])
 if sys.argv[1]=='refine':
  params=[(r,p,s,d,h,u,10,.11,.05,-.04,c)for (r,p),s,(d,h,u),c in product([(.105,.035),(.112,.02),(.096,.065)],[-.060,-.050],[(.29,.12,.31),(.32,.09,.32),(.27,.14,.3),(.3,.09,.36)],[1.05,1.13,1.2])]
  batch('refine',[(str(j),(8,b,t,e,g,l,.6,1,.0001,5),p)for j,p in enumerate(params)for e,b,l,t,g in [(.645,-.2,1,60,2.8),(.8,.2,0,60,2.8),(.7,.0,0,20,2.54),(.64,.2,1,20,2.9)]])
 if sys.argv[1]=='early':
  params=[(r,p,s,d,h,u,9,.10,.08,-.018,0.,0.,early,0)for (r,p),s,(d,h,u),early in product([(.14,.06),(.12,.11),(.1,.14),(.07,.2)],[-.006,.01,.018],[(.26,.18,.26),(.23,.18,.32),(.32,.12,.3)],[30.,100.])]
  batch('early',[(str(j),(8,b,t,e,g,l,.6,1,.0001,4),p)for j,p in enumerate(params)for e,b,l,t,g in [(.645,-.2,1,60,2.8),(.8,.2,0,60,2.8)]])
 if sys.argv[1]=='straight':
  params=[(r,p,s,d,h,u,10,.11,.06,sp,0.,0.,early,0)for (r,p),(s,sp),(d,h,u),early in product([(.145,.06),(.155,.045),(.165,.02),(.175,.005)],[(.02,.002),(.004,.04),(.025,-.01),(-.012,.07)],[(.22,.22,.26),(.29,.15,.25),(.33,.12,.28),(.37,.07,.31)],[80.,240.])]
  batch('straight',[(str(j),(8,b,t,e,g,l,.6,1,.0001,4),p)for j,p in enumerate(params)for e,b,l,t,g in [(.645,-.2,1,60,2.8),(.8,.2,0,60,2.8)]])
 if sys.argv[1]=='more':
  from scipy.stats import qmc
  # deterministic design search, no probability interpretation
  vals=qmc.Sobol(10,scramble=True,seed=8908).random_base2(9)
  params=[(r,p,s,d,max(.01,alltime-d),u,k,c,.04,(.034-s)*2.2-.01,0.,0.,early,0) for r,p,s,d,alltime,u,k,c,early,unused in qmc.scale(vals,[.134,.041,.004,.16,.34,.17,5,.065,50,0],[.21,.145,.052,.36,.49,.39,19,.22,500,1])]
  batch('more',[(str(j),(8,-.2,60,.645,2.8,1,.6,1,.0001,3),p)for j,p in enumerate(params)])
 if sys.argv[1]=='shift':
  params=[(r,p,s,d,h,u,k,c,.04,sp,0.,0.,300.,0,sh)for (r,p,s,d,h,u,k,c,sp),sh in product([(.2,.103,.008,.33,.08,.32,18,.155,.047),(.206,.14,.007,.336,.058,.26,14,.133,.049),(.204,.086,.009,.18,.27,.348,6.3,.077,.044),(.190,.105,.008,.31,.08,.31,16,.14,.047),(.192,.088,.01,.27,.14,.31,10,.115,.042),(.18,.097,.01,.32,.09,.31,12,.12,.042)],[.004,.006,.008,.01])]
  batch('shift',[(str(j),(8,b,t,e,g,l,.6,1,.0001,5),p[:13]+(hull,p[14]))for j,p in enumerate(params)for e,b,l,t,g in [(.645,-.2,1,60,2.8),(.8,.2,0,60,2.8),(.71,.0,0,20,2.54)]for hull in [0,1]])
 if sys.argv[1]=='lower':
  params=[(r,p,.018,.32,.12,.30,9,.10,.08,-.018,0.,0.,early,0,0)for (r,p),early in product([(.14,.06),(.134,.054),(.125,.065),(.155,.045)],[0.,100.])]
  batch('lower',[(str(j)+'.'+str(hz),(hz,b,t,e,g,l,.6,1,.0001,3),p[:13]+(hull,p[14]))for j,p in enumerate(params)for hz in [1,4] for e,b,l,t,g in [(.645,-.2,1,60,2.8),(.8,.2,0,60,2.8),(.71,.0,0,20,2.54)]for hull in [0,1]])
# Frozen using shift #5 (8 Hz), lower #3 (4 Hz), #1 (1 Hz).
def frozen(hz,mesh):
 if hz==8:return (.206,.14,.007,.336,.058,.26,14,.133,.04,.049,0.,0.,300.,mesh,.006)
 return (.134 if hz==4 else .14,.054 if hz==4 else .06,.018,.32,.12,.30,9,.10,.08,-.018,0.,0.,100.,mesh,0.)
if __name__=='__main__':
 if sys.argv[1]=='trace':
  init8()
  for h in [8,4,1]:
   print(dict(zip(header,run(('legacy',(h,-.16,60,.65,2.85,1,.6,1.,.0001,5),frozen(h,1),'trace.csv' if h==8 else f'trace{h}.csv')))))
 if sys.argv[1]=='verify':
  batch('frozen',[(tag,case,frozen(case[0],hull))for tag,case in groups()for hull in [0,1]])
 if sys.argv[1]=='stress':
  batch('stress',[('force',(8,b,60,e,2.85,l,f,1.,.0001,5),frozen(8,1))for f,e,b,l in product([.45,.5,.55,.58,.60,.62,.65,.70,.75,.8],[.65,.78],[-.16,.16],[0,1])])
 if sys.argv[1]=='pair':
  batch('pair',[('pair_'+tag,case,frozen(case[0],1))for tag,case in groups()if case[0]==8])
  init8()
  print(dict(zip(header,run(('pair_legacy',(8,-.16,60,.65,2.85,1,.6,1.,.0001,5),frozen(8,1),'tracePair.csv')))))
 if sys.argv[1]=='pairslow':
  batch('pairslow',[('pair_'+tag,case,frozen(case[0],1))for tag,case in groups()if case[0]!=8])
 if sys.argv[1]=='pairstress':
  batch('pairstress',[('pair_force',(8,b,60,e,2.85,l,f,1.,.0001,5),frozen(8,1))for f,e,b,l in product([.45,.5,.55,.58,.60,.62,.65,.70,.75,.8],[.65,.78],[-.16,.16],[0,1])])
 if sys.argv[1]=='pairloads':
  batch('pairloads',[('pair_force',(h,b,60,e,2.85,l,f,1.,.0001,5),frozen(h,1))for h,f,e,b,l in product([1,4],[.65,.70,.80],[.65,.78],[-.16,.16],[0,1])])
 if sys.argv[1]=='pairtraces':
  init8()
  for h in [1,4]:
   run(('pair_legacy',(h,-.16,60,.65,2.85,1,.6,1.,.0001,5),frozen(h,1),f'tracePair{h}.csv'))
