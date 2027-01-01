from dc import *
def test(b):
 rows=[]
 for mode in ['all','one','idle']:
  for loc,T,ac,Vdom in itertools.product(([2,3,4,5]if mode=='one'else [0]),[20,60,85,100],[.005,.020,.050],[3.30,3.48,3.50,3.53]):
   vmin=Vdom*(1-.005)
   vmax=Vdom*(1+.005)
   J={i:(.0048 if mode=='all' or i==loc else .000001)for i in [2,3,4,5]}
   A={i:.0125+J[i]for i in [3,4,5]}
   I=sum(A.values())+.0125+J[2]
   def supply(n):
    def link(r,k):return r*temp(T)+k*ac
    io=.0032 if n=='GND' else .0032
    R0=link(b['SIG',n]+ohm(150,.08,.5)+ohm(10.52,.0675),2)
    R1=link(fixed(n,wrist),1)
    R2=link(fixed(n,neck)+dyn(n,[2,3])+b['M3',n],5)
    R3=link(b['M4',n],1)
    R4=link(fixed(n,mid)+dyn(n,[4])+b['M5',n],4)
    return sum(a*c for a,c in zip([R0,R1,R2,R3,R4],[I+io,I-.0125+io,sum(A.values())+io,A[4]+A[5]+io,A[5]+io]))
   g=supply('GND');drop=supply('3V3')
   v5=vmin-g-drop
   sig=10
   high=3.00-g-4*vmax/25000*(200+sig)-2.50
   low=.30-g
   outL=.8-(g+.4+.001)
   outH=2.40-2.30-.001
   i2c=(vmax/(1800*.99))<.002
   ok=min(high,low,outL,outH)>0 and v5>=3.0 and vmax<=3.6 and i2c
   rows.append(dict(mode=mode,addr=loc,T_C=T,Rc=ac,nom_V=Vdom,min_V=vmin,max_V=vmax,I_sensors_A=I,gnd_V=g,drop_V=drop,M5_V=v5,miso_high_margin=outH,miso_low_margin=outL,mosi_high_margin=high,input_floor_margin=low,ok=int(ok)))
 save('rail_fix',rows)
 for mode in ['all','one','idle']:
  for v in [3.3,3.48,3.5,3.53]:
   q=[r for r in rows if r['mode']==mode and r['nom_V']==v]
   print(mode,v,sum(r['ok']for r in q),'/',len(q),'minM5',round(min(r['M5_V']for r in q),4),'max ground',round(max(r['gnd_V']for r in q),4),'min high',round(min(r['mosi_high_margin']for r in q),4))
 print('detail')
 for r in rows:
  if r['nom_V']==3.5 and r['mode']=='one' and r['addr']==5: print(*[round(r[k],4) for k in ['T_C','Rc','M5_V','gnd_V','mosi_high_margin','input_floor_margin','ok']])
if __name__=='__main__':test(readboards())
