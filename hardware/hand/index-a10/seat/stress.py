from seat import *
def exposure(board):
 copper=[];window=[]
 for i,(net,p) in enumerate(zip(names,P)):
  tracks=[sh.LineString((t['a'],t['b'])).buffer(t['w']/2,quad_segs=36)for t in board['tracks'] if t['l']=='B' and t['n']==net]
  vias=[sh.Point(v['c']).buffer(board['via']/2,quad_segs=36)for v in board['vias'] if v['n']==net]
  copper.append(sh.union_all([p,*tracks,*vias]))
 return np.array(copper)
fresh=json.loads((D/'M5.json').read_text())
prior=json.loads((A/'electronics/M5.json').read_text())
new=exposure(fresh);old=exposure(prior)
def window(p,m=.015):
 return p.buffer(m,quad_segs=16)
def expose(b,du=0,dv=0,margin=.015):
 mask=translate(sh.union_all([window(p,margin)for p in P]),du,dv)
 return sh.intersection(b,mask)
def stats(p,f,z):
 a,b,g,r=evalall(p,f,z)
 return dict(n=a.size,wrong=int((b>1e-9).sum()),open=int((a<1e-9).sum()),weak_old=int((a/S0<.5-1e-6).sum()),weak_own=int((a/r<.5-1e-6).sum()),worst_mm2=a.min(),min_nominal_new=(a/r).min(),min_nominal_old=(a/S0).min(),min_gap=g.min(),cross_mm2=b.max())
def stress():
 rows=[];details=[];z=cases(.05,.50);f=design('twin',.027,.190)[1]
 for tag,b,term in [('A09',old,F),('A09_twin',old,f),('A10',new,f)]:
  for um in [0,5,10,15,20,25,30,40,50]:
   res=[]
   for x,y,_ in cases(um*.001,0):
    p=expose(b,x,y); r=stats(p,term,z)
    res.append(r)
    if um==0:
     a,bad,g,nom=evalall(p,term,z)
     for j,(dy,dz,angle)in enumerate(z):
      for i,n in enumerate(names):
       details.append(dict(option=tag,net=n,dy=dy,dz=dz,deg=angle,match=a[j,i],baseline=S0[i],nominal=nom[i],ratio_old=a[j,i]/S0[i],ratio_own=a[j,i]/nom[i],cross_area=bad[j,i],gap=g[j,i]))
   r={k:(sum if k in ['n','wrong','open','weak_old','weak_own']else max if k=='cross_mm2'else min)(w[k]for w in res)for k in res[0]}
   rows.append(dict(option=tag,mask_shift_um=um,**r));print(tag,um,*[r[k]for k in ['n','wrong','weak_old','weak_own']],*[round(r[k],6)for k in ['worst_mm2','min_nominal_old','min_gap']],flush=True)
 save('overlay_stress',rows);save('terminals',details)
 rows=[]
 for um in list(range(0,71,5)):
  g=[x for x in np.arange(-um,um+.01,5)]
  choices=[(y*.001,z*.001,a)for y,z in itertools.product(g,g)if max(abs(y),abs(z))==um for a in np.arange(-.5,.501,.125)]
  rows.append(dict(offset_um=um,**stats(expose(new),f,choices)))
 save('grid',rows)
if __name__=='__main__':stress()
