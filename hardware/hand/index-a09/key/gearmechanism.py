from gearverify import *
from gearaudit import out,recreate
def main():
 k.init9()
 gearaxis.law=best;stats=[];pts=[]
 for mode in ('low','mid','high'):
  z,rx=recreate(mode)
  fn='gear_best'+(''if mode=='mid'else '_'+mode)+'.csv'
  ref=np.loadtxt(D/fn,delimiter=',',skiprows=1)
  assert np.max(abs(ref-z[:,:18]))<1e-6
  delta=np.degrees(z[:,11:15]-z[:,3:7])
  time=z[:,0];seq=np.arange(-72,151)/240
  for i,L in enumerate(['L1','L3','L4','L5']):
   R=[3.875,2.6,2.6,2.6][i];N=[20,13,13,13][i];half=.5*ranges(mode)[i]
   diff=delta[:,i];excess=np.maximum(0,abs(diff)-half);full=max(excess)
   samp=np.interp(seq,time,diff);torque=np.interp(seq,time,rx[:,i])
   stats.append(dict(mode=mode,axis=L,half_deg=half,span_deg=np.ptp(diff),peak_excess_deg=full,peak_excess_um=1000*R*np.radians(full),
    over_count=int(sum(excess>0)),steps=len(excess),peak_drive_Nm=max(abs(z[:,7+i]))*.65*k.s.kt[i]*k.s.ratio[i],peak_reaction_Nm=max(abs(rx[:,i])),rx_at_maxerr_Nm=rx[np.argmax(excess),i]))
   for j,t in enumerate(seq):
    pts.append(dict(mode=mode,axis=L,i=j,t_s=max(t,time[0]),offset_deg=samp[j],worm_mismatch_deg=N*samp[j],equivalent_pitch_um=1000*R*np.radians(samp[j]),excess_deg=max(0.,abs(samp[j])-half),transmitted_Nm=torque[j]))
 out('best_audit',stats);out('best_phase',pts)
if __name__=='__main__':main()
