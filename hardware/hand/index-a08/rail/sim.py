"""A07 calibrated static upper-bound model; no writes to source."""
from geom import *
rot=read('dynamic/resistance7.csv');fix=read('dynamic/busres.csv');tail=read('dynamic/tailres.csv')
b={(r['tag'],r['net']):float(r['total_ohms']) for r in read('electronics/board_dc.csv')}
def ohm(L,w,h=.018):return 1.72e-5*L/w/h
def route(mod,n):
 def dyn(js):return sum(float(x['all_ohm'])+float(x['foil_ohm'])*(mod.get(('F'+x['joint']+'_spiral',n),1)-1) for x in rot if x['net']==n and int(x['joint'])in js)
 def fixed(names):return sum(float(x['equiv_ohm'])*mod.get((x['part'],n),1) for x in fix if x['net']==n and x['part']in names.split())
 return np.array([b['SIG',n]+ohm(150,.08,.5)+ohm(10.52,.0675),fixed('B0_palm_pad B0_palm'),fixed('B1_elbow B1_roof B2_in B2_in_pad')+dyn([2,3])+b['M3',n],b['M4',n],fixed('B2_out B2_out_pad B3_out B3_out_pad')+dyn([4])+b['M5',n]])
def evaluate(label,stats,kCu=1.0,epsilon=.005):
 mod={(r['part'],r['net']):r['Rfactor']for r in stats}
 rs={n:route(mod,n)for n in ('GND','3V3','MOSI','MISO','SDA','SCL')}
 rows=[]
 for mode,loc in [('all',0),('allLP',0),('idle',0),('stress',0)]+[('one',i)for i in range(2,6)]+[(m,i*10+j) for m in ["two","twoStress"] for i,j in itertools.combinations(range(2,6),2)]:
  cur=.004 if mode=='allLP' else .00528 if mode in ('stress','twoStress') else .0048
  J={i:cur if mode in ('all','allLP','stress') or str(i) in str(loc) else .000001 for i in range(2,6)}
  I=sum(J.values())+.050
  io=.005 if mode in ('stress','twoStress') else .0032
  current=np.array([I,I-.0125,I-.0125-J[2],.025+J[4]+J[5],.0125+J[5]])+io
  for T,rc,V in itertools.product([20,60,85,100],[.005,.020,.050],[3.3,3.45,3.48,3.50,3.51,3.53]):
   temp=1+.00393*(T-20)
   R={n:r*temp*kCu+rc*np.array([2,1,5,1,4]) for n,r in rs.items()}
   g=R['GND']@current;v=R['3V3']@current
   vmin=V*(1-epsilon);vmax=V*(1+epsilon);v5=vmin-g-v
   mosi=max(10,R['MOSI'].sum());miso=R['MISO'].sum()
   high=3-g-4*vmax/25000*(200+mosi)-2.5
   floor=.30-g
   lo=.8-(g+.4+.001+.00045*miso)
   hi=2.4-2.3-.001-.00045*miso
   t5G=g+(J[5]+io)*((.35+b['T5','GND'])*temp*kCu+2*rc)
   t5V=v5-(J[5]+io)*((.70+b['T5','GND']+b['T5','3V3'])*temp*kCu+4*rc)
   sda=R['SDA'].sum()+(.35+b['T5','SDA'])*temp*kCu+2*rc
   i2c=.8-t5G-.4-.002*sda
   within=min(high,floor,lo,hi,i2c,.30-t5G)>=0 and v5>=3.0 and t5V>=1.65 and vmax<=min(3.6,.002*1782)
   rows.append(dict(design=label,mode=mode,target=loc,T=T,Rc=rc,V=V,Vmax=vmax,Isensor=I,IO=io,GND=g,V_drop=v,M5=v5,T5=t5V,T5G=t5G,Rmosi=R['MOSI'].sum(),Rsda=sda,MOSI_H=high,SPI_floor=floor,MISO_L=lo,MISO_H=hi,SDA_L=i2c,T_floor=.30-t5G,wireW=(R['GND']+R['3V3'])@(current**2),sourceW=vmax*(I+io),ok=int(within)))
 return rows
def main():
 data=[]
 for label,kwargs in [('A07',dict(joints=())),('F23',dict(joints=(2,3))),('F234_65',dict(w23=.065,w4=.065)),('A08',{})]:
  data+=evaluate(label,patch(**kwargs)[1])
 save('corners',data)
 q=[]
 for des,m,V in itertools.product(sorted({r['design']for r in data}),['all','allLP','one','idle','stress','two','twoStress'],[3.3,3.45,3.48,3.50,3.51,3.53]):
  t=[r for r in data if (r['design'],r['mode'],r['V'])==(des,m,V)]
  out=dict(design=des,mode=m,V=V,n=len(t),ok=sum(d['ok']for d in t))
  for n in ['M5','T5','GND','Rmosi','Rsda','MOSI_H','SPI_floor','MISO_L','MISO_H','SDA_L','T_floor','wireW','sourceW']:
   out[n]=(max if n in ['GND','Rmosi','Rsda','wireW','sourceW'] else min)(r[n]for r in t)
  q.append(out)
  if V==3.53 or des=='A08' and V==3.50:print(des,m,V,out['ok'],len(t),*[round(out[n],5)for n in ('M5','GND','Rmosi','Rsda','SDA_L','T_floor','wireW','sourceW')])
 save('summary',q)
 old=read('electronics/rail_fix.csv')
 for k in old:
  if not k['mode']in ['all','one','idle']:continue
  d=next(r for r in data if r['design']=='A07' and (r['mode'],r['target'],r['V'],r['T'],r['Rc'])==(k['mode'],int(k['addr']),float(k['nom_V']),float(k['T_C']),float(k['Rc'])))
  assert abs(d['M5']-float(k['M5_V']))<1e-7 and abs(d['GND']-float(k['gnd_V']))<1e-7
 print('reproduced',len(old))
def sensitivity():
 stats=patch()[1];table=[]
 for extra,tol in itertools.product([0,.05,.10,.15,.2],[.005,.01,.02]):
  data=evaluate("A08",stats,1+extra,tol)
  for mode,v in itertools.product(["two","twoStress","all","stress"],[3.50,3.51,3.53]):
   t=[r for r in data if r["mode"]==mode and r["V"]==v]
   table.append(dict(mode=mode,V=v,rel_rail=tol,extra_Cu_R=extra,ok=sum(r["ok"] for r in t),n=len(t),min_M5=min(r["M5"] for r in t),max_GND=max(r["GND"] for r in t),max_pull_mA=1000*v*(1+tol)/1782))
 save("sensitivity",table)
if __name__=='__main__':main();sensitivity()
