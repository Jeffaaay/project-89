from anchor import *
from grip import jig
from scipy.spatial.transform import Rotation
def verify(a):
 mods=take();ed=delta(a,mods)
 data={};desc=[]
 for n,m in jig(a,'Jaw_',-20.535,1.2).items():
  t=f.asmesh(m);data[n+'_v']=t.vertices;data[n+'_f']=t.faces
  desc.append([n,'tool',0,[0,0,1 if n.endswith('top')else -1],[49,58]])
 np.savez_compressed(HERE/'grip.npz',**data)
 (HERE/'grip.json').write_text(json.dumps(desc))
 baseline={n:a.shape[n]for n in mods}
 r=[];err=[];w=[]
 for name,c in [('A10',baseline),('A11',mods),('delta',ed)]:
  steps,bad=stage(a,c)
  r.extend([[name,*v]for v in steps])
  err.extend([[name,*v]for v in bad])
  for n,m in c.items():
   for k in a.ints+a.added:
    if k==n or (name=='delta'and k in mods):continue
    if f.near(a.bb[n],a.bb[k])<-.95:continue
    d=gap(a,n,k)
    if d>1.:continue
    w.append([name,n,k,d,vol(a.shape[k]^m),max(area(m,a.shape[k]))if d<1.e-7 else 0])
  print(name,'near',sum(q[-2]for q in steps),'hits',bad[:3],flush=True)
 save('anchor_path','kind station part dx dy dz inc_mm offsets obstacles pairs hits',r)
 save('anchor_fail','kind stage moved peer value overlap_mm3',err)
 save('anchor_gap','kind part peer gap_mm overlap_mm3 max_proj_mm2',w)
 corners=[]
 for name,c in [('A10',baseline),('A11',mods)]:
  for n,m in c.items():a.attach(n,m)
  for dx,dy,dz,pitch,roll in itertools.product([-.05,.05],[-.025,.025],[-.05,.05],[-.15,.15],[-.15,.15]):
   rot=Rotation.from_euler('xz',[pitch,roll],degrees=True).as_matrix()
   pivot=np.array([-14.5,-.42,-1.2]);p=pivot-rot@pivot+np.array([dx,dy,dz])
   body=seq[49]['moving'];rest=[k for k in a.ints+a.added if k not in body+['X2_tail']]
   hlist=[]
   for n in body:
    if n==H:continue
    q=a.shape[n].transform(np.c_[rot,p])
    for k in rest:
     if f.near(coords(q),a.bb[k])<1.e-8:continue
     value=vol(q^a.shape[k])
     if value>1.e-7:hlist.append((value,n,k))
   wet=c[H].transform(np.c_[rot,p]);surface=np.array(f.asmesh(c[H]).vertices);mask=np.isclose(surface[:,1],-2.99)
   heights=(surface[mask]@rot.T+p)[:,1]+3.05
   tip=a.bb['T2_head'].mean(axis=0);change=rot@tip+p-tip
   corners.append([name,dx,dy,dz,pitch,roll,min(heights),max(heights),vol(wet^a.shape[R]),len(hlist),*max(hlist,default=(0,'','')),*change])
 save('rail_corner','kind dx dy dz pitch_x roll_z ymin_mm ymax_mm precured_overlap_mm3 hits max_mm3 part peer chip_dx chip_dy chip_dz',corners)
def run():
 a=init();verify(a)
if __name__=='__main__':run()
