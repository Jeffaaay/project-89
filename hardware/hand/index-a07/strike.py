"""A07 simulated piano key. Unloaded WUJI reference inertials (published armature removed), lumped A07 drive, separate slider contact. No empirical parameters."""
from pathlib import Path
import csv,sys,os,math,numpy as np,xml.etree.ElementTree as ET,trimesh as tm,mujoco as mj
here=Path(__file__).resolve().parent;os.chdir(here)
base=Path(os.environ.get('WUJI_BODY',here.parent/'r26verify/motion/wuji'))
geom=tm.load_mesh(base/'meshes/left/l_index_finger_tip_sensor_frame.STL')
tip=geom.vertices[geom.vertices[:,1].argmin()]
rq=ET.parse(base/'mjcf/left.xml').find(".//body[@name='l_index_finger_proximal']")
rq.set('pos','0 0 0');rq.set('quat','1 0 0 0')
for body in rq.iter('body'):
 for ch in list(body):
  if ch.tag not in ['inertial','joint','body']:body.remove(ch)
  elif ch.tag=='joint':
   ch.set('armature','0');ch.set('damping','.0009')
names=[k.get('name') for k in rq.iter('joint')]
attr=lambda v:' '.join('%.10g'%x for x in v)
ET.SubElement(list(rq.iter('body'))[-1],'geom',name='tip',pos=attr(tip+[0,.003,0]),type='sphere',size='.003',condim='1',solref='.0009 1',solimp='.94 .99 .0001')
root=ET.tostring(rq,encoding='unicode')
def origin():
 m=mj.MjModel.from_xml_string('<mujoco><compiler angle="radian"/><worldbody>'+root+'</worldbody></mujoco>')
 d=mj.MjData(m);mj.mj_forward(m,d);return d.geom_xpos[0]+[0,-.003,0]
at=origin()
ratio=np.array([104.,52,52,52]);kt=np.array([3,1.2,1.2,1.2])*1e-3/.55
vm=np.array([12.,6,6,6]); kE=(vm-.55*np.array([2.97,1.75,1.75,1.75]))/(np.array([17500,19000,19000,19000])*math.pi/30)
def Rval(T):
 rows=list(csv.DictReader(open('electronics/drive_dc.csv')))
 return np.array([max(float(v['Rtotal']) for v in rows if float(v['Rc'])==.02 and int(v['axis'])==i and int(v['T_C'])==T) for i in [1,3,4,5]])
# rough cylindrical inertia incl shaft scaled to output, units kg.m2. WUJI body inertia proxies unchanged
ar=ratio**2*np.array([2.45e-8,3.3e-9,3.3e-9,3.3e-9])
def model(dt,lost,force):
 src,mx='', ''
 for i,n in enumerate(names):
  # 4 independent rotor dofs with limited relative displacement; spring is NOT added across backlash
  src+=f'<body pos="0 0 {i}"><inertial pos="0 0 0" mass="0.001" diaginertia="1e-9 1e-9 1e-9"/><joint name="m{i}" type="hinge" axis="1 0 0" armature="{ar[i]}" damping="0.00015"/></body>'
  g=max(.00001,np.deg2rad(lost/2))
  mx+=f'<fixed limited="true" range="{-g} {g}" solreflimit=".00065 1" solimplimit=".96 .995 .0001"><joint joint="m{i}" coef="1"/><joint joint="{n}" coef="-1"/></fixed>'
 # gravcomp + spring preload using springref
 k=force*.54/.010
 src+=f'<body pos="{attr(at+[0,-.0041,0])}" gravcomp="1"><joint type="slide" axis="0 -1 0" name="key" stiffness="{k}" springref="{-.46*force/k}" range="0 .010" limited="true" damping=".55" solreflimit=".00085 1" solimplimit=".98 .997 .00025"/><geom name="face" type="box" size=".011 .0038 .033" mass=".043" condim="1" solref=".0009 1" solimp=".94 .99 .0001"/></body>'
 xml=f'<mujoco><compiler angle="radian" autolimits="true"/><option timestep="{dt}" gravity="0 -9.80665 0" integrator="implicitfast" iterations="50" tolerance="1e-10"/><worldbody>{root}{src}</worldbody><tendon>{mx}</tendon></mujoco>'
 m=mj.MjModel.from_xml_string(xml)
 return m,xml
