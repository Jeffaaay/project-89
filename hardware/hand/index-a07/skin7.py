from motion7 import *
def shell():
 ck,grp=model(False)
 X7.clear();G7.clear();C7.clear();rot7.clear()
 # annular split shells cut directly from unscaled meshes
 for i,x0,x1,r in [(2,9.94,27.65,6.85),(3,51.33,57.79,6.87)]:
  envelope=solid(S[i]);u=rect(x0,x1,-9,9,-9,9)
  inside=disk(0,x0-.4,x1+.4,r,axis='x')
  if i==3:inside+=rect(51.03,53.72,-6.972,-4.,-1.34,1.34)
  skin=(envelope^u)-inside
  for direction,L in [(-1,'ventral'),(1,'dorsal')]:
   s=skin^rect(x0-.1,x1+.1,-10,10,*sorted([0,10*direction]))
   rail=[]
   for x in ([12.45,23.23] if i==2 else [53.61]):
    for y in [-3.2,3.2]:
     stub=rect(x,x+2.62,y-.76,y+.76,*sorted([direction*3.,direction*6.62]))
     # bonded ribs share a cylindrical datum outside original split barrels
     rib=(stub^inside)-disk(0,x-.5,x+3.,6.45,axis='x')
     # remove small clearance at coincident outer surfaces
     s+=rib
     land=stub^disk(0,x-.5,x+3.,6.45,axis='x')
     barrel='L%d_barrel%d'%(3 if x<18 else 4 if i==2 else 5,int((direction if x<18 else y)>0))
     rail.append((land-disk(0,x-.5,x+3.,6.21,axis='x'))-ck.mesh(barrel))
   add7('case%d_'%i+L,'skin',i,s)
   add7('case%d_'%i+L+'_land','adh',i,md.Manifold.batch_boolean(rail,md.OpType.Add))
  print('shell',i, 'gauge',gap(obj(fm(asmesh(inside))),obj(fm(S[i]))),'mm',skin.volume())
 # keyed socket near distalmost end of output arm stays with distal half
 v=ck.mesh('ARM5_drive')
 body=(max(solid(S[4]).decompose(),key=lambda t:t.volume()) ^ rect(73.96,75.48,-7.24,-6.05,-1.51,1.51))-v
 add7('case4_forkSocket','skin',4,body)
 # anchor plate in palm. Split so driver is still removable as a cartridge.
 for j,y in enumerate([-1,1]):
  x0=-49.62;x1=-45.31
  barrel='L1_barrel%d'%j
  keep=rect(x0,x1,*sorted([y*1.5,y*4.30]),-11.06,-6.5)
  a=disk(0,x0-.1,x1+.1,7.59,axis='x').translate((0,0,-1.2))
  s=keep-a
  add7('case0_socket'+str(j),'skin',0,s)
  add7('case0_fix'+str(j),'adh',0,((a^keep)-disk(0,x0-.1,x1+.1,7.28,axis='x').translate((0,0,-1.2)))-ck.mesh(barrel))
 # local palm FPC handoff at x=-59.86 to remote electronics. Board secured on palm side.
 base=rect(-59.86,-53.48,-8.7875,-8.7125,-1.20,0)
 base+=rect(-59.86,-53.48,-7.705,-7.595,-.385,-.275)
 base+=rect(-59.86,-57.6,-8.79,-7.35,-1.38,.22)
 add7('feed_signal','flex',0,base)
 # 3 external phase tails terminating at the motor lead stubs, behind the signal ribbon
 powr=rect(-59.86,-50.79,-8.38,-8.20,-2.69,.5)
 for i in range(3):
  z=-2.30+1.2*i
  powr+=rect(-51.28,-50.92,-8.23,-8.05,z-.19,z+.19)
 powr=powr-base-rect(-53.8,-53.01,-8.9,-8.13,-1.35,.73)
 add7('feed_motor','power',0,powr)
 save7('shell7',X7,G7,C7,rot7)
if __name__=='__main__':
 shell()
 x,g=model()
 print('volume and body counts')
 for n,m in x.t.items():
  if not n.startswith(('case','feed')):continue
  gr=x.gc[n];r=solid(m)-max(solid(S[gr]).decompose(),key=lambda t:t.volume())
  print(n,'out',round(r.volume(),6),'vol',round(m.volume,3),len(m.split(only_watertight=False)))
 bad,near=x.query(('case','feed'),False)
 for v in bad:print('BAD',*v)
 for n,j in near.items(): print(n,{k:round(x,5)for k,x in j.items() if x<1.e-3})
