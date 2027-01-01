"""Replay 172 poses and inspect the physical skin, the raw pad and the moving key at actual relative poses."""
from base8 import *
def run():
 z=np.load(R8/'visual'/'case.npz');b=json.load(open(R8/'visual'/'case.json'))
 m=[solid(S[0])]
 for i in range(1,5):
  m.append(combine8([solid(tm.Trimesh(z[n+'_v'],z[n+'_f'],process=False))for n,c,g,*_ in b if g==i and not n.startswith('pulp')]))
 seam={0:rect(-27,-6,-5.201,-5.199,-14,14)+rect(-27,-6,6.799,6.801,-14,14),3:rect(56,78,5.999,6.001,-10,10)}
 data=np.loadtxt(R8/'visual'/'poses.csv',delimiter=',',skiprows=1)
 case=[]
 for fi,x in enumerate(data,97):
  q=np.degrees(x[3:7]);key=rect(44.46191266,110.46191266,-11.00035031,10.99964969,-16.53980968-x[1],-8.93980968-x[1])
  t=frames(q);rows=[fi,x[0],x[1]]
  pad=solid(S[5]).transform(t[4][:3])
  depth=-8.93980968-x[1]-pad.bounding_box()[2]
  rows.extend([depth,(pad^key).volume(),sum((m[j].transform(t[j][:3])^key).volume() for j in (2,3,4))])
  for j in (0,1,2,3):
   l=np.zeros(4);l[j]=q[j];u=frames(l)[j+1][:3]
   c=m[j]^m[j+1].transform(u)
   rows.extend([c.volume(),(c-seam[j]).volume() if j in seam else c.volume()])
  case.append(rows)
 write8('contact','frame s key_mm pad_minus_plane_mm pad_overlap_mm3 nonpad_overlap_mm3 g01 away01 g12 away12 g23 away23 g34 away34',case)
 print('peak',np.max(case,axis=0),'count',np.sum(np.array(case)>1e-7,axis=0))
 # Section at the Y plane for a view of the raw overlap and a second one of the actual skin.
 zz={}
 for name,a,u in [('new',m[3],m[4]),('original',solid(S[3]),max(solid(S[4]).decompose(),key=lambda c:c.volume()))]:
  T=frames([0,0,0,-60])[4][:3]
  u=u.transform(T);v=a^u;v-=seam[3]
  print(name,'overlap',v.volume(),v.bounding_box())
  l=max(v.decompose(),key=lambda c:c.volume());y=(l.bounding_box()[1]+l.bounding_box()[4])/2
  clip=rect(55,100,y,16,-25,40)
  for k,t in [('mid',(a-u)^clip),('end',(u-a)^clip),('cross',v^clip)]:
   o=asmesh(t);zz[name+k+'v']=o.vertices;zz[name+k+'f']=o.faces
 np.savez_compressed(R8/'visual'/'cut.npz',**zz)
if __name__=='__main__':run()
