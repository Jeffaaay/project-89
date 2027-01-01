from board import *
from export import tags
import csv,math,itertools,hashlib
DY=D.parent/'dynamic'
def read(p):
 with open(p,encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def save(f,rows):
 with open(D/(f+'.csv'),'w',newline='')as t:
  w=csv.DictWriter(t,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
beta=.00393
rho=1.72e-5
temp=lambda x:1+beta*(x-20)
ohm=lambda L,w,h=.018:rho*L/(w*h)
def readboards():
 rows=[];table={}
 for tag in [*tags[:-1],'CELL','SIG']:
  b=Board.load(tag);th=.035 if tag in ['CELL','SIG'] else .018
  for n in sorted(set(p['n'] for p in b.pads.values())):
   seg=[p for p in b.tracks if p['n']==n]
   if not seg:continue
   via=sum(p['n']==n for p in b.vias)
   L=sum(math.dist(p['a'],p['b']) for p in seg)
   Cu=sum(ohm(math.dist(p['a'],p['b']),p['w'],th)for p in seg)
   holes=via*ohm(b.t,math.pi*b.drill,.012 if tag not in ['CELL','SIG'] else .018)
   rows.append(dict(tag=tag,net=n,track_mm=L,thickness_mm=th,track_ohms=Cu,holes=via,hole_ohms=holes,total_ohms=Cu+holes))
   table[tag,n]=Cu+holes
 save('board_dc',rows);return table
def total(rows,k,pred):
 return sum(float(x[k]) for x in rows if pred(x))
rot=read(DY/'resistance7.csv');fix=read(DY/'busres.csv');tail=read(DY/'tailres.csv')
def branch(i,n):return total(tail,'ohm',lambda p:p['part']=='X'+str(i)+'_tail' and p['net']==n)
def dyn(n,ls):return total(rot,'all_ohm',lambda p:p['net']==n and int(p['joint']) in ls)
def fixed(n,ex):return total(fix,'equiv_ohm',lambda p:p['net']==n and p['part'] in ex)
def both(f):return f('3V3')+f('GND')
wrist=['B0_palm_pad','B0_palm']
neck=['B1_elbow','B1_roof','B2_in','B2_in_pad']
mid=['B2_out','B2_out_pad','B3_out','B3_out_pad']
unit=[1,3,4,5]
def shaft(i,st,bd):
 n=st+str(i)
 L=ohm(10.52,.08) if i!=1 else 0
 h=ohm(150,.080,.5)
 term=ohm(14,.15) if i==1 else branch(i,n)
 names=[]if i==1 else ['M3']+(['M4'] if i>=4 else [])+(['M5']if i==5 else [])
 brd=sum(bd[t,n]for t in names)
 cable=fixed(n,wrist+neck+(mid if i==5 else []))
 roll=dyn(n,[2,3,4]if i==5 else [2,3])
 N={1:3,3:9,4:10,5:14}[i]
 x=dict(axis=i,phase=n,bench=bd['CELL',st],bench_wire=h,post=L,fixed=cable,dynamic=roll,card=brd,branch=term)
 R=sum(v for k,v in x.items()if k not in ['axis','phase'])
 x.update(Cu20_ohm=R,taps=N)
 return x
def stress(bd):
 leads=[shaft(i,j,bd)for i in unit for j in 'UVW']
 save('phase_dc',leads)
 rows=[]
 for T,ac,I,i,pair in itertools.product([20,60,100],[.005,.020,.050],[.15,.25,.35,.55,1.,1.65],unit,['UV','VW','WU']):
  pairleads=[p for p in leads if p['axis']==i and p['phase'][0] in pair]
  inside=temp(T)*sum(p['Cu20_ohm']-p['bench']-p['bench_wire']for p in pairleads)
  outside=temp(T)*(sum(p['bench']+p['bench_wire']for p in pairleads)+bd['CELL','VM']+bd['CELL','GND'])
  winding=(2.97 if i==1 else 1.75)*temp(T)
  contacts=ac*sum(p['taps']for p in pairleads)
  bridge=(.095 if i==1 else .105)if T==20 else .190
  supply=12 if i==1 else 6
  R=winding+inside+outside+contacts+bridge
  room=supply-I*R
  rpmref=(17500 if i==1 else 19000)
  Eref=supply-.55*(2.97 if i==1 else 1.75)
  x=dict(axis=i,pair=pair,T_C=T,Rc=ac,I_A=I,Vm=supply,Rtotal=R,Harness_ohm=inside+outside+contacts,Rlead_hand=inside,Rlead_bench=outside,contact_ohm=contacts,
   wire_V=I*(inside+outside+contacts),headroom_V=room,can_hold_at_0rpm=int(room>=0),dc_stall_A=supply/R,rpm_proxy=rpmref*max(room,0)/Eref,
   cu_inside_W=I**2*inside,cu_bench_W=I**2*outside,contact_W=I**2*contacts,winding_W=I**2*winding,fets_W=I**2*bridge,wire_W=I**2*(inside+outside+contacts),
   hand_heat_bound_W=I**2*(inside+contacts+winding),Rthermal_for_30K_KperW=30/(I**2*(inside+contacts+winding)))
  rows.append(x)
 save('drive_dc',rows)
 full=[]
 for T,ac,I in itertools.product([20,60,100],[.005,.020,.050],[.15,.25,.35,.55,1.,1.65]):
  q=[max((r for r in rows if r['T_C']==T and r['I_A']==I and r['Rc']==ac and r['axis']==i),key=lambda v:v['Rtotal'])for i in unit]
  u=dict(T_C=T,Rc=ac,I_A=I,passed=sum(x['can_hold_at_0rpm']for x in q),min_head_V=min(x['headroom_V']for x in q))
  for k in ['wire_W','cu_inside_W','contact_W','winding_W','fets_W','hand_heat_bound_W']:u[k]=sum(x[k]for x in q)
  u['Rth_hand_KperW']=30/(u['hand_heat_bound_W']+3.3*.0692)
  full.append(u)
 save('finger_dc',full)
 print('worst-pair @20C Rc=.020')
 for i in unit:
  print(i,*[(I,r['pair'],round(r['wire_V'],3),round(r['wire_W'],3),round(r['headroom_V'],3),round(r['rpm_proxy'])) for I in [.25,.55,1.65]for r in [max((v for v in rows if v['T_C']==20 and v['Rc']==.02 and v['I_A']==I and v['axis']==i),key=lambda v:v['Rtotal'])]])
 print('tested',len(rows),'fail at stall',sum(r['headroom_V']<0 for r in rows))
def rails(b):
 rows=[]
 for Vs,T,ac,load in itertools.product([3.2,3.3,3.4,3.465,3.5,3.535],[20,60,100],[.005,.020,.050],['typ','max']):
  m,t=(.011,.003)if load=='typ' else(.0125,.0048)
  pair=m+t
  def rail(n,r):return r*temp(T)+n*2*ac
  def card(tag):return both(lambda n:b[tag,n])
  all0=rail(2,card('SIG')+2*ohm(150,.08,.5)+2*ohm(10.52,.0675))
  root=rail(1,both(lambda n:fixed(n,wrist)))
  p1=rail(1,card('M1')+2*ohm(4,.051))
  p2=rail(2,card('T2')+2*ohm(24,.1))
  p3=rail(5,both(lambda n:fixed(n,neck)+dyn(n,[2,3]))+card('M3'))
  p4=rail(1,card('M4'))
  p5=rail(4,both(lambda n:fixed(n,mid)+dyn(n,[4]))+card('M5'))
  p0=Vs-4*pair*all0;pa=p0-(3*pair+t)*root
  r1=p0-m*p1;r2=pa-t*p2;r3=pa-3*pair*p3;r4=r3-2*pair*p4;r5=r4-pair*p5
  ps=[r3,r4,r5]
  tx=[x-t*rail(2,card('T'+str(i))+both(lambda n:branch(i,n)))for i,x in zip([3,4,5],ps)]
  vmax=3.6
  voltages=[r1,r2,*ps,*tx]
  rows.append(dict(bench_V=Vs,T_C=T,Rc=ac,load=load,I_A=4*pair,M1_V=r1,T2_V=r2,M3_V=r3,M4_V=r4,M5_V=r5,T3_V=tx[0],T4_V=tx[1],T5_V=tx[2],margin_M5=r5-3,passed=int(r5>=3. and max(voltages)<=vmax and min(tx)>=1.65)))
 save('logic_dc',rows)
 for v in [3.2,3.3,3.4,3.465,3.5,3.535]:
  rr=[p for p in rows if p['bench_V']==v]
  print('rail',v,sum(p['passed']for p in rr),'/',len(rr),min(p['M5_V'] for p in rr),[p['M5_V']for p in rr if p['T_C']==20 and p['Rc']==.02])
def thermal():
 out=[]
 for w,I in itertools.product([.044,.08,.0875,.10,.15,.30,.35],[.15,.25,.35,.55,1.,1.65]):
  area=w*.018
  slope=I**2*rho/(area**2*8.96e-6*385.)
  t=math.log(1+30*beta)/(slope*beta)
  out.append(dict(w=w,A_mm2=area,I_A=I,rise_initial_K_s=slope,adiabatic_30K_ms=t*1e3))
 save('pulse_bound',out)
if __name__=='__main__':
 b=readboards();stress(b);rails(b);thermal()
