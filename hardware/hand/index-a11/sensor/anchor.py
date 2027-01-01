from probe import *
P='T2_frame';H='T2_foot';R='MCP_rail'
def variant(a,l=-21.35,h=-19.10):
 return {P:a.shape[P]+f.rect(l,h,-2.99,-2.39,-2.03,-.37),H:f.rect(l,h,-3.05,-2.99,-2.03,-.37)}
def store(mod):
 meta=[];data={}
 for n,m in mod.items():
  assert len(m.decompose())==1 and m.status()==f.md.Error.NoError
  t=f.asmesh(m);assert t.is_volume
  meta.append([n,'frame'if n==P else 'film',0,'fixed'])
  data[n+'_v']=t.vertices;data[n+'_f']=t.faces
 np.savez_compressed(HERE/'candidate.npz',**data)
 (HERE/'candidate.json').write_text(json.dumps(meta,indent=1))
def take():
 z=np.load(HERE/'candidate.npz')
 return {n:f.solid(f.tm.Trimesh(z[n+'_v'],z[n+'_f'],process=False))for n,k,g,r in json.loads((HERE/'candidate.json').read_text())}
def delta(a,mod):
 return {n+'Plus':x-a.shape[n]for n,x in mod.items()}
def stage(a,mod,ds=.025):
 names=list(a.shape)
 for n,x in mod.items():a.attach(n,x)
 a.bad=[];a.ticks=[]
 for j,u in seq.items():
  if u['path']!='slide':continue
  for sign in [1,-1]:
   mov,rest=(u['moving'],u['fixed']) if sign==1 else (u['fixed'],u['moving'])
   for n in mod:

    if n.replace('Plus','')not in mov:continue
    d=np.array(u['start'])*sign
    others=[k for k in rest if k in names]
    assert len(others)==len(rest),(j,set(rest)-set(names))
    a.plate(n,d/np.linalg.norm(d),others,ds,np.linalg.norm(d),j)
 for n in mod:
  for k,(_,_,_,d,s)in a.parts.items():a.plate(n,-np.array(d),[k],ds,20.,s)
 return a.ticks,a.bad
def nearbench(a,mod):
 out=[]
 for n,x in mod.items():
  a.attach(n,x)
  for k,m in a.shape.items():
   if k.startswith('T2_') or f.near(a.bb[n],a.bb[k])<-1.5:continue
   d=gap(a,n,k)
   if d<1.5:out.append([n,k,d,vol(m^x)])
 return out
def trial():
 a=init();target=variant(a)
 for l,h in [(-21.35,-19.10),(-19.72,-17),(-21.35,-17),(-23,-19.10)]:
  m=variant(a,l,h);b=delta(a,m)
  d=nearbench(a,b);t,hits=stage(a,b,.05)
  print(l,h,'peers',d,'hits',hits[:6],'tested',sum(i[-2]for i in t),flush=True)
  if l==-21.35 and h==-19.10 and not hits and not any(z[-1]>1e-7 for z in d):store(target)
if __name__=='__main__':trial()
