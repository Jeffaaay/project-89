"""Separate free motion in the two meshes and the thrust faces. A kinematic hypothesis only.
No geometry clipping. Soft-limit excess remains in the final pair and is reported.
"""
import numpy as np,sys,csv
from pathlib import Path
P=Path(__file__).resolve().parent
def derive(z):
 q=np.degrees(z[:,3:7]);r=np.degrees(z[:,11:15])
 records=[];result=[]
 for i in range(4):
  profile=np.loadtxt(P/f'envelope{i}.csv',delimiter=',',skiprows=1)
  period=180/(13 if i else 20)
  phase=q[:,i]%period;delta=r[:,i]-q[:,i]
  def flank(col):return np.interp(phase,profile[:,0],profile[:,col],period=period)
  sp=np.where(delta<0,flank(2),flank(5));total=np.where(delta<0,flank(3),flank(6))
  # Hypothesis: the pinion takes up its free play first. The thrust faces take up axial motion next.
  tooth=np.sign(delta)*np.minimum(abs(delta),sp)
  w=r[:,i]-tooth
  shift=-np.clip(np.radians(w-q[:,i])*(2.6 if i else 3.875),-.025,.025)
  excess=np.maximum(0,abs(delta)-total)
  result.extend([np.radians(w),shift])
  for idx in range(len(phase)):
   records.append([idx,'L'+'1345'[i],float(q[idx,i]),float(delta[idx]),tooth[idx],w[idx],shift[idx],total[idx],excess[idx]])
 return np.column_stack(result),records
if __name__=='__main__':
 tr=np.loadtxt(P/'key'/(sys.argv[1]+'.csv'),delimiter=',',skiprows=1)
 t=np.arange(-72,151)/240.
 z=np.array([np.interp(t,tr[:,0],v)for v in tr.T]).T
 data,rows=derive(z)
 with open(P/'reconstruction.csv','w',newline='')as f:
  a=csv.writer(f);a.writerow('frame unit q_deg motor_minus_out_deg spur_deg worm_equiv_deg shift_mm limit_deg soft_excess_deg'.split());a.writerows(rows)
 np.savetxt(P/'visual/gear.csv',data,delimiter=',',header='w1_rad,x1_mm,w3_rad,x3_mm,w4_rad,x4_mm,w5_rad,x5_mm',comments='')
 for i in range(4):
  a=np.radians(1)*np.array([x[-1]for x in rows if x[1]=='L'+'1345'[i]])*(2.6 if i else 3.875)*1000
  print(i,len(a),sum(a>.0001),max(a))
