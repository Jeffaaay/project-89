"""Audit whether return-phase contact precedes the new command. No parameter search."""
import leadverify as lv
import leadsummary as sl
import numpy as np
import ctypes
def inspect(advance):
 old=lv.k.go
 cuts=[];profile=[]
 def record(*x):
  old(*x)
  z=np.ctypeslib.as_array(ctypes.cast(x[6],ctypes.POINTER(ctypes.c_double)),shape=(round(.925/lv.dt),21))
  for i,r in enumerate(z[round(.3/lv.dt):].reshape(5,-1,21)):
   n=round((125.-advance)/.0025)-1
   t=np.arange(1,len(r)+1)*.0025
   top=np.flatnonzero((t>80.)&(r[:,1]<=.01))[0]
   contact=top+np.flatnonzero(r[top:,2]>.01)[0]
   over=np.flatnonzero((t>t[top])&(r[:,1]>.5))
   cuts.append(dict(advance_ms=advance,cycle=i+1,top_ms=t[top],recontact_ms=t[contact],command_ms=t[n],mm_at_command=r[n,1],N_at_command=r[n,2],first_over_half_ms=t[over[0]]if len(over)else '',return_mm=r[-1,1],return_N=r[-1,2]))
   for tick in np.arange(96.,125.01,.25):
    a=round(tick/.0025)-1
    profile.append(dict(advance_ms=advance,cycle=i+1,t_ms=tick,key_mm=r[a,1],contact_N=r[a,2],mcp_rad=r[a,3],pip_rad=r[a,5],dip_rad=r[a,6],I1_A=r[a,7],I4_A=r[a,9],I5_A=r[a,10],key_mps=r[a,15]))
 lv.k.go=record
 try:
  trial,detail=lv.row(('main',advance,'low',.5,.13,20,.77,1))
 finally:lv.k.go=old
 source=sl.read('gear_step' if advance==6 else 'lead_trials')
 ref=[r for r in source if r['case']=='low' and r['eff']=='0.77' and r['bias_deg']=='0.13' and r['temp']=='20' and r['lat']=='1' and float(r['step_s'])==lv.dt]
 assert len(ref)==1
 assert abs(float(ref[0]['return_mm'])-max(i['return_mm']for i in cuts))<1e-6
 return cuts,profile
if __name__=='__main__':
 lv.k.init9()
 cuts=[];profile=[]
 for a in (6,5):
  c,p=inspect(a);cuts.extend(c);profile.extend(p)
 sl.write('lead_edge',cuts);sl.write('lead_profile',profile)
