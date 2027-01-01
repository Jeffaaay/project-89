from fixed import *
def imported(f):
 a=np.load(str(f)+'.npz')
 for n,c,g,r,*_ in json.load(open(str(f)+'.json')):
  t=tm.Trimesh(a[n+'_v'],a[n+'_f'],process=False)
  if not t.is_volume:t.merge_vertices(digits_vertex=7);t.update_faces(t.nondegenerate_faces(height=1e-9))
  if t.volume<0:t.invert()
  add7(n,c,g,t,r)
def mods():
 imported('mech/delta')
 imported('dynamic/dynamic')
 if Path('electronics/mcp.npz').exists():imported('electronics/mcp');return
 for n,q in json.load(open('electronics/endpoints.json')).items():
  for name,b in q['parts'].items():
   if n=='T2' or name=='C1':add7(n+'_'+name,'sensor' if name=='U1' else 'capIC',q['group'],box7(*b['center'],*b['dims']))
def combined():
 t={**M,**X7}
 gc={n:g for n,c,g,*_ in meta}; cc={n:c for n,c,g,*_ in meta}; rc={n:r for n,c,g,r,*_ in meta}
 gc.update(G7);cc.update(C7);rc.update(rot7)
 return t,gc,cc,rc
class Scan:
 def __init__(self):
  self.t,self.gc,self.cc,self.rc=combined()
  self.bs={n:o.bounds for n,o in self.t.items()}
  self.m={};self.a={}
 def mesh(self,n):
  if not n in self.m:self.m[n]=solid(self.t[n])
  return self.m[n]
 def bv(self,n):
  if not n in self.a:self.a[n]=obj(fm(self.t[n]))
  return self.a[n]
 def query(self,tag='X',printed=True):
  done=set();bad=[];near={}
  for n in self.t:
   if tag!='ALL' and not n.startswith(tag): continue
   if tag=='ALL' and (n not in X7 or n.endswith(('spiral','_entry','_exit')) or n.startswith('P_L')):continue
   near[n]={}
   for k in self.t:
    if k==n or (k,n) in done:continue
    a=self.bs[n];b=self.bs[k]
    dist=(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])).min()
    if dist<-.15:continue
    d=gap(self.bv(n),self.bv(k))
    if d>.15:continue
    if d<.000001 and dist>1e-6:
     av,bv=self.mesh(n),self.mesh(k)
     v=(av^bv).volume()
     if v>1.e-7:
      bad.append([n,k,round(v,7),np.round((av^bv).bounding_box(),4).tolist()])
      done.add((n,k));continue
    near[n][k]=round(d,5)
   if printed and tag!='ALL':print('near',n,near[n])
  if printed:
   for l in bad:print('BAD',*l)
  return bad,near
if __name__=='__main__':
 build();mods()
 t=Scan()
 for n in ['X3_tail','X4_tail','X5_tail']:
  print(n, [(round(m.volume,6),m.bounds.round(3).tolist()) for m in t.t[n].split(only_watertight=False)])
 t.query(sys.argv[1] if len(sys.argv)>1 else 'ALL')
