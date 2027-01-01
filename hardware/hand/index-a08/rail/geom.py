"""Neutral-pose copper replacement for the A07 flex. Units mm; centered equal mass."""
from pathlib import Path
import csv, json, itertools
import numpy as np
import trimesh as tm
D=Path(__file__).resolve().parent
A=D.parents[1]/'A07'
def read(p):
 with (A/p).open(encoding='utf-8-sig') as f: return list(csv.DictReader(f))
def save(k,rows):
 with (D/(k+'.csv')).open('w',newline='',encoding='utf-8')as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def patch(joints=(2,3,4),w23=.055,w4=.065,runout=3.0,hold=.6):
 d=np.load(A/'dynamic/copper.npz'); out={};stats=[]
 for j in joints:
  part=f'F{j}_spiral_'
  names=[k[:-2]for k in d.files if k.startswith(part) and k.endswith('_v') and k[len(part):-2] in 'SCLK GND 3V3 MISO CS3 CS4 CS5 MOSI SDA SCL'.split()]
  a=2 if j==3 else 1
  names.sort(key=lambda k:d[k+'_v'][0,a])
  w,g,s=(.085,.05,w23) if j!=4 else (.110,.06,w4)
  rail=(w*len(names)-(len(names)-2)*s)/2
  pos=d[names[0]+'_v'][0,a]
  left=pos
  for n in names:
   net=n[len(part):]
   wt=rail if net in ['GND','3V3'] else s
   p=d[n+'_v'].reshape(-1,4,3); f=d[n+'_f']
   assert np.allclose(p[:,1,a]-p[:,0,a],w)
   c=p.mean(1);ds=np.linalg.norm(np.diff(c,axis=0),axis=1);l=np.r_[0,ds.cumsum()]
   k=np.clip((np.minimum(l,l[-1]-l)-hold)/runout,0,1)
   low=pos-p[0,0,a];high=low+wt-w
   q=p.copy();q[:,:,a]+=k[:,None]*np.array([low,high,high,low])
   assert np.array_equal(q[[0,-1]],p[[0,-1]])
   wv=q[:,1,a]-q[:,0,a]; dnew=np.linalg.norm(np.diff(q.mean(1),axis=0),axis=1)
   # width taper integrated on each segment
   w1,w2=wv[:-1],wv[1:];dw=w2-w1
   inv=np.divide(np.log(w2/w1),dw,out=1/w1,where=abs(dw)>1e-10)
   rscale=np.sum(dnew**2/ds*w*inv)/ds.sum()
   def vol(x):
    z=tm.Trimesh(x.reshape(-1,3),f,process=False)
    assert z.is_watertight
    return abs(float(z.volume))
   stats.append(dict(part=part[:-1],net=net,w07=w,w08=wt,gap=g,shift=(low+high)*.5,length=l[-1],Rfactor=rscale,vol07=vol(p),vol08=vol(q),max_slope=max(abs(low),abs(high))/runout))
   out[n+'_v']=q.reshape(-1,3);out[n+'_f']=f
   pos+=wt+g
  assert abs(pos-left-(w+g)*len(names))<1e-9
 return out,stats
def test(out,stats):
 import networkx as nx,fcl
 cu={}
 for src in ['dynamic/copper','dynamic/busCu','dynamic/tailCu','connectorCu']:
  d=dict(np.load(A/(src+'.npz')))
  if src=='dynamic/copper':d.update(out)
  for k in d:
   if k.endswith('_v'):cu[k[:-2]]=tm.Trimesh(d[k],d[k[:-2]+'_f'],process=False)
 d=np.load(A/'fixed.npz')
 acf=sorted(tm.Trimesh(d['X4_ACF_v'],d['X4_ACF_f'],process=False).split(only_watertight=False),key=lambda x:x.bounds[0,2])
 assert len(acf)==15
 e=json.loads((A/'electronics/endpoints.json').read_text())
 for i,t in enumerate(acf,1):cu['bridge_'+e['M3']['pads']['J3.'+str(i)]['net']]=t
 def obj(t):
  f=fcl.BVHModel();f.beginModel(len(t.vertices),len(t.faces));f.addSubModel(np.asarray(t.vertices,float),np.asarray(t.faces,np.int32));f.endModel();return fcl.CollisionObject(f)
 objs={k:obj(t)for k,t in cu.items()}
 g=nx.Graph();g.add_nodes_from(cu)
 net=lambda n:n.rsplit('_',1)[1]
 idx=list(cu)
 bb=np.array([cu[n].bounds for n in idx])
 vals=np.max(bb[:,None,0]-bb[None,:,1],axis=-1)
 pairs=np.argwhere(np.triu(np.maximum(vals,vals.T)<=.08,1))
 print(len(cu),'pieces',len(pairs),'nearby',flush=True)
 bad=[];nearest=(1.,'','');sameplane=(1.,'','')
 for i,j in pairs:
  a,b=idx[i],idx[j]
  d=float(fcl.distance(objs[a],objs[b],fcl.DistanceRequest(),fcl.DistanceResult()))
  if net(a)==net(b):
   if d<1e-6:g.add_edge(a,b)
  else:
   nearest=min(nearest,(d,a,b))
   if a+'_v' in out and b+'_v' in out:sameplane=min(sameplane,(d,a,b))
   if d<1e-6:bad.append([a,b,d])
 joins=g.number_of_edges()
 for r in read('dynamic/pcb7.csv'):
  n=r['board'];k=r['wire'];assert e[n]['pads'][r['ref']]['net']==net(k)
  g.add_edge(k,n+'-'+net(k))
 for n in cu:
  if n.startswith('Port_'):g.add_edge(n,'W-'+net(n))
  if n.startswith('bridge_'):
   for card in ['M3','M4']:g.add_edge(n,card+'-'+net(n))
 for n in ['3V3','GND','SDA','SCL']:g.add_edge('Tap_'+n,'T2-'+n)
 cc=list(nx.connected_components(g))
 assert len(cu)==373 and len(cc)==23 and not bad and all(sum(n.startswith('W-')for n in x)==1 for x in cc)
 result=dict(pieces=len(cu),changed=len(out)//2,pairs=len(cu)*(len(cu)-1)//2,fcl_pairs=len(pairs),joins=joins,nets=len(cc),nearest_mm=nearest,S_modified_mm=sameplane,wrong=bad,cu_change_mm3=sum(s['vol08']-s['vol07']for s in stats))
 print(result)
 (D/'verify.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
 out,stats=patch();np.savez_compressed(D/'overlay.npz',**out);save('traces',stats);test(out,stats)
