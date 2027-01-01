from sim import *
import math
def schedule(kind,f,gap,wait,crc):
 # Standard read trigger R18h, then 12h..18h in a separate transaction.
 A=(36+9*crc)*1000/f+gap;B=(90+9*crc)*1000/f+gap
 if kind=='concurrent':
  starts=[A*i for i in range(4)]
  reads=[4*A+wait+B*i for i in range(4)]
 elif kind=='pairs':
  step=max(500.,A+wait+10.,2*A)
  starts=[0,A,step,step+A]
  # select the next reader only after its individual wait
  reads=[]
  for s in starts:
   reads.append(max(s+A+wait,reads[-1]+B if reads else starts[-1]+A))
  assert all(x+A+wait<=y for x,y in zip(starts,starts[2:]))
 elif kind=='one':
  step=max(A+B,400.)
  starts=[i*step for i in range(4)]
  reads=[starts[i+1]+A for i in range(3)]
  reads.append(max(starts[3]+A+wait,reads[-1]+B))
 elif kind=='continuous':
  starts=[];reads=[i*B for i in range(4)]
 elif kind=='serial':
  starts=[(A+wait+B)*i for i in range(4)];reads=[s+A+wait for s in starts]
 events=[]
 for what,times,duration in [('trigger_98h',starts,A),('XYZ_Status_12h',reads,B)]:
  for i,s in enumerate(times):events.append(dict(kind=kind,task=what,target=f'T{i+2}',start_us=s,end_us=s+duration))
 events.sort(key=lambda x:x['start_us'])
 assert all(a['end_us']<=b['start_us']+1e-6 for a,b in zip(events,events[1:]))
 if starts:assert min(r-s-A for r,s in zip(reads,starts))>=wait-1e-6
 skew=max(starts)-min(starts) if starts else None
 end=reads[-1]+B
 spi=2*4*(16/2+.3)
 slack=2000-end-spi
 return dict(mode=kind,kHz=f,overhead_us=gap,wait_us=wait,crc=crc,I2C_end_us=end,SPI_us=spi,slack_us=slack,trigger_skew_us=skew,ok=int(slack>=0)),events
def feedback():
 sweep=[];selected=[]
 for mode,f,g,w,c in itertools.product(['concurrent','pairs','one','serial','continuous'],[300,350,375,400],[5,10,20,30],[250,300,400],[0,1]):
  p,events=schedule(mode,f,g,w,c)
  if (f,g,w,c)==(400,10,300,1):selected.extend(events);print(p)
  sweep.append(p)
 save('timing',sweep);save('transactions',selected)
def caps():
 # screening area estimate, eps_r=3.4; thin inter-plane gap 12 um assumed even on tails
 changed=dict(np.load(D/'overlay.npz'))
 out=[]
 for n in ['SDA','SCL','MOSI','MISO','SCLK']:
  for label in ['A07','A08']:
   area=0.
   for src in ['dynamic/copper','dynamic/busCu','dynamic/tailCu','connectorCu']:
    d=np.load(A/(src+'.npz'))
    for k in d.files:
     if k.endswith('_'+n+'_v'):
      v=changed[k] if label=='A08' and k in changed else d[k]
      area+=abs(tm.Trimesh(v,d[k[:-2]+'_f'],process=False).volume)/.018
   pp=8.854e-3*3.4*area/.012
   i2c=n in ('SDA','SCL')
   for scale,ext in itertools.product([1.,1.5,2.0],[25,50,75]):
    # lumped ext = cable, PCB, ACF, controller, connectors & MA pins. TMAG pin C separately.
    C=pp*scale+ext+(5*7.5 if i2c else 10 if n=='MOSI' else 0)
    R=1818+10 if i2c else 200*1.01+10+30 if n=='MOSI' else 33*1.01+10+30
    rise=.8473*R*C*1e-3
    # SPI MOSI 3.00 V source; four weak pulls; local required > 2.5 + 0.232 V.
    vinf=3.00-3.548*4/25000*(202+10)
    time=-R*C*1e-3*math.log(1-2.732/vinf) if n=='MOSI' else None
    within=int(rise<=300 and rise>=20) if i2c else int(time<=250-15) if time else None
    out.append(dict(design=label,net=n,area_mm2=area,parallel_plate_pF=pp,multiplier=scale,external_pF=ext,total_pF=C,rise_ns=rise,MOSI_to_high_ns=time,screen=within))
 save('capacitance',out)
 for n in ['SDA','SCL','MOSI']:
  q=[r for r in out if r['net']==n and r['design']=='A08']
  print(n,q[4],sum(r['screen'] for r in q))
def heat():
 out=[]
 for q in read('electronics/finger_dc.csv'):
  if float(q['I_A'])not in (.25,.55):continue
  for label,duty,amps in [('trigger',.15,.0048),('continuous',1,.0048),('continuous_lp',1,.004)]:
   rail=3.53*1.005*(.05+.0032+4*(amps*duty+(1-duty)*1e-6))
   heating=float(q['hand_heat_bound_W'])+rail
   out.append(dict(mode=label,T=q['T_C'],Rc=q['Rc'],A=q['I_A'],n_hold=q['passed'],wireW=q['wire_W'],windingW=q['winding_W'],bridgeW=q['fets_W'],sensorW=rail,handW=heating,Rth30=30/heating,elec0rpmW=rail+sum(float(q[k])for k in ['wire_W','winding_W','fets_W'])))
   if q['T_C']=='20' and q['Rc']=='0.02':print(out[-1])
 save('heat',out)
if __name__=='__main__': feedback();caps();heat()
