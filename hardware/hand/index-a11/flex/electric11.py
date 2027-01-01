"""Cold digital checks using the previous A10 M5 contacts and complete A07 references."""
from flex11 import *
import json,networkx as nx,itertools
from terminals11 import tv,fm,obj,gap,tm
from net7 import patch
import sim
import shapely as sh
from scipy.spatial.transform import Rotation
def load11():
 raw=getCu()
 for path in [A/'busCu.npz',A/'tailCu.npz',A.parent/'connectorCu.npz',W/'A10/seat/tip10.npz']:raw.update(dict(np.load(path)))
 alt=dict(np.load(D/'terminal_overlay.npz'))
 change=sum(tv(alt,k[:-2]).volume-tv(raw,k[:-2]).volume for k in alt if k.endswith('_v'))
 raw.update(alt)
 return {k[:-2]:tv(raw,k[:-2]) for k in raw if k.endswith('_v')},change
def nets():
 cu,change=load11()
 e=json.loads((A.parent/'electronics/endpoints.json').read_text())
 acf=sorted(tv(np.load(A.parent/'fixed.npz'),'X4_ACF').split(only_watertight=False),key=lambda x:x.bounds[0,2])
 assert len(acf)==15
 for i,t in enumerate(acf,1):cu['bridge_'+e['M3']['pads']['J3.'+str(i)]['net']]=t
 assert all(t.is_volume and t.body_count==1 for t in cu.values())
 objs={n:obj(fm(t))for n,t in cu.items()}
 net=lambda n:n.rsplit('_',1)[1]
 g=nx.Graph();g.add_nodes_from(cu)
 idx=list(cu)
 boxes=np.array([cu[n].bounds for n in idx])
 dd=np.max(boxes[:,None,0]-boxes[None,:,1],axis=2)
 pairs=np.argwhere(np.triu(np.maximum(dd,dd.T)<=.08,k=1))
 closest=(1e9,None,None);bad=[];joins=[]
 for i,m in pairs:
  a,b=idx[i],idx[m]
  dist=gap(objs[a],objs[b])
  if net(a)!=net(b):
   closest=min(closest,(dist,a,b))
   if dist<1e-6:bad.append([a,b,dist])
  elif dist<1e-6:
   g.add_edge(a,b);joins.append(dict(a=a,b=b,gap=dist))
 save('joins',joins)
 # Recheck actual terminal copper and all J1/J2 pad outlines against their own nets.
 pads=[]
 for r in read(A.parent/'electronics/pinout.csv'):
  n=r['board'];ref=r['ref.pin'];k=r['net'];i=int(n[1])if n!='BENCH'else -1
  if n not in ['M1','M3','M4','M5','T3','T4','T5']or ref[:2]not in ('J1','J2'):continue
  name=('X'+str(i)+'_tail'if ref[:2]=='J2'or n[0]=='T'else {'M1':'B0_palm_pad','M3':'B2_in_pad','M4':'B2_out_pad','M5':'B3_out_pad'}[n])
  f=e[n]
  u,v,w,h,ang=[float(r[key])for key in('u_mm','v_mm','w_mm','h_mm','ccw_deg')]
  R=Rotation.from_euler('z',ang,degrees=True).as_matrix()[:2,:2]
  C=np.array(f['origin'])-np.array(f['N'])*(f['t']if r['face']=='B'else 0.)
  pts=np.array([[-w,-h],[w,-h],[w,h],[-w,h]])*.5@R.T
  axis=np.argmax(abs(np.array(f['N'])))
  poly=sh.Polygon((pts+[u,v])@np.array([f['u'],f['v']])+C)
  world=(pts+[u,v])@np.array([f['u'],f['v']])+C
  poly=sh.Polygon(np.delete(world,axis,axis=1))
  assert e[n]['pads'][ref]['net']==k
  for tag,m in cu.items():
   if tag.rsplit('_',1)[0]!=name:continue
   ar=patch(m,axis,C[axis]).intersection(poly).area
   if net(tag)==k:
    assert ar>1e-6
    g.add_edge(tag,n+'-'+k);pads.append(dict(board=n,pad=ref,wire=tag,area=ar))
   elif ar>1e-8:bad.append([n,ref,tag,ar])
 save('pads',pads)
 for n in cu:
  if n.startswith('Port_'):g.add_edge(n,'W-'+net(n))
  if n.startswith('bridge_'):
   for card in ['M3','M4']:g.add_edge(n,card+'-'+net(n))
 for n in ['3V3','GND','SDA','SCL']:g.add_edge('Tap_'+n,'T2-'+n)
 cc=list(nx.connected_components(g))
 result=dict(pieces=len(cu),changed=147,tip10=8,pairs=len(cu)*(len(cu)-1)//2,fcl_pairs=len(pairs),joins=len(joins),pads=len(pads),min_pad_mm2=min(x['area'] for x in pads),nets=len(cc),nearest_mm=closest,wrong=bad,raw_mm3_change=change)
 (D/'verify.json').write_text(json.dumps(result,indent=2))
 print(result,flush=True)
 assert len(cc)==23 and len(pads)==80 and len(cu)==373 and not bad and all(sum(n.startswith('W-') for n in x)==1 for x in cc)
 save('networks',[dict(port=next(n for n in c if n.startswith('W-')),conductors=sum(n in cu for n in c),members=' '.join(sorted(c)))for c in sorted(cc,key=min)])
def evaluate():
 old=read(B/'traces.csv')
 for r in old:r['Rfactor']=float(r['Rfactor'])
 rs=read(D/'terminals.csv')
 def extra(k,n):return sum(float(x['Radd_ohm'])for x in rs if x['net']==n and int(x['k'])==k)
 def scale(case,k,n):
  r=next(x for x in sim.rot if int(x['joint'])==k and x['net']==n)
  m=next((v['Rfactor']for v in old if v['net']==n and v['part']==f'F{k}_spiral'),1.)
  a=float(r['foil_ohm'])
  return m*(1.5 if case=='thin12'else 1)+(0 if case=='A10' else extra(k,n)/a)
 power=[];drive=[];hold=[]
 for case in ('A10','fan11','thin12'):
  ss=[dict(part='F'+r['joint']+'_spiral',net=r['net'],Rfactor=scale(case,int(r['joint']),r['net'])) for r in sim.rot]
  allcases=sim.evaluate(case,ss)
  for m in ('two','twoStress','all','stress'):
   for V0 in [3.53,3.50]:
    t=[v for v in allcases if v['mode']==m and v['V']==V0]
    power.append(dict(case=case,mode=m,V=V0,tested=len(t),passed=sum(r['ok']for r in t),M5_V=min(r['M5']for r in t),T5_V=min(r['T5']for r in t),gnd_V=max(r['GND']for r in t),min_logic_V=min(r[n] for r in t for n in ['MOSI_H','SPI_floor','MISO_L','MISO_H','SDA_L','T_floor']),wire_W=max(r['wireW']for r in t)))
  for r in read(A.parent/'electronics/drive_dc.csv'):
   p=r['pair'];axis=int(r['axis']);T=float(r['T_C']);I=float(r['I_A']);rc=float(r['Rc'])
   dr=sum(float(y['foil_ohm'])*(scale(case,int(y['joint']),y['net'])-1)for y in sim.rot if y['net'] in [phase+str(axis)for phase in p])*(1+.00393*(T-20))
   h=float(r['headroom_V'])-I*dr
   drive.append(dict(case=case,axis=axis,pair=p,T=T,Rc=rc,I=I,dR=dr,added_W=I*I*dr,wire_W=float(r['wire_W'])+I*I*dr,headroom_V=h,ok=int(h>=0)))
  for axis,I in itertools.product((3,4,5),(.25,.55,1.0)):
   t=[r for r in drive if (r['case'],r['axis'],r['I'])==(case,axis,I)]
   hold.append(dict(case=case,axis=axis,I=I,tested=len(t),passed=sum(r['ok']for r in t),worst_headroom_V=min(r['headroom_V']for r in t),max_added_W=max(r['added_W']for r in t),max_wire_W=max(r['wire_W']for r in t)))
 save('power',power);save('drive',drive);save('hold',hold)
 print('3.53',[(r['case'],r['mode'],r['passed'],round(r['M5_V'],5)) for r in power if r['V']==3.53],flush=True)
if __name__=='__main__':evaluate();nets()
