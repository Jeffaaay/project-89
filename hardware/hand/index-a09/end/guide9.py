"""Integral sequence crosscheck. Also test coarse radial acquisition at both guide cups."""
from jig9 import *
def mapping():
 src=json.loads((A/'mech/sequence-cofeed-integral-staged.json').read_text())
 changes=json.loads((E/'stages9.json').read_text())
 trans={d['id']:d for d in changes}
 rows=[];patched=[]
 for i in [197,198,199,207,208,226,226.5,227]:
  a=next(x for x in src if x['id']==i+15)
  assert a=={**q[i],'id':i+15}
  assert not set(a['moving']+a['fixed'])&{'L1_output','PALM_301','L2_keyshaft','MCP_303','L2_sleeve','ARM2_elbow'}
  rows.append(dict(standard=i,integral=i+15,label=a['label'],moving=len(a['moving']),fixed=len(a['fixed']),all_fields_equal=1))
  if i in trans:patched.append({**trans[i],'id':i+15})
 save('equivalent',rows)
 assert len(patched)==len(changes)==7
 (E/'stages9_integral.json').write_text(json.dumps(patched,indent=1))
def cone():
 reg();base,slide=build();rows=[]
 for key,group in [(base,q[197]['moving']),(slide,q[197]['fixed'])]:
  for radial in [.10,.15,.20,.23,.25,.30]:
   for theta in np.arange(0,360,45):
    t=math.radians(theta)
    nearest=[n for n in group if np.min(np.minimum(s.bb(key)[1]+[radial,0,radial],s.bb(n)[1])-np.maximum(s.bb(key)[0]-[radial,.4,radial],s.bb(n)[0]))>=-1e-8]
    fail=0;worst=0.
    for dy in np.arange(80,-1,-1)*.005:
     # Radial error goes to zero as the chamfer advances 150 um
     r=radial*np.clip((dy-.19)/.15,0.,1.)
     d=[r*math.cos(t),-dy,r*math.sin(t)]
     m=s.tr(key,d);local=0.
     for n in nearest:
      if fcl.collide(m,s.obj(n),fcl.CollisionRequest(),fcl.CollisionResult()):
       u=s.V(key).translate(d)^s.V(n)
       assert u.status()==md.Error.NoError
       local=max(local,u.volume())
     worst=max(worst,local)
     if local>1e-7:fail+=1
    rows.append(dict(socket=key,acquisition_mm=radial,deg=theta,n=81,failed=fail,volume_mm3=worst))
   print(key,radial,sum(r['failed']>0 for r in rows[-8:]),max(r['volume_mm3']for r in rows[-8:]),flush=True)
 save('funnel',rows)
if __name__=='__main__':mapping();cone()
