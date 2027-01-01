"""One factor only: compare 6 ms to 5 ms command advance at 2.5 us with unchanged scoring."""
import gearstress
from gearstress import *
from gearverify import best as frozen6
import ctypes
dt=.0000025
def row(args):
 tag,advance,m,f,b,t,e,l=args
 v=list(frozen6)
 v[13]=advance/1000.
 assert [i for i in range(18)if frozen6[i]!=v[i]]==([13]if advance==5 else [])
 orig=gearstress.best;gearstress.best=tuple(v)
 old=k.go;details=[]
 def hook(*x):
  old(*x)
  z=np.ctypeslib.as_array(ctypes.cast(x[6],ctypes.POINTER(ctypes.c_double)),shape=(round(.925/dt),21))
  n=round(.125/dt);a=int(.94*n)
  for i,r in enumerate(z[round(.3/dt):].reshape(5,n,21)):
   key=r[:,1];down=np.flatnonzero(key>=9.7);at=np.argmax(key[a:])+a
   hit=int(down[0])if len(down)else -1;ok=bool(key.max()<=10.50 and len(down)*dt*1000>=5 and key[at]<=.50)
   def tst(w):
    return round((w[0]+1)*dt*1e3,5)if len(w)else ''
   seq=np.arange(n)>hit
   rel=np.flatnonzero((key<=.5)&seq) if hit>=0 else []
   top=np.flatnonzero((key<=.01)&seq) if hit>=0 else []
   details.append([*args,i+1,int(ok),tst(down),tst(rel),tst(top),round((at+1)*dt*1e3,5),key[at],r[at,2],max(key),len(down)*dt*1e3,max(r[:,2]),int(len(rel)>0 and np.any(key[rel[0]:]>=9.70))])
 k.go=hook
 try:
  vals=rerun((m,f,b,t,e,l,dt,0.,False))
  rec=dict(zip(['step_s','key_up_mm',*head],vals))
  assert sum(x[9]for x in details)==rec['passes']
  assert abs(max(x[14]for x in details)-rec['return_mm'])<1e-6
 finally:k.go=old;gearstress.best=orig
 return [tag,advance,*vals],details
def cases():
 for tag,ms,fs,bb,ee in [
   ('main',5,(.5,),(-.13,.13),(.66,.77)),
   ('independent',5,(.5,.8),(-.11,.11),(.675,.76)),
   ('independent',6,(.5,.8),(-.11,.11),(.675,.76))]:
  yield from product((tag,),(ms,),('low','high'),fs,bb,(20,60),ee,(0,1))
if __name__=='__main__':
 with open('lead_trials.csv','w',newline='')as fp,open('lead_cycles.csv','w',newline='')as ft,Pool(4,initializer=k.init9)as pp:
  w=csv.writer(fp);w.writerow(['grid','advance_ms','step_s','key_up_mm',*head])
  v=csv.writer(ft);v.writerow('grid advance_ms case F_N bias_deg temp eff lat cycle ok hit_ms release_ms reached_top_ms return_at_ms return_mm return_force_N peak_mm bottom_ms peak_N double_hit'.split())
  for trial,details in pp.imap(row,cases()):
   w.writerow(trial);v.writerows(details);fp.flush();ft.flush()
