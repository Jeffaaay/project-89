from mount import *
from pick import search
def pin(x,z,y1,y2,r):
 return f.md.Manifold.cylinder(y2-y1,r,circular_segments=120).rotate((-90,0,0)).translate((x,y1,z))
def tooling():
 arbor=pin(-14.5,-1.2,-4.45,-.39,1.19)+pin(-14.5,-1.2,-.39,3.,1.33)
 collar=pin(-14.5,-1.2,.12,2.6,2.22)-pin(-14.5,-1.2,.10,2.7,1.48)
 tips={}
 for sign,n in [(-1,'Vac0'),(1,'Vac1')]:
  x,z=-14.5-1.525*sign,-1.2-1.20*sign
  tips[n]=pin(x,z,-5.,-.74,.16)-pin(x,z,-5.1,-.70,.085)
 return {'Mandrel':arbor,'Holder':collar,**tips}
def run():
 a=init();u=seq[48];mod=tooling();tdata={};contacts=[]
 for n,k in mod.items():
  a.attach(n,k);t=f.asmesh(k)
  tdata[n+'_v']=t.vertices;tdata[n+'_f']=t.faces
 np.savez_compressed(HERE/'align.npz',**tdata)
 for n,k in mod.items():
  for m in u['fixed']+u['moving']+list(mod):
   if m==n:continue
   contacts.append([n,m,gap(a,n,m),vol(k^a.shape[m]),max(area(k,a.shape[m]))])
 save('align_gap','tool peer mm overlap_mm3 contact_mm2',contacts)
 tips=['Vac0','Vac1'];fixed=u['fixed']+['Mandrel','Holder'];moving=u['moving']+tips
 for n in tips:a.plate(n,[0,-1,0],u['moving'],.025,4.,'pick')
 for n in ['Mandrel','Holder']:a.plate(n,[0,1,0],u['fixed'],.025,5.,'arbor')
 for n in moving:a.plate(n,[0,-1,0],fixed,.025,5.25,'place')
 for n in tips:a.plate(n,[0,-1,0],fixed+u['moving'],.025,5.,'release')
 for n in ['Mandrel','Holder']:a.plate(n,[0,1,0],u['moving']+u['fixed'],.025,5.,'remove')
 print('hits',a.bad,flush=True)
 save('align_path','stage part dx dy dz spacing n obstacles tests hits',a.ticks)
 save('align_fail','stage part peer at_mm overlap_mm3',a.bad)
 clear=next(row[0]for row in search()if abs(row[1]-1.2)<.001 and abs(row[2]+1.525)<.001)
 c=np.array([-14.5,-.74,-1.2]);rows=[]
 for step in [.01,.02,.025,.035,.05]:
  for x,z,angle in itertools.product([-step,0,step],[-step,0,step],[-.5,.5]):
   if abs(x)+abs(z)<.001:continue
   rotation=Rotation.from_euler('y',angle,degrees=True).as_matrix()
   d=c-rotation@c+np.array([x,0,z])
   test=testpose(a,u['moving'],fixed,rotation,d)
   q=clear-.16-np.hypot(x,z)-2*1.941*np.sin(np.deg2rad(.25))
   rows.append([step,x,z,angle,q,*test])
 save('align_error','step_mm x_mm z_mm angle_deg copper_gap_lower_mm checks hits max_mm3 part peer',rows)
 print('clear',clear,'offsets',[(s,sum(r[6]>0 for r in rows if s==r[0]))for s in sorted(set(r[0]for r in rows))])
if __name__=='__main__':run()
