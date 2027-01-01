"""Audit an observed top-pad contact. Quasi-static bound is not the dynamic score."""
from key9 import *
init9()
import strike as s
import mujoco as mj
mdl=c.model(1.,2.85,.0001,.6,1)
d=mj.MjData(mdl)
mj.mj_forward(mdl,d)
def upper(ii):
 # MCP pivot at origin. Triangle inequality on rigid-link translation vectors.
 r=np.linalg.norm(mdl.body_ipos[ii]);j=ii
 while j!=0:
  r+=np.linalg.norm(mdl.body_pos[j]);j=mdl.body_parentid[j]
 return mdl.body_mass[ii]*9.80665*r
gub=sum(upper(j)for j in range(1,6))
edge=-d.geom_xpos[-1,2]-mdl.geom_size[-1,2]
with (D/'static_bound.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow('eta MCP_max_Nm gravity_upper_Nm min_arm_mm three_N_required_Nm upper_N'.split())
 for e in [.65,.66,.77,.78,.8]:
  m=.25*s.ratio[0]*s.kt[0]*e
  w.writerow(np.round([e,m,gub,1000*edge,3*edge,(m+gub)/edge],7))
with (D/'lever.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow('file note t_ms key_mm X_mm joint arm_mm bias_Nm max_Nm static_N_ceiling'.split())
 for fn in [E/'tracePair.csv',D/'trace_0.6.csv',D/'trace.csv']:
  z=np.loadtxt(fn,delimiter=',',skiprows=1)
  for note,y in enumerate(z[z[:,0]>0].reshape(5,-1,18)):
   inds=np.flatnonzero((y[:,1]>=9.70)&(y[:,2]>.01))
   for j in inds:
    # Contact output in row j corresponds to the state entering the integration step.
    row=y[j-1];d.qpos[:4]=row[3:7];d.qpos[4:8]=row[11:15];d.qpos[8]=row[1]*.001;d.qvel[:]=0
    mj.mj_forward(mdl,d)
    if not d.ncon:continue
    pos=d.contact[0].pos.copy()
    J=np.zeros((3,mdl.nv));mj.mj_jac(mdl,d,J,None,pos,5)
    assert abs(abs(d.contact[0].frame[1])-1)<.001
    for i,name in [(0,'MCP'),(2,'PIP'),(3,'DIP')]:
     arm=-J[1,i]
     cap=.25*s.ratio[i]*s.kt[i]*.65
     w.writerow([fn.name,note+1,round(row[0]*1000,2),round(row[1],4),round(-pos[2]*1.e3-14.5,4),name,*np.round([1.e3*arm,d.qfrc_bias[i],cap,(cap-d.qfrc_bias[i])/arm],7)])
    break
   else:raise ValueError('No bottom contact')
