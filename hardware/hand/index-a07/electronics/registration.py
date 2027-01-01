from board import *
import shapely as sh, csv
from dc import save
def openmesh(p):
 d=np.load(D.parent/p.with_suffix('.npz'))
 return {n:d[n][d[n[:-1]+'f']] for n in d.files if n.endswith('_v')}
def patch(tri,axis,plane):
 cut=tri[np.all(abs(tri[:,:,axis]-plane)<1.e-6,axis=1)]
 return sh.union_all([sh.Polygon(t[:,[j for j in range(3) if j!=axis]])for t in cut])
def run():
 data={**openmesh(Path('dynamic/busCu')),**openmesh(Path('dynamic/tailCu')),**openmesh(Path('fixed'))}
 constraints=[]
 for k,meta in specs().items():
  if k=='T2':continue
  b=Board.load(k);i=int(k[1])
  for j in sorted(set(a.split('.')[0]for a in b.pads if a[0]=='J')):
   axis=int(np.argmax(abs(P(meta['N']))))
   o=P(meta['origin'])-(P(meta['N'])*meta['t'] if b.pads[j+'.1']['l']=='B'else 0)
   if j=='J3':label='X4_ACF'
   elif j=='J2' or k[0]=='T':label='X'+str(i)+'_tail'
   else:label={'M1':'B0_palm_pad','M3':'B2_in_pad','M4':'B2_out_pad','M5':'B3_out_pad'}[k]
   pads={}
   for a,p in b.pads.items():
    if a.startswith(j+'.'):
     local=P(p['p'].exterior.coords)
     v=o[None,:]+local@P([meta['u'],meta['v']])
     pads[p['n']]=sh.Polygon(np.delete(v,axis,axis=1))
   if label=='X4_ACF':
    blocks=patch(data[label+'_v'],axis,o[axis]);x=sorted(list(blocks.geoms),key=lambda q:q.centroid.y)
    wires={b.pads['J3.'+str(idx)]['n']:q for idx,q in enumerate(x,1)}
   else:
    wires={a[:-2].rsplit('_',1)[1]:patch(tri,axis,o[axis])for a,tri in data.items() if a[:-2].rsplit('_',1)[0]==label}
   assert set(wires)>=set(pads),(k,j)
   for net,pad in pads.items():
    own=wires[net];wrong=sh.union_all([v for z,v in wires.items() if z!=net])
    a=pad.intersection(own).area
    assert a>0 and pad.intersection(wrong).area<1e-9,(k,j,net,a)
    constraints.append((k,j,net,pad,own,wrong,a))
 rows=[]
 for tol in [0.,.01,.02,.03,.04,.05,.075,.1]:
  for xx,yy in ([(0,0)]if tol==0 else [u for u in itertools.product([-1,0,1],repeat=2)if any(u)]):
   for k,j,net,pad,own,wrong,a in constraints:
    p=translate(pad,xx*tol,yy*tol)
    m=p.intersection(own).area;n=p.intersection(wrong).area
    rows.append(dict(um=round(tol*1000),du=xx,dv=yy,tag=k,bank=j,net=net,initial=a,overlap=m,cross=n,retained=m/a,short=int(n>1e-9),open=int(m<1e-9),weak=int(m/a<.5-1e-6)))
  g=[r for r in rows if r['um']==round(tol*1000)]
  print(tol,len(g),sum(r['short'] for r in g),sum(r['open']for r in g),sum(r['weak']for r in g),min(r['retained']for r in g),[(r['tag'],r['bank'],r['net'])for r in g if r['short']][:3],flush=True)
 save('registration',rows)
if __name__=='__main__':run()