def sim(hz=1,force=.6,lost=2.8,im=.25,law='dual',dt=.0001,T=20,eta=.628,cycles=3,save=False,lift=0.,advance=0.,latency=0,jit=0.,pip=0.,extra=0.,monitor=False,mux=False):
 # signed motor drive; equivalent terminal voltage bound, no regenerative boost
 rate=ratio*kt*eta;R=Rval(T)
 m,xml=model(dt,lost,force);d=mj.MjData(m)
 mj.mj_forward(m,d)
 N=int(round(1/(hz*dt)));n0=int(.09/dt)
 load6=np.zeros(6);top=0.;trace=[];kp=np.array([12.,2.1,4.8,2.2]);kd=np.array([.126,.010,.031,.0095])
 # motor and output encoders sampled at 1kHz (ideal resolution, zero transport lag)
 h=int(round(.001/dt));K=kp*1.3;curr=np.zeros(4)
 upper=np.array([.111+.006+extra,0.,pip,0.])
 gap=np.radians(lost*.5)
 hist=[];am=np.array([.000462,.00007,.000065,.000012])
 # Optional T2..5 rotating readout. 4 half-ms slots, 0.5 ms conversion + read budget each.
 read_q=d.qpos[:4].copy();read_v=d.qvel[:4].copy();pending=None
 for j in range(-n0,N*cycles):
  if mux and (j+n0)%(h//2)==0:
   if pending is not None:
    i,xs,vs=pending;read_q[i]=xs;read_v[i]=vs
   i=((j+n0)//(h//2))%4
   pending=(i,float(d.qpos[i]),float(d.qvel[i]))
  if j%h==0:
   hist.append((read_q.copy(),read_v.copy()) if mux else (d.qpos[:4].copy(),d.qvel[:4].copy()))
   q,v=hist[max(0,len(hist)-1-latency)]
   if jit:
    q=q+np.array([1,0,-1,1])*math.radians(jit)
   rm=d.qpos[4:8];rv=d.qvel[4:8]
   f=max(0,j/N)%1; s=min(1,max(0,(f if f<.4-advance*.5 else .8-f-advance)/.3));u=(10-15*s+6*s*s)*s**3
   vel=(30*s**2-60*s**3+30*s**4)*hz/.3*(1 if f<.4-advance*.5 else -1)
   acc=(60*s-180*s*s+120*s**3)*(hz/.3)**2
   qd=upper*u;vv=upper*vel;accel=acc*upper
   if lift:
    qd[0]-=lift*(1-u);vv[0]+=lift*vel;accel[0]+=lift*acc

   ff=d.qfrc_bias[:4].copy()+accel*am
   if law=='motor':tau=kp*(qd-rm)+kd*(vv-rv)+ff
   elif law=='dual':
    tau=K*(qd-q)+kd*(vv-.25*v-.75*rv)+ff+.20*kp*(qd-rm)
   else:
    # predict loaded flank from estimated required torque including measured position and model key spring
    load=np.array([.092,0,.055,.023])*force*min(1.,max(0,(u-.055)*2.4))*(.46+.54*u)
    est=ff+load+kp*(qd-q)
    flank=np.tanh(est/.006)*gap
    tau=kp*(qd+flank-rm)+kd*(vv-rv)+.63*kp*(qd-q)+ff+.78*load
   curr=np.clip(tau/rate,-im,im)
  lim=np.maximum(0.,vm-np.abs(d.qvel[4:8])*ratio*kE)/R
  Ia=np.clip(curr,-lim,lim)
  d.qfrc_applied[4:8]=Ia*rate
  mj.mj_step(m,d)
  if j>=0:
   if monitor and d.ncon:
    mj.mj_contactForce(m,d,0,load6);top=max(top,float(load6[0]))
   trace.append([j*dt,d.qpos[8]*1000,d.qvel[8],d.qpos[0],d.qpos[2],*Ia,np.sum(Ia**2*R),d.ncon,max(abs(d.qpos[:4]-d.qpos[4:8]))])
 z=np.array(trace);runs=z.reshape(cycles,N,-1);peak=runs[:,:,1].max(axis=1);ret=runs[:,int(.94*N):,1].max(axis=1)
 down=(peak>=9.70)&(ret<=.50)&(peak<=10.5)
 rms=np.sqrt(np.mean(z[:,5:9]**2,axis=0))
 if save:
  np.savetxt('key_trace.csv',z[::h],delimiter=',',header='t,mm,mps,mcp,pip,I1,I3,I4,I5,Pinput,contacts,lost_rad',comments='')
  Path('key.xml').write_text(xml)
 assert np.isfinite(z).all() and abs(d.time-len(range(-n0,N*cycles))*dt)<.00001
 bottom=np.sum(runs[:,:,1]>=9.7,axis=1)*dt
 valid=down & (bottom>=.005)
 return [hz,force,lost,im,law,dt,T,eta,cycles,int(sum(down)),round(min(peak),4),round(max(peak),4),round(max(ret),4),*np.round(rms,5),round(np.mean(z[:,9]),5),round(np.rad2deg(z[:,-1].max()),5),lift,advance,latency,jit,round(min(bottom)*1000,2),int(sum(valid))]+([round(top,4)] if monitor else [])
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'dev'
 with open('strike_'+mode+'.csv','w',newline='')as file:
  w=csv.writer(file)
  w.writerow('Hz key_N gap_deg A_cap law dt temp efficiency count pass min_mm max_mm return_mm rms1 rms3 rms4 rms5 Wmean peak_relative_deg lift advance latency jit bottom_ms hold_pass'.split())
  from itertools import product
  if mode=='dev': cases=[(f,.6,2.8,.25,l)for f in [1,8] for l in ['motor','dual','flank']]
  if mode=='eval':cases=list(product([1,4,8],[.6,3.],[.001,2.8],[.25,.55],['motor','dual','flank']))
  if mode=='check':cases=list(product([1,8],[.6],[2.8],[.25,.55],['dual','flank'],[.00005],[20,60],[.628,.809]))
  if mode=='trial':
   for x,b,c in product([0,.008,.017,.026],[0,.03,.06],[.25,.35,.45]):
    w.writerow(sim(8,.6,2.8,c,'flank',cycles=5,lift=x,advance=b));file.flush()
   sys.exit(0)
  if mode=='repeat':
   lift,adv,im=[float(t) for t in sys.argv[2:]]
   for hz,lat,err,tor,eff,loss in product([1,4,8],[0,1],[-.2,.2],[(60,2.55),(20,2.85)],[.628,.809],[.6]):
    w.writerow(sim(hz,loss,tor[1],im,'flank',.0001,tor[0],eff,cycles=5,lift=lift,advance=adv,latency=lat,jit=err));file.flush()
   sys.exit(0)
  for c in cases:
   row=sim(*c,save=mode=='eval' and c==(1,.6,2.8,.25,'flank'))
   print(row,flush=True);w.writerow(row);file.flush()
