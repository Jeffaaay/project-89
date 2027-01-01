from key9 import *
train=[(.64,.8,-.2,1),(.8,.5,.2,0)]
def sweep(name,params,samples=train,hzs=[8],n=3):
 params=list(params); (D/(name+'.json')).write_text(json.dumps(params))
 batch(name,[(i,h,f,b,60,e,2.88,l,n,p)for i,p in enumerate(params) for h in hzs for e,f,b,l in samples])
def show(name):
 params=json.loads((D/(name+'.json')).read_text())
 rows=list(csv.DictReader(open(D/(name+'.csv'))))
 top=[]
 from itertools import groupby
 for i,group in groupby(rows,key=lambda r:r['case']):
  gg=list(group);p=params[int(i)]
  def stat(k,fun=max):return round(fun(float(r[k]) for r in gg),3)
  top.append((stat('passes',sum),-stat('peak_N'),stat('min_mm',min),stat('return_mm'),stat('bottom_ms',min),stat('min_x_mm',min),stat('pre_mm'),stat('max_other_N'),i,[round(x,3)for x in p]))
 print('best');print(*sorted(top,reverse=True)[:8],sep='\n')
 print('best range');print(*sorted(top,key=lambda r:r[2]-max(0,r[3]-.5),reverse=True)[:4],sep='\n')
if __name__=='__main__':
 name=sys.argv[1]
 if name=='a':
  sweep(name,[policy(m,p,m0,d,h,u,p0=p0,d0=-.5,dd=dd) for m,(p0,p),m0,(d,h,u),dd in product([-.59,-.56,-.535],[(1.90,2.),(1.85,2.02)],[-.765,-.74],[(.29,.12,.28),(.34,.10,.27)],[.035,.12,.20])])
 if name=='b':
  sweep(name,[policy(m,2.,m0,d,h,u,p0=1.9,d0=-.50,dd=.125,feedback=.24,lead=lead,extra=ve,w0=.018) for m,m0,(d,h,u),lead,ve in product([-.57,-.55],[-.748,-.733],[(.295,.12,.28),(.335,.09,.27)],[0.,25.,100.],[0.,1.,2.,3.])])
 if name=='s' :name=sys.argv[2]
 if name in ("a","b"):show(name)
 if name=='c':
  from scipy.stats import qmc
  seq=qmc.Sobol(11,scramble=True,seed=899).random_base2(7)
  params=[policy(m,P,m0,d,d2-d,u,k,c,p0=1.9,d0=-.50,dd=dd,feedback=fb,lead=100,extra=1.1,w0=.018,shift=sh)for m,P,m0,d,d2,u,k,c,dd,fb,sh in qmc.scale(seq,[-.59,1.95,-.748,.30,.395,.26,8,.09,.095,.15,.003],[-.55,2.025,-.732,.38,.44,.33,18,.17,.175,.45,.009])]
  sweep(name,params,train+[(.64,.50,.2,1),(.8,.8,-.2,0)])
  show(name)

 if name=='d':
  params=[policy(m,P,m0,.33,.083,.32,k,c,p0=1.9,d0=-.5,dd=dd,feedback=fb,lead=lead,extra=1.1,w0=.018,shift=.007)
  for m,P,m0,k,c,dd,fb in [(-.575,2.,-.734,13,.10,.115,.35),(-.565,1.99,-.734,14,.125,.125,.33),(-.57,2.,-.733,14,.133,.125,.24),(-.58,2.01,-.739,17,.13,.105,.28)]for lead in [0,25,100]]
  sweep(name,params,train+[(.64,.5,.2,1),(.80,.8,-.2,0)],hzs=[8,4,1],n=2)
  show(name)
 if name=='e':
  params=[policy(m,2.,-.734,d,.083,.32,13,.10,.04,1.9,-.50,.115,lead,.007,fb,1.1,.018)for m,d,lead,fb in product([-.575,-.565],[.33,.37,.4,.43,.46],[20,35],[.35])]
  sweep(name,params,train+[(.64,.5,.2,1),(.8,.8,-.2,0)],hzs=[4,8],n=3)
  show(name)
