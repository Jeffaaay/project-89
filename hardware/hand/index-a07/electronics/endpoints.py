from pathlib import Path
import math, json, numpy as np
D=Path(__file__).resolve().parent
P=np.array
S2=['SCLK','GND','3V3','MISO','CS3','CS4','CS5','MOSI','SDA','SCL']
cols=['3V3','GND','SDA','SCL']
def phases(i): return [n+str(i) for n in 'UVW']
def sig(i): return [n for n in S2 if n[:2]!='CS' or int(n[2])>=i]
def mph(i):return [n for j in range(i,6) for n in phases(j)]
def vround(k):return P(k).round(6).tolist()
def specs():
 r2=math.sqrt(.5)
 b={}
 def make(tag,group,org,u,v,r,t,hole=0.):
  N=np.cross(u,v)
  b[tag]=dict(group=group,origin=org,u=u,v=v,N=vround(N),outer_r=r,hole_r=hole,t=t,parts={},pads={})
 make('M1',0,[-53.48,0.,-1.2],[0,0,1],[0,-1,0],6.05,.40)
 make('M3',2,[18.55,0.,0.],[0,-1,0],[0,0,1],5.75,.20)
 make('M4',2,[19.05,0.,0.],[0,0,-1],[0,1,0],5.75,.20)
 make('M5',3,[49.07,0.,0.],[0,1,0],[0,0,1],2.45,.40)
 make('T2',0,[-14.5,-.74,-1.2],[0,0,-1],[1,0,0],2.3,.32,1.22)
 make('T3',2,[0.,0.,-2.99],[1,0,0],[0,1,0],2.3,.32,1.22)
 for i in [4,5]:make('T'+str(i),i-2,[37.6 if i==4 else 67.1,-2.99,0.],[-1,0,0],[0,0,1],2.3,.32,1.22)
 for tag,m in b.items():
  i=int(tag[1]);M=P([m['u'],m['v'],m['N']]).T
  def w(x,y,z):return vround(P(m['origin'])+M@P([x,y,z]))
  def part(ref,l,x,y,a,d,h):
   c=h/2 if l=='F' else -m['t']-h/2
   m['parts'][ref]=dict(face=l,xy=[x,y],center=w(x,y,c),dims=vround(abs(M)@P([a,d,h])),uvsize=[a,d,h])
  def row(ref,l,names,x,y,p,a,d,ang=0,st=1):
   rad=math.radians(ang)
   for j,net in enumerate(names,st):
    idx=(j-st-(len(names)-1)/2)*p
    X=x+idx*math.cos(rad); Y=y+idx*math.sin(rad)
    m['pads'][ref+'.'+str(j)]=dict(net=net,face=l,xy=vround([X,Y]),xyz=w(X,Y,0 if l=='F' else -m['t']),wh=[a,d],deg=ang)
  if tag[0]=='T':
   part('U1','F',0,1.735,1.32,.83,.50)
   part('C1','F',-1.67,.605,.35,.68,.38)
   row('J1','F',cols,0,-1.78,.24,.14,.42)
   m['addr']=hex(0x32+i);m['strap']=['GND','3V3','SDA','SCL'][i-2]
  else:
   part('U1','F',0,0,2,2,.58 if i!=1 else .60)
   if i!=5:part('C1','F',-.415,1.8,.68,.35,.38)
   else:part('C1','B',-.415,.35,.68,.35,.38)
   if i==1:
    row('J1','F',['SCLK','GND','3V3','MISO','CS1','MOSI'],.6,4.95,.18,.11,.42)
   if i in (3,4):
    o=3 if i==3 else 5
    row('J1','F',sig(o),-.6,3.46,.25,.14,.38)
    row('J1','F',mph(o),-.6,4.02,.25,.14,.38,st=len(sig(o))+1)
    row('J2','F',phases(i)+cols,0,-4.03,.30,.18,.50)
    names=mph(4)+sig(4)
    if i==3: row('J3','B',names,4.65,0,.26,.16,.47,90)
    else: row('J3','B',names,0,-4.65,.26,.16,.47,180)
   if i==5:
    row('J1','B',sig(i),.934,.934,.21,.12,.31,135)
    row('J1','B',mph(i),1.312,1.312,.31,.18,.34,135,st=9)
    row('J2','B',phases(i)+cols,-1.66,0,.25,.14,.42,90)
 return b
if __name__=='__main__':
 b=specs()
 q,r=b['M3']['pads'],b['M4']['pads']
 for k,v in q.items():
  if k.startswith('J3'):
   assert v['net']==r[k]['net'] and v['xyz'][1:]==r[k]['xyz'][1:]
 (D/'endpoints.json').write_text(json.dumps(b,indent=1))
 for tag,m in b.items():
  print(tag,{n:r['center'] for n,r in m['parts'].items()})
  for ref in ['J1','J2','J3']:
   a=[p for n,p in m['pads'].items() if n.startswith(ref)]
   if a: print(ref,len(a),a[0]['xyz'],a[-1]['xyz'])
