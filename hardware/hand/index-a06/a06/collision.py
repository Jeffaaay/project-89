from layout import *
from collections import Counter,defaultdict
def scenarios():
 return np.loadtxt(ROOT/'audit.csv',delimiter=',',skiprows=1,usecols=(1,2,3,4))[:577]
def poses():return np.vstack([scenarios(),motion()])
def parts(extra=True,detail=False):
 build()
 rr={n:(g,m)for n,(g,m,c)in objs.items()}
 for k in KS:rr[f'F{k}']=(base[k],mesh(k,0))
 nR=len(rr)
 if extra:
  for n,m in tree().items():
   g=0
   if 'index_finger' in n:g=min(4,1+['proximal','proximal_abd','middle','distal','tip_sensor_frame'].index(n.split('index_finger_')[-1]))
   rr[n]=(g,m)
 if detail:
  A=np.load(A04/'a4.npz');C=np.load(D/'new.npz')
  new,omit,paint=json.loads((D/'new.json').read_text())
  old=[r for r in json.loads((A04/'a4.json').read_text()) if r[0]not in omit]
  for data,items in [(A,old),(C,new)]:
   for n,clr,g,r,*_ in items:
    if n.startswith('Cover'):continue
    j=(7+2*["L1","L3","L4","L5"].index(n[:2])+int(r=="worm")) if r in ("worm","rotor")else 5 if r=='crank'else 6 if r=='rod'else g
    t=tm.Trimesh(data[n+'_v'],data[n+'_f'],process=False);t.merge_vertices(digits_vertex=6)
    t.update_faces(t.nondegenerate_faces(height=1e-8));t.remove_unreferenced_vertices()
    if t.volume<0:t.invert()
    rr[n]=(j,t)
  A.close();C.close()
 return rr,nR
def run(test,qs,extra=True,detail=False, threshold=.16):
 rr,n=parts(extra,detail)
 nm=list(rr);bvh=[fm(o[1])for o in rr.values()];gs=np.array([o[0] for o in rr.values()])
 bs=np.array([o[1].bounds for o in rr.values()]);cs=bs.mean(1);sz=bs[:,1]-cs
 a0,b0=np.triu_indices(len(nm),1)
 mask=(a0<n)&((gs[a0]!=gs[b0])|((a0>=n-4)&(a0<n))|((b0>=n-4)&(b0<n))|(b0>=n))
 a,b=a0[mask],b0[mask]
 allz=[];margins={};fmask=np.arange(n-4,n)
 ignored={('Pad5','l_index_finger_tip_sensor_frame')}
 # intended electrical end faces, terminal clamps
 for k in KS:
  for j in (0,1):
   for stub in ['clamp','tab']:ignored.add(tuple(sorted((f'F{k}',f'J{k}_{stub}{j}'))))
 for k,v in dest.items():ignored.add(tuple(sorted((k,v))))
 pres={}
 for idx,q in enumerate(qs):
  for j,k in zip(fmask,KS):
   mm=mesh(k,q[k-2]);bvh[j]=fm(mm);cs[j]=mm.bounds.mean(0);sz[j]=mm.extents*.5
  P=framesA(q);z=P[gs];R=z[:,:3,:3];d=z[:,:3,3]
  ctr=(R@cs[...,None])[...,0]+d;h=(np.abs(R)@sz[...,None])[...,0]
  js=np.where(np.min(h[a]+h[b]-abs(ctr[a]-ctr[b]),axis=1)>-threshold)[0]
  for ia,ib in [(a,b),(b,a)]:
   na=ia[js];nb=ib[js];L=R[na].transpose(0,2,1)
   js=js[np.min(sz[na]+(abs(L@R[nb])@sz[nb,:,None])[...,0]-abs((L@(ctr[nb]-ctr[na])[...,None])[...,0]),axis=1)>-threshold]
  cas={};hits=[];close=[];cnt=0
  def ob(j):
   if j not in cas:cas[j]=obj(bvh[j],d[j],R[j])
   return cas[j]
  for u,v in zip(a[js],b[js]):
   x,y=nm[u],nm[v];ky=(x,y)
   if tuple(sorted(ky))in ignored:continue
   if gs[u]==gs[v]and u not in fmask and v not in fmask and ky in pres:
    dist=pres[ky]
   else:
    dist=gap(ob(u),ob(v));cnt+=1
    if gs[u]==gs[v]and u not in fmask and v not in fmask:pres[ky]=dist
   if dist<1.e-5:hits.append(ky)
   if dist<threshold:
    if dist>=1.e-5:close.append(ky)
    if ky not in margins or dist<margins[ky][0]:margins[ky]=dist,idx
  allz.append((hits,close,cnt))
  if idx in (15,88,256,576):print(idx+1,'hits',sum(bool(k[0]) for k in allz),'close',sum(bool(k[1]) for k in allz),'checks',sum(k[2]for k in allz),flush=True)

 return allz
