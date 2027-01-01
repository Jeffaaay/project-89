"""One removable two-shoe yoke for each side, one three-shoe yoke for each Z approach.
All conformal pickup pads here are modelled, including a translating 80 micron temporary film.
Bench operation on one free finger. No assumption of access inside an assembled palm.
"""
from path8 import *
def shoe(a,st):
 yaxis=st<257;sgn=-1 if st%2 else 1
 sign='neg' if sgn<0 else 'pos'
 d=np.array([0,sgn,0] if yaxis else [0,0,sgn])
 stations=[(-10.,2.1,1.65,1), (5.8,1.55,1.65,2)] if yaxis else [(20,2.8,2.3,2),(53,2.8,2.3,3),((83.1,1.24,2.8,4) if st==258 else (80.5,2.1,1.75,4))]
 def block(l,h,w,c,e):
  Y=clamp(c*sgn,e*sgn)
  return rect(l,h,*Y,-w,w) if yaxis else rect(l,h,-w,w,*Y)
 yoke=block(stations[0][0]-2.1,stations[-1][0]+2.1,1.55,13.3,16.)
 pads={};meas=[];tag='jig'+str(st)
 for x,r,w,j in stations:
  skin=('root' if yaxis else 'piece')+str(j)+'_'+sign
  outside=solid(S[j])
  if j==4:
   outside+=solid(S[5])
   if sgn<0:skin='pulp_neg'
  blank=block(x-r,x+r,w,4.0,14.2)
  tip=max((blank-outside).decompose(),key=lambda m:m.volume())
  assert len(stats(tip))==1
  inside=tip-outside.translate(.08*d)
  film=tip^outside.translate(.08*d)
  yoke+=inside
  pads[tag+'_tab'+str(j)]=(film,'junction',0,tuple(d),st)
  area=(film.translate(-.001*d)^a.shape[skin]).volume()/.001
  meas.append([st,skin,round(area,6),round(film.volume(),7),round(4*r*w,4)])
 assert len(stats(yoke))==1
 pads[tag]=(yoke,'arm',0,tuple(d),st)
 return pads,meas
def equipment(a):
 t={};r=[]
 for st in (255,256,257,258):
  u,v=shoe(a,st);t.update(u);r+=v
 return t,r
def test(a,t,r):
 print('pickup',r,flush=True)
 for n,p in t.items():a.attach(n,p[0])
 a.parts.update(t)
 seat=[]
 for i,k in enumerate(t):
  st=t[k][-1]
  stationary=a.ints+[m for m in a.added if a.parts[m][-1]<=st]
  # Both root yokes stay until both barrel halves are on their lands.
  if st in (256,257,258):
   stationary += [m for m in t if t[m][-1]<min(st,257)]
  for u in stationary+[m for m in list(t)[:i] if t[m][-1]==st]:
   if near(a.bb[k],a.bb[u])<-1e-7:continue
   v=a.shape[k]^a.shape[u]
   assert v.status()==md.Error.NoError
   seat.append([k,u,v.volume(),int(v.volume()>1e-7)])
  a.plate(k,t[k][-2],stationary,.025,20,'tool'+str(st))
 for k in a.added:
  _,_,_,v,st=a.parts[k]
  if st>255:a.plate(k,v,[m for m in t if t[m][-1]<min(st,257)],.025,20,'holding')
 # Pull the root yokes in reverse order after bonding.
 for k,p in t.items():
  if p[-1]<257:
   stationary=a.ints+a.added+[m for m in t if t[m][-1]<p[-1]]
   a.plate(k,p[-2],stationary,.025,20,'late_release')
   for u in [m for m in a.added if a.parts[m][-1]>p[-1]]:
    if near(a.bb[k],a.bb[u])<-.000001:continue
    v=a.shape[k]^a.shape[u];assert v.status()==md.Error.NoError
    seat.append([k,u,v.volume(),int(v.volume()>1e-7)])
 print('tool',len(seat),[p for p in seat if p[-1]],a.bad[:3],flush=True)
 write8('pickup','station skin projected_contact_mm2 transfer_volume_mm3 design_footprint_mm2',r)
 write8('tool_seated','tool body mm3 hit',seat)
 a.export('tool')
def pack(a,t):
 z={};rec=[]
 for k,(m,c,g,d,st) in dict(a.parts,**t).items():
  mesh=asmesh(m);z[k+'_v']=np.array(mesh.vertices);z[k+'_f']=np.array(mesh.faces)
  rec.append([k,c,g,[float(z)for z in d],st])
 np.savez_compressed(R8/'visual'/'case.npz',**z)
 json.dump(rec,open(R8/'visual'/'case.json','w'),indent=1)
if __name__=='__main__':
 a=Rig8(True);t,r=equipment(a);pack(a,t)
 test(a,t,r)
