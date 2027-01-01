"""Tilted wet joint fill at 32 distinct rigid tolerance corners. Nominal unyielding adhesive retained as counterexample."""
from fit10 import *
from stiffness10 import makepads
def wet():
 a=base10();b=load10();r=[];summary=[]
 # Tests use the real terminal contacts; local clipping leaves all possible glue and offset volume intact.
 crop=rect(68.5,76.5,-7.85,-5.65,-2.3,2.3)
 fixed={n:b['piece4_'+n][0]^crop for n in ['neg','pos']}
 for i,u in enumerate([(0.,)*5,*combinations()]):
  A=placement(*u);arm=a.shape['ARM5_drive'].transform(A[:3]);ok=True;fg=[];hmin=1.;hmax=0.;minface=1.;total=0.
  mismatch=sum((b['bondTip_'+name][0]^arm).volume()for name in fixed)
  for p,a0,n,side,H,label in makepads(T10,W10):
   direction=np.eye(3)[n]*side;vector=A[:3,:3]@direction
   offset=vector@(A[:3,:3]@p+A[:3,3])
   lo=p-a0;hi=p+a0;lo[n],hi[n]=sorted([p[n]-.23*side,p[n]+H*side])
   film=rect(*np.ravel(np.column_stack([lo,hi]))).trim_by_plane(vector,float(offset))
   tag='neg' if p[2]<0 else 'pos';volume=film.volume()
   face=4*np.prod(a0[a0>0]);peer=fixed[tag]
   z_arm=(film^arm).volume();z_shell=(film^peer).volume()
   bond_area=(film.translate(-.001*direction)^arm).volume()/.001
   seat_area=(film.translate(.001*direction)^peer).volume()/.001
   coords=np.array(asmesh(film).vertices)
   aface=coords[np.abs(coords@vector-offset)<1.e-7]
   heights=H-(aface-p)@direction
   hmin=min(hmin,float(min(heights)));hmax=max(hmax,float(max(heights)))
   ratio=min(seat_area,bond_area)/face;minface=min(minface,ratio)
   ok=ok and min(heights)>0 and ratio>=.999 and max(abs(z_arm),abs(z_shell))<EPS
   total+=volume;fg.append((tag,film))
   r.append([i,*u,tag,label,face,volume,min(heights),max(heights),z_arm,z_shell,bond_area,seat_area])
  overlap=max(abs((m^o).volume())for (_,m),(_,o) in itertools.combinations(fg,2))
  ok=bool(ok and overlap<EPS)
  summary.append([i,*u,hmin,hmax,minface,total,overlap,int(ok),mismatch,int(mismatch<EPS)])
 save10('wet','id dx dy dz pitch roll side pad nominal_land_mm2 volume_mm3 hmin_mm hmax_mm arm_overlap_mm3 seat_overlap_mm3 arm_area_mm2 seat_area_mm2',r)
 save10('wet_check','id dx dy dz pitch roll hmin_mm hmax_mm min_land_ratio volume_mm3 mutual_overlap_mm3 fill_pass fixed_adhesive_overlap_mm3 fixed_adhesive_pass',summary)
 print(len(summary),sum(r[-3]for r in summary),sum(r[-1]for r in summary),np.min(np.array(summary)[:,6:10],axis=0),np.max(np.array(summary)[:,6:10],axis=0))
if __name__=='__main__':wet()
