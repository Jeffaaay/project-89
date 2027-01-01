"""Evaluate the *same* 117.5 ms and 117.6 ms endpoints without modifying the scoring."""
from gearstress import *
import ctypes
def capture(args):
 m,b,t,e,l,dt=args
 old=k.go
 rows=[]
 def copy(*x):
  old(*x)
  z=np.ctypeslib.as_array(ctypes.cast(x[6],ctypes.POINTER(ctypes.c_double)),shape=(round(.925/dt),21))
  a=round(.1175/dt)-1;bb=round(.1176/dt)-1
  for i,r in enumerate(z[round(.3/dt):].reshape(5,-1,21)):
   ms=(np.arange(1,len(r)+1)*dt*1000)
   k0=r[:,1];f=r[:,2];peak=int(np.argmax(k0[a+1:])+a+1)
   bottom=np.flatnonzero(k0>=9.7)[0]
   release=np.flatnonzero(k0[bottom:]<=.5)[0]+bottom
   stop=np.flatnonzero(k0[release:]<=.01)
   rows.append(dict(mode=m,b=b,T=t,eta=e,lat=l,dt_us=dt*1e6,cycle=i+1,release_ms=ms[release],at_top_ms=ms[release+stop[0]] if len(stop)else '',ret_ms=ms[peak],ret_mm=k0[peak],ret_contact_N=f[peak],max_final_contact_N=max(f[a:]),max_incl_1175_mm=max(k0[a:]),max_incl_1176_mm=max(k0[bb:]),ret_pass=int(k0[peak]<=.5)))
 k.go=copy
 try:
  result=rerun((m,.5,b,t,e,l,dt,0.,False))
  rec=dict(zip(['step_s','key_up_mm',*head],result))
  assert abs(max(r['ret_mm']for r in rows)-rec['return_mm'])<1e-6
 finally:k.go=old
 return rows
if __name__=='__main__':
 k.init9()
 data=[]
 for config in [('low',.13,20,.77,1),('mid',.16,60,.78,1)]:
  for dt in (.0001,.00005,.000025,.0000025):
   seq=capture((*config,dt));data.extend(seq)
   print(config[0],dt,max(seq,key=lambda r:r['ret_mm']))
 out('window',data)
