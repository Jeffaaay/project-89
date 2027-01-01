"""Source-derived candidate calibration and read-only reconstruction of ONE 4 ms demonstration."""
import csv,sys,os,json,hashlib,ctypes as C
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
W=P.parents[1]; A=W/'A09'; E=W/'A07/electronics'; R=W/'A08/rail'
sys.path[:0]=[str(E),str(W/'A05/mag'),str(A)]
def rows(path):
 with path.open(encoding='utf8') as f:return list(csv.DictReader(f))
def write(name,g):
 with (P/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
  wr=csv.DictWriter(f,list(g[0]));wr.writeheader();wr.writerows(g)
def derive():
 pin=rows(E/'pinout.csv');nets={(v['board'],v['ref.pin']):v['net']for v in pin}
 wrist=rows(E/'wrist23.csv')
 ends=json.loads((E/'endpoints.json').read_text())
 assert len(wrist)==23
 for x in wrist:assert nets['BENCH',x['BENCH_pad']]==x['bench_net']
 ext=[r for r in pin if r['board']=='BENCH'and (r['ref.pin'].startswith('E_J4.') or r['ref.pin'][0]=='A'and r['ref.pin'][3:5]in ('J3','J4'))]
 assert len(ext)==87
 write('host_pads',[dict(pad=r['ref.pin'],net=r['net'],connected_to_host='UNCONNECTED')for r in ext])
 c=[]
 for i,j in enumerate((1,3,4,5)):
  m='M'+str(j);t='T'+str(2+i);cs='CS'+str(j)
  assert nets[m,'U1.7']==cs and nets['BENCH','E_J4.'+str(5+i)]=='E_'+cs
  assert [nets['BENCH',f'A{j}_J3.{a}']for a in range(1,10)]==[f'A{j}_'+x for x in 'SOA SOB SOC GND 3V3 nCS CLK SDI SDO'.split()]
  assert [nets['BENCH',f'A{j}_J4.{a}']for a in range(1,11)]==[f'A{j}_'+x for x in 'OFF nFAULT nSLEEP GND HA LA HB LB HC LC'.split()]
  assert [nets[t,'U1.C1'],nets[t,'U1.C2']]==['SDA','SCL']
  strap=nets[t,'U1.A2']
  assert strap==['GND','3V3','SDA','SCL'][i]
  assert ends[t]['group']==[0,2,2,3][i]
  motor=ends[m]['N'][0] # CW top view, CAD rotor uses a negative ratio around +X
  out=ends[t]['N'][2 if i==1 else 1]*(-1 if i==1 else 1)
  cs_wrist=next(int(r['pin'])for r in wrist if r['wrist_alias']==cs)
  assert [cs_wrist,motor,out]==[[20,1,-1],[14,-1,-1],[15,1,1],[16,1,1]][i]
  c.append(dict(axis=i,station=j,mechanism=['MCP','abduction','PIP','DIP'][i],ratio=104 if not i else 52,ma=m,cs=cs,ma_header=f'E_J4.{5+i}',ma_wrist=cs_wrist,ma_sign=motor,joint=t,addr_strap=strap,addr7=hex(0x34+i),field_sign=out,phase_wrist='/'.join(r['pin']for r in wrist if r['wrist_alias']in [a+str(j)for a in 'UVW']),drive=f'A{j}_J2',adc=f'A{j}_J3.1-3',fault=f'A{j}_J4.2'))
 write('association',c)
 slots=[r for r in rows(R/'transactions.csv')if r['kind']=='pairs']
 assert [r['target']for r in slots]==['T2','T3','T4','T5']*2
 tr=[round(float(x['start_us'])*10)for x in slots[:4]]
 end=[round(float(x['end_us'])*10)for x in slots[4:]]
 assert tr==[0,1225,5000,6225] and end==[10025,12600,15175,17750]
 assert [(r['task'],float(r['end_us'])-float(r['start_us']))for r in slots]==[('trigger_98h',122.5)]*4+[('XYZ_Status_12h',257.5)]*4
 # generated law contains the original numerical servo only; no plant interfaces
 src=(A/'key/engine.c').read_text()
 law=src[src.index('static double sat'):src.index('__declspec(dllexport)')]
 assert (A/'key/law.c').read_text().strip() in law
 p=np.fromstring((A/'alt.csv').read_text(),sep=',')
 assert len(p)==18 and p[13]==.006
 p[13]=.004
 (P/'frozen.inc').write_text('/* Generated from A09 engine.c and alt.csv. Only advance changed. */\n'+law+'\nstatic const double params[18]={'+','.join(map(str,p))+'};\n',encoding='ascii')
 return p
def calibration():
 from scipy.interpolate import RectBivariateSpline
 import t2mag as tm,detail
 sol,_=tm.solver();r,z,u=sol(h=.025,ring=1,shaft=1,bearing=1,frame=1)
 T2=tm.matrix(RectBivariateSpline(r,z,u),1,1,1,1,0,0,0)
 r,z,u=detail.solve(shaft=1,bearing=1,ring=1,h=.025)
 m=RectBivariateSpline(r,z,u)
 T3=np.array([detail.channel(r,z,m,[.338+(.10 if i==0 else 0.),1.742+(.099 if i==1 else 0.)],2.74,i)for i in range(3)])
 field=np.array([T2,T3,T3,T3])
 measured=[];fit=[];notes=[]
 for i,(B,pole,(lo,hi))in enumerate(zip(field,[-1,-1,1,1],[(-50,70),(-30,30),(-25,125),(-30,70)])):
  # Fixture angles exclude the known shell extremes. A synthetic centered magnet zero is used.
  theta=np.linspace(lo,hi,7)*pole*np.pi/180
  u=np.array([np.cos(theta),np.sin(theta),np.ones(7)])
  q=lambda x:np.rint(x*4096/240)*240/4096
  data=q(B@u[:2])
  F=data@np.linalg.pinv(u); fit.append(F)
  for j,a in enumerate(theta):
   measured.append(dict(channel='T'+str(i+2),q_deg=np.degrees(a)*pole,X_mT=data[0,j],Y_mT=data[1,j],Z_mT=data[2,j]))
  test=np.linspace(lo+.05,hi-.05,900)*pole*np.pi/180
  raw=q(B@np.array([np.cos(test),np.sin(test)]))
  v=np.linalg.pinv(F[:,:2])@(raw-F[:,2,None])
  err=abs(np.degrees(np.angle((v[0]+1j*v[1])*np.exp(-1j*test))))
  notes.append(dict(joint=i+2,field_limit_mT=np.linalg.norm(B,axis=1).max(),sigma_min_mT=np.linalg.svd(B,compute_uv=False)[-1],samples=len(test),peak_angle_error_deg=err.max()))
 write('calibration',measured);write('field_limits',notes)
 fmt=lambda x:'{'+','.join(f'{v:.17g}'for v in x)+'}'
 fmt2=lambda x:'{'+','.join(fmt(v) for v in x)+'}'
 fmt3=lambda x:'{'+','.join(fmt2(v) for v in x)+'}'
 (P/'cal.inc').write_text('/* Synthetic fixture fit, not a measurement. */\nstatic const double model[4][3][3]='+fmt3(fit)+';\nstatic const double inverse[4][2][3]='+fmt3([np.linalg.pinv(m[:,:2])for m in fit])+';\n',encoding='ascii')
 np.save(P/'nominal.npy',field)
 print('field',notes)
def demo(pars):
 import phase9 as sim
 sim.init()
 orig=sim.k.go;buf=[]
 def hook(*x):
  orig(*x)
  buf.append(np.ctypeslib.as_array(C.cast(x[6],C.POINTER(C.c_double)),shape=(370000,21)).copy())
 sim.k.go=hook
 try:
  result=sim.run((-.16,60,.65,1,.80,.0000025,pars,None))
 finally:sim.k.go=orig;os.chdir(P)
 assert len(buf)==1
 z=buf[0];z=np.vstack([np.r_[-.3,np.zeros(20)],z])
 write('demo_summary',[dict(zip(sim.k.head[:6]+['gap_label']+sim.k.head[7:],result[:6]+['CAD96']+result[7:]))])
 assert np.allclose(np.diff(z[:,0]),.0000025) and np.max(abs(z[:,7:11]))<=.25
 cols=(A/'key/phasealt.csv').read_text().splitlines()[0]
 np.savetxt('demo.csv',z[::40,:18],delimiter=',',header=cols,comments='',fmt='%.12g')
 print('one fixed demonstration',result[:19]);return z
if __name__=='__main__':
 p=derive();calibration();demo(p)
