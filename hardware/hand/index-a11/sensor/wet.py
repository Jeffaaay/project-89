from grip import *
from scipy.spatial.transform import Rotation
def wettest(a):
 mod=take();left=jig(a,'Jaw_',-20.535,1.20)
 parts={n:a.shape[n]for n in seq[49]['moving']if n!=H};parts.update(mod);parts.update(left)
 rows=[];fail=[]
 for ix,z in enumerate(csv.DictReader((HERE/'rail_corner.csv').open())):
  if z['kind']!='A11':continue
  values=[float(z[k])for k in ['dx','dy','dz','pitch_x','roll_z']]
  x=Rotation.from_euler('xz',values[3:],degrees=True).as_matrix()
  pivot=np.array([-14.5,-.42,-1.2]);d=pivot-x@pivot+np.array(values[:3])
  a.bad=[];a.ticks=[]
  for name,u in parts.items():
   m=u.transform(np.c_[x,d])
   if name==H:
    m=(u+f.rect(-21.35,-19.10,-3.20,-3.030,-2.03,-.37)).transform(np.c_[x,d]).trim_by_plane([0,1,0],-3.05)
   a.attach(name,m)
   for j in [49,52,53,55,56,58]:
    u=seq[j]
    if P in u['moving']:slide(a,u,name,u['fixed'])
    else:slide(a,u,name,u['moving'],-1)
  for n in left:
   direction=x@np.array([0,0,1 if n.endswith('top')else -1])
   a.plate(n,direction,seq[58]['moving']+seq[58]['fixed'],.025,14.,'exit')
  film=a.shape[H];rail=a.shape[R];host=a.shape[P]
  rows.append([ix,*values,film.volume(),max(area(film,rail)),max(area(film,host)),vol(film^host),vol(film^rail),sum(t[-2]for t in a.ticks),len(a.bad)])
  fail.extend([[ix,*b]for b in a.bad])
 save('wet','idx dx dy dz pitch_x roll_z volume_mm3 rail_area_mm2 frame_proj_mm2 frame_hit_mm3 rail_hit_mm3 pairs failures',rows)
 save('wet_fail','idx stage part peer at_mm overlap_mm3',fail)
 print('wets',len(rows),sum(v[-2]for v in rows),len(fail),np.min(rows,axis=0),np.max(rows,axis=0),fail[:3])
if __name__=='__main__':wettest(init())
