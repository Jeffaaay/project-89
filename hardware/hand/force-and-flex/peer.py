"""Static virtual work on A11 contacts, with actual WUJI 2.3 MJCF position control limits. SI."""
import numpy as np, csv, hashlib, sys
from pathlib import Path
import mujoco as mj
from compare import oldkt, oldrat, newkt, newrat
D=Path(__file__).resolve().parent
W=D.parent
sys.path.insert(0,str(W/'A08/ctrl'))
import control as c
import strike as s
c.s=s;c.init()
model=c.model(1.,60,2.5e-6,.8,1)
dm=mj.MjData(model)
src=s.base/'mjcf/left.xml'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='c09ae33dcbaf062a98391e5dc7d6b02bb514191fa4a585d46774914f4c027861'
m=mj.MjModel.from_xml_path(str(src)); d=mj.MjData(m)
mj.mj_forward(m,d)
root=m.body('l_index_finger_proximal').id
tip=m.body('l_index_finger_tip_sensor_frame').id
o=d.xpos[root].copy();R=d.xmat[root].reshape(3,3).copy()
up=R[:,1];m.opt.gravity[:]=-up*9.81
j=np.array([m.joint(k).id for k in s.names]);u=np.array([m.actuator('l_FFJ'+str(i)).id for i in range(4)])
assert np.all(m.actuator_trnid[u,0]==j) and np.allclose(m.actuator_gear[u,0],1)
assert np.all(m.actuator_ctrllimited[u]) and np.all(m.jnt_actfrclimited[j])
assert np.array_equal(j,m.jnt_qposadr[j]) and np.array_equal(j,m.jnt_dofadr[j])
lim=np.minimum(m.actuator_forcerange[u,1],m.jnt_actfrcrange[j,1]);kp=m.actuator_gainprm[u,0]
print('limits Nm',lim,'kp',kp)
assert np.allclose(m.actuator_biasprm[u,1],-kp)
def cap(L,g,lo,hi):
 assert np.all((lo<=g)&(g<=hi))
 return np.divide(np.where(L>=0,hi-g,g-lo),np.abs(L),out=np.full(4,np.inf),where=np.abs(L)>1e-10)
def wuji(q,p):
 d.qpos[j]=q;d.qvel[:]=0
 mj.mj_forward(m,d)
 J=np.empty((3,m.nv));mj.mj_jac(m,d,J,None,o+R@p,tip)
 L=-up@J[:,j]
 g=d.qfrc_bias[j]-d.qfrc_passive[j]
 lo,hi=(m.actuator_ctrlrange[u].T-q)*kp
 lo=np.maximum(-lim,lo);hi=np.minimum(lim,hi)
 ct=any(any(root<=m.geom_bodyid[k]<=tip for k in co.geom) and co.dist<0 for co in d.contact)
 pd=cap(L,0,lo,hi);pg=cap(L,g,lo,hi)
 d.ctrl[u]=q+(g+L*min(pg))/kp
 mj.mj_fwdActuation(m,d)
 err=max(abs(d.qfrc_actuator[j]-g-L*min(pg)))
 return L,cap(L,0,-lim,lim),pd,pg,err,int(ct)
data=W/'A11/control/all.npy'
assert hashlib.sha256(data.read_bytes()).hexdigest()=='95c7b25da417ac8051511760600966cc74bd912b9779f5607231027f8fb8bdef'
a=np.load(data,mmap_mode='r')
ii=np.flatnonzero((a[:,1]>=9.7)&(a[:,2]>0)&(a[:,18]<200))
print('n',len(ii))
aold=oldkt*oldrat*.25*.65/1000;anew=newkt*newrat*.25*.65/1000
J=np.empty((3,model.nv));rows=[];errs=[];pts=[]
for i in ii:
 b=a[i-1];q=b[3:7]
 dm.qpos[:4]=q;dm.qpos[4:8]=b[11:15];dm.qpos[8]=b[1]/1000
 mj.mj_forward(model,dm)
 contact=min(dm.contact,key=lambda z:abs(-14.5-1000*z.pos[2]-a[i,18]))
 assert 5 in model.geom_bodyid[contact.geom]
 p=contact.pos.copy()
 mj.mj_jac(model,dm,J,None,p,5)
 L,t,pd,pg,e,col=wuji(q,p)
 errs.append([max(abs(-J[1,:4]-L)),e,col,abs(-14.5-1000*p[2]-a[i,18])])
 O=cap(L,0,-aold,aold);N=cap(L,0,-anew,anew)
 rows.append([i,*np.degrees(q),*L,*p,*[v.min() for v in [O,N,t,pd,pg]],*[v.argmin() for v in [O,N,t,pd,pg]]])
 pts.append(dm.xmat[5].reshape(3,3).T@(p-dm.xpos[5]))
x=np.array(rows);E=np.array(errs)
print('max J delta, torque residual, penetration flag, contact mismatch',E.max(0),'n contact',E[:,2].sum())
print('min',x.min(0));print('max',x.max(0))
# Rotate all contacts back to q=0, apply the same force direction at these local points.
# This geometric sensitivity does not impose a new key contact or simulate a straight-finger press.
d.qpos[:]=0;mj.mj_forward(m,d)
l0=np.array([R.T@(d.xpos[tip]+d.xmat[tip].reshape(3,3)@v-o) for v in pts])
print('mujoco',mj.__version__)
# Cap-only sensitivity using the example SDK effort limits. Not hardware measurements.
profiles={'fine':(.37224,.15057),'daily':(.4136,.1673),'firm':(.6204,.25095),'tool_short':(.49632,.20076)}
eq=[]
for label,(a1,a2) in profiles.items():
 budget=np.array([a1,a2,a2,a2]);z=budget/np.abs(x[:,5:9])
 eq.append(('SDK_effort_'+label,z.min(1),z.argmin(1)))
straight=[]
for p0 in l0:
 L,T,P,G,er,ct=wuji(np.zeros(4),p0)
 assert er<1e-9 and not ct
 straight.append(np.stack([cap(L,0,-anew,anew),cap(L,0,-aold,aold),T,P,*[np.array([a,b,b,b])/np.maximum(abs(L),1e-12) for a,b in profiles.values()]]))
for label,bounds in zip(['A11','R30','WUJI_torque_bound','WUJI_default_position',*['SDK_effort_'+n for n in profiles]],np.array(straight).transpose(1,0,2)):
 eq.append(('straight_'+label,bounds.min(1),bounds.argmin(1)))
for budget in [aold,anew]:
 # Common XML position law on the same left index. Check if the drive-based limits bind first.
 z=np.minimum(budget/np.abs(x[:,5:9]),1e9)
 assert np.all(z.min(1)<x[:,15])
print('independent joint torque need mNm @ 1.63 and 3N',abs(x[:,5:9]).max(0)*1630,abs(x[:,5:9]).max(0)*3000)
with (D/'peer.csv').open('w',newline='') as f:
 z=csv.writer(f);z.writerow('case n min_N median_N max_N MCP_limited ABD_limited PIP_limited DIP_limited'.split())
 for k,name in enumerate(['R30','A11','WUJI_torque_bound','WUJI_default_position','WUJI_default_position_gravity']):
  y=x[:,12+k];z.writerow([name,len(y),*np.percentile(y,[0,50,100]),*np.bincount(x[:,17+k].astype(int),minlength=4)])
 for label,y,k in eq:z.writerow([label,len(y),*np.percentile(y,[0,50,100]),*np.bincount(k,minlength=4)])
assert E[:,0].max()<1e-6 and E[:,1].max()<1e-9 and E[:,3].max()<1e-3
