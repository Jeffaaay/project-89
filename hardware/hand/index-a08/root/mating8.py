"""Validate actual exported geometry, end-face overlaps and hidden mounting lands."""
from root8 import *
def readback(stem):
 x=np.load(here/(stem+'.npz'));ids=json.loads((here/(stem+'.json')).read_text())
 d={}
 for n,*_ in ids:
  m=tm.Trimesh(x[n+'_v'],x[n+'_f'],process=False);assert m.is_volume
  d[n]=solid(m)
 return d
def contacts():
 ck,c,G=load();d=readback('root8');ad=readback('root8_anchor')
 A={**d,**ad,**{n:ck.mesh(n)for n in ['ARM2_elbow','case2_ventral','case2_dorsal']}}
 with open(here/'mating.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['first','second','distance_mm','volume_mm3','dx_mm','dy_mm','probe_contact_mm2','first_volume_mm3','outbound_g1_mm3'])
  def pair(a,b,x,y):
   p=A[a];q=A[b];v=p.translate([x,y,0])^q;gap0=gap(obj(fm(asmesh(p))),obj(fm(asmesh(q))))
   w.writerow([a,b,gap0,(p^q).volume(),x,y,v.volume()/float(np.hypot(x,y)),p.volume(),(p-solid(S[1])).volume() if a in ad else ''])
  for i in range(3):
   a='root1_seat'+str(i);b='root1_bond'+str(i);n='root1_'+('neg'if i!=2 else 'pos')
   h=.001 if i==2 else -.001
   pair(a,n,0,h);pair(b,a,0,h);pair(b,'ARM2_elbow',0,-h)
  for face in ['neg','pos']:
   for suffix in ['ventral','dorsal']:pair('root2_'+face,'case2_'+suffix,.001,0)
 for n,g in d.items():
  print('export',n,g.volume(),len(g.decompose()))
if __name__=='__main__':contacts()
