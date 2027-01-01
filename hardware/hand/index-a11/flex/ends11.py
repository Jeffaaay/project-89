from flex11 import *
def tips(k,o,d):
 x,t,f,z=j.notes(k,o)
 records=[]
 for net,l,a,W,off,w in j.leads(k):
  s=(1 if l=='P' else -1)*(-1 if o else 1)
  c=j.centers[k]+a; cf=f+z*(.015 if l=='P' else -.015)
  a0=(.026 if s>0 else .092)+d;lay=x+(.166 if s>0 else .084)
  y=.6+z*off
  v=x+s*.015
  r=w/2
  def add(tag,x0,x1,y0,y1,z0,z1):
   records.append((net,tag,[min(x0,x1),min(y0,y1),min(z0,z1)],[max(x0,x1),max(y0,y1),max(z0,z1)]))
  add('foil',v-.009,v+.009,0,(.05 if s>0 else .12)+d,c-W/2,c+W/2)
  add('via',v,lay,a0-.015,a0+.015,c-r,c+r)
  add('rise',lay-.009,lay+.009,min(a0-.015,y-r),max(a0+.015,y+r),c-r,c+r)
  add('across',lay-.009,lay+.009,y-r,y+r,c,cf)
  add('end',t,lay,y-r,y+r,cf-.009,cf+.009)
 return records
def distances(k,o,d):
 u=tips(k,o,d)
 names=np.array([n for n,*_ in u]);b=np.array([e[2:]for e in u])
 g=b[:,None,0]-b[None,:,1]
 g=np.linalg.norm(np.maximum(0,np.maximum(g,g.swapaxes(0,1))),axis=-1)
 sel=np.triu(names[:,None]!=names[None,:],k=1)
 g[~sel]=np.inf
 i,m=np.unravel_index(g.argmin(),g.shape)
 return dict(k=k,o=o,d=d,via_mm=.011+d,gap_mm=g[i,m],bad=int(np.sum(g<.0119999)),touch=int(np.sum(g<1e-7)),first='-'.join(u[i][:2]+u[m][:2]))
if __name__=='__main__':
 rows=[]
 for d in [0,.03,.04,.05,.06,.07,.08,.09,.10,.11,.12,.13,.14,.15,.18,.20,.24,.26]:
  out=[distances(k,o,d) for k in j.angles for o in (0,1)]
  rows+=out
  print(d,[(r['bad'],r['touch'],r['first']) if r['bad'] else 'OK' for r in out])
 save('transition',rows)
