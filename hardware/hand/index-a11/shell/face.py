"""Assess material allocation at two coplanar rotating seats. All coordinates in mm."""
from pathlib import Path
import csv,numpy as np,manifold3d as md,sys,json
D=Path(__file__).resolve().parent;W=D.parents[1]
z=np.load(W/'A10/visual/case.npz');r=np.load(W/'A07/visual/assembly.npz')
def H(k):
 d=r if k.startswith('ref')else z
 m=md.Manifold(md.Mesh64(d[k+'_v'].astype(float),d[k+'_f'].astype('uint64')))
 assert m.status()==md.Error.NoError,k
 return m
def rot(m,ang,p):
 return m.translate(-np.array(p)).rotate([0,ang,0]).translate(p)
def cut(x,y,z,R,dy):
 return md.Manifold.cylinder(dy,R,circular_segments=256).rotate([-90,0,0]).translate([x,y,z])
def save(f,c,arr):
 with open(D/(f+'.csv'),'w',newline='')as f:
  w=csv.writer(f);w.writerow(c.split());w.writerows(arr)
def pair(n):return H(n+'_neg')+H(n+'_pos')
def trial():
 a=pair('piece3');b=pair('piece4');c=H('ref0');d=pair('root1')
 print('before',(a^b).volume(),(c^d).volume())
 out=[]
 for tag,base,part,cx,cz,sign,start,rad in [('mcp',c,d,-14.5,-1.2,-1,-5.2,7.3),('tip',a,b,67.1,0,1,5.99975,7.02),('mid',b,a,67.1,0,-1,6.,7.02)]:
  for gap in [.0000,.005,.02,.04]:
   h=gap+(.00003 if tag=='mcp' else .000251)
   for R in ([7.,7.2,7.5,8,10,12] if tag=='mcp' else [6.75,6.8,6.9,7.,7.02,7.2]):
    p=cut(cx,start+(-.000001 if sign==1 else -h),cz,R,h+.000001)
    v=part^p
    s=part-p
    miss=(v-base).volume()
    bad=(s^base).volume()
    out.append([tag,gap,R,v.volume(),miss,bad,s.num_tri(),len([x for x in s.decompose()if x.volume()>1e-7])])
    if gap in (.0,.04):print(tag,gap,R,*np.round([v.volume(),miss,bad],9))
 save('trials','tag gap_mm radius_mm removed_mm3 outside_mate_mm3 remaining_mm3 tris bodies',out)
if __name__=='__main__':trial()
