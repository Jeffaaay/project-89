"""Reintegrate full-precision applied currents. Distinguish *transmitted* torque from motor torque."""
from gearaxis import *
from collections import Counter
from statistics import median
from itertools import groupby
import ctypes
def out(name,data):
 with (D/('gear_'+name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,list(data[0]));w.writeheader();w.writerows(data)
def recreate(mode):
 # Capture exact unrounded currents with no change in control ABI, then step MuJoCo independently.
 old=k.go
 raw=[]
 def wrapped(*x):
  old(*x)
  raw.append(np.ctypeslib.as_array(ctypes.cast(x[6],ctypes.POINTER(ctypes.c_double)),shape=(9250,21)).copy())
 k.go=wrapped
 try:split((mode,8,.8,-.16,60,.65,1,None))
 finally:k.go=old
 z=raw[0];m=k.c.model(1.,2.85,.0001,.8,1);s=k.s;mj=s.mj
 back=m.tendon_range.copy();m.tendon_range[:]=np.radians(ranges(mode)[:,None]*np.array([[-.5,.5]]))
 d=mj.MjData(m);mj.mj_forward(m,d)
 reaction=[];err=[];rate=s.ratio*s.kt*.65
 for row in z:
  d.qfrc_applied[4:8]=row[7:11]*rate
  mj.mj_step(m,d)
  reaction.append(-d.qfrc_constraint[4:8].copy())
  err.append(max(abs(d.qpos[:8]-np.r_[row[3:7],row[11:15]])))
 m.tendon_range[:]=back
 assert max(err)<1e-12
 return z,np.array(reaction)
def grid():
 data=list(csv.DictReader(open(D/'gear_grid.csv')))
 tab=[]
 for (tag,F),seq in groupby(data,lambda r:(r['case'],r['F_N'])):
  rows=list(seq)
  def val(k,f=max):return f(float(r[k])for r in rows)
  tab.append(dict(mode=tag,key_N=F,groups=len(rows),count=5*len(rows),passed=int(val('passes',sum)),first=int(val('first_ok',sum)),fail_down=int(val('fail_press',sum)),fail_up=int(val('fail_ret',sum)),min_mm=val('min_mm',min),max_mm=val('max_mm'),return_mm=val('return_mm'),peak_N=val('peak_N'),median_N=val('peak_N',median),Wmed=val('Wmean',median),other_N=val('max_other_N')))
 out('scores',tab)
def main():
 grid()
 k.init9()
 src=np.load(A5.parent/'A04'/'a4.npz')
 events=list(csv.DictReader(open(D.parent/'play_events.csv')))
 observed={(int(r['i']),r['a'][:2]):float(r['mm3']) for r in events if r['kind']=='vol'}
 assert len(observed)==556
 stat=[];frames=[]
 for mode in ('old','mid','low','tight'):
  z,rx=recreate(mode);t=z[:,0]
  ds=np.degrees(z[:,11:15]-z[:,3:7])
  seq=np.arange(-72,151)/240
  fds=np.array([np.interp(seq,t,v) for v in ds.T]).T
  ts=np.array([np.interp(seq,t,v) for v in rx.T]).T
  ref=np.loadtxt(D/('trace.csv' if mode=='old' else 'gear_'+{'low':'low','tight':'tight','mid':'trace'}[mode]+'.csv'),delimiter=',',skiprows=1)
  assert np.max(abs(ref-z[:,:18]))<1.e-6
  for i,L in enumerate(['L1','L3','L4','L5']):
   R=[3.875,2.6,2.6,2.6][i];N=[20,13,13,13][i]
   half=.5*ranges(mode)[i]
   # Actual symmetric supports directly measured from the design files.
   u=src[L+'_support1_v'][:,0];d1=src[L+'_collar1_v'][:,0];d2=src[L+'_collar2_v'][:,0]
   play=sorted([abs(d1.max()-u.min()),abs(d1.min()-u.max()),abs(d2.max()-u.min()),abs(d2.min()-u.max())])[:2]
   assert np.allclose(play,[.025,.025],atol=1e-5)
   hit=np.array([observed.get((j,L),0.) for j in range(len(seq))]) if mode=='old' else np.zeros(len(seq))
   delta=fds[:,i];dabs=abs(delta);r=ts[:,i]
   iy=int(np.argmax(hit));ik=np.argmax(dabs);full=abs(ds[:,i])
   beyond=full>half;active=abs(rx[:,i])>1e-8
   kx=np.argmax(full)
   # For a conservative amplitude screen we compare the *full* reversal span to the largest
   # A05 full clearance among eight sampled phases, without assuming centered clearance.
   stat.append(dict(mode=mode,axis=L,total_gap_deg=2*half,minus_mm=play[0],plus_mm=play[1],
    phase_samples=223,min_deg=min(delta),max_deg=max(delta),span_deg=np.ptp(delta),worm_max_mismatch_deg=N*max(dabs),
    A05_8_max_full_deg=ranges('high')[i],span_excess_deg=max(0,np.ptp(delta)-ranges('high')[i]),
    max_shift_at_pitch_um=1000*R*np.radians(max(dabs)),positive=int(sum(hit>0)) if mode=='old' else '',
    positive_inside=int(sum((hit>0)&(dabs<=half)))if mode=='old' else '',
    positive_no_torque=int(sum((hit>0)&(abs(r)<1.e-8)))if mode=='old' else '',
    max_mm3=max(hit) if mode=='old' else '',index=iy if max(hit)>0 else '',peak_hit_phase_deg=delta[iy] if max(hit)>0 else '',peak_hit_tau_Nm=r[iy] if max(hit)>0 else '',
    physical_steps=len(full),steps_over=int(sum(beyond)),steps_active=int(sum(active)),
    max_relative_deg=max(full),over_deg=max(0,max(full)-half),over_um=max(0,max(full)-half)*np.pi/180*R*1000,
    worst_t=t[kx],drive_abs_Nm=max(abs(z[:,7+i]))*.65*k.s.kt[i]*k.s.ratio[i],
    limit_reaction_abs_Nm=max(abs(rx[:,i])),reaction_at_max_phase_Nm=rx[kx,i]))
   for j,when in enumerate(seq):
    frames.append(dict(mode=mode,i=j,t_s=max(when,t[0]),axis=L,offset_deg=delta[j],worm_difference_deg=N*delta[j],
     equivalent_pitch_um=1000*R*np.radians(delta[j]),beyond_limit_deg=max(0,dabs[j]-half),transmitted_Nm=r[j],
     input_equiv_Nm=np.interp(when,t,z[:,7+i])*.65*k.s.kt[i]*k.s.ratio[i],
     mm3=hit[j] if mode=='old' else ''))
 out('phase',frames);out('audit',stat)
if __name__=='__main__':main()
