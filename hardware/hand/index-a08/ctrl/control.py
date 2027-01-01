from cases import *
import ctypes as ct, numpy as np, subprocess as sp
from functools import lru_cache
def build():
 import mujoco as mj
 lib=Path(mj.__file__).parent
 sp.run(['gcc','-shared','-O3','-I',lib/'include',D/'press.c',lib/'mujoco.dll','-o',D/'press.dll'],check=True)
def init8():
 global s,go
 import strike as s
 init()
 os.chdir(D)
 go=ct.CDLL(str(D/'press.dll')).launch
 go.argtypes=[ct.c_void_p]*7+[ct.c_int]*4+[ct.c_double]*2+[ct.c_int]*2
 go.restype=None
@lru_cache(None)
def model(m,g,dt,v,hull):
 import inertia7 as i
 old=s.sim
 try:
  s.sim=lambda *a,**k:[]
  os.chdir(A);i.worker((1,0,20,.65,g,0,v,m))
  base,xml=s.model(dt,g,v)
  if not hull:return base
  import xml.etree.ElementTree as ET
  tree=ET.fromstring(xml)
  asset=ET.SubElement(tree,"asset")
  for bdy in list(tree.iter('body'))[:5]:
   geo=bdy.find('geom')
   if geo is not None:geo.set('contype','0');geo.set('conaffinity','0')
   name=bdy.get('name')
   ET.SubElement(asset,'mesh',name=name,file=str(s.base/'meshes'/'left'/(name+'.STL')))
   ET.SubElement(bdy,'geom',type='mesh',mesh=name,contype='2',conaffinity='1',density='0',condim='1',solref='.0009 1',solimp='.94 .99 .0001')
  test=s.mj.MjModel.from_xml_string(ET.tostring(tree,encoding='unicode'))
  assert np.allclose(test.body_mass,base.body_mass) and np.allclose(test.body_inertia,base.body_inertia)
  return test
 finally:s.sim=old;os.chdir(D)
@lru_cache(None)
def rs(t):
 os.chdir(A)
 try:return s.Rval(t)
 finally:os.chdir(D)
header='case Hz jit temp efficiency gap_deg latency key_N mass_factor dt count hold_pass min_mm max_mm return_mm bottom_ms peak_contact_N rms1 rms3 rms4 rms5 Wmean peak_relative_deg Imax u1 u2 u3 u4 u5 u6 u7 u8 u9 u10 u11 u12 u13 shift_s hull nonpad_N penetration_mm pre_mm pre_N dip_lo dip_hi'.split()
def run(job):
 tag,(hz,b,t,e,g,l,v,m,dt,cy),p,*output=job
 hull=len(p)>=14 and p[13]
 phase=p[14] if len(p)>14 else 0.;p=list(p[:13])
 if len(p)==11:p.extend([.043,0])
 assert len(p)==13;p.append(phase)
 mdl=model(m,g,dt,v,hull);d=s.mj.MjData(mdl); s.mj.mj_forward(mdl,d)
 h=round(.001/dt); N=round(1/(hz*dt)); n0=int(.09/dt)
 z=np.empty((N*cy+n0,18)); R=rs(t);rate=s.ratio*s.kt*e; emf=s.ratio*s.kE;p=np.array(p,float)
 go(mdl._address,d._address,*[a.ctypes.data for a in (R,rate,emf,p,z)],h,n0,N,cy,hz,np.radians(b),l,int(tag.startswith('pair_')))
 assert np.isfinite(z).all() and abs(d.time-dt*len(z))<1e-5
 if output: np.savetxt(D/output[0],z,delimiter=',',fmt='%.9g',header='t_s,mm,force_N,mcp_rad,abd_rad,pip_rad,dip_rad,I1_A,I3_A,I4_A,I5_A,r1_rad,r3_rad,r4_rad,r5_rad,key_mps,nonpad_N,penetration_mm',comments='')
 rr=z[n0:].reshape(cy,N,18);keys=rr[:,:,1]
 peak=keys.max(1);ret=keys[:,int(.94*N):].max(1);ms=(keys>=9.70).sum(1)*dt*1000
 valid=(peak>=9.70)&(peak<=10.5)&(ret<=.5)&(ms>=5)
 rms=np.sqrt(np.mean(z[n0:,7:11]**2,axis=0))
 return [tag,hz,b,t,e,g,l,v,m,dt,cy,int(sum(valid)),*np.round([min(peak),max(peak),max(ret),min(ms),rr[:,:,2].max(),*rms,rms**2@R,np.degrees(abs(rr[:,:,3:7]-rr[:,:,11:15]).max()),abs(rr[:,:,7:11]).max()],6),*p,int(hull),*np.round([max(z[:,16]),max(z[:,17]),max(z[:n0,1]),max(z[:n0,2]),np.degrees(min(z[:,6])),np.degrees(max(z[:,6]))],6)]
P=(.153,.075,-.04,.35,.14,.32,22,.16,.08,-.026,-.025)
if __name__=='__main__':
 if sys.argv[1]=='probe':
  init8()
  for h in [8,4,1]:
   for e in [.63,.8]:
    print(dict(zip(header,run(('probe',(h,-.2,60,e,2.8,1,.6,1.,.0001,3),P,f'p{h}_{e}.csv')))))
