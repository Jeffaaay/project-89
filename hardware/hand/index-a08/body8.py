"""Build A08 based on A07. Keep each panel tied to its own link. No changes to the six original meshes."""
from base8 import *
from net7 import patch
def root_read(tag):
 p=R8/'root'/tag
 a=np.load(p.with_suffix('.npz'));b={}
 for n,k,g,role,v,s0 in json.load(open(p.with_suffix('.json'))):
  t=tm.Trimesh(a[n+'_v'],a[n+'_f'],process=False)
  b[n]=(solid(t),k,g,tuple(v),s0)
 return b
def axis_sleeve(a,b,ri,ro,y):
 return disk(0,a,b,ro,ri,axis='x')^rect(a-.1,b+.1,-y,y,-9,9)
def clamp(a,b):return sorted((a,b))
def insert8(s,bias=0.,start=2.6):
 # lands inside the existing barrel surface, split with the body sides.
 v=rect(9.,11.,*clamp(start*s,6*s),-9,9)
 stop=axis_sleeve(9.44,9.94,6.51,7.43,5.25)
 tab=axis_sleeve(9.93,10.65,6.51,6.76+bias,5.25)
 return (stop+tab)^v
def arm8(s,h=.07):
 # Pocket in overmould, no volume increase. Transfer torque to external key via end shoulders.
 p=[]
 for x,X,y,Y in [(74.01,74.65,-6.982,-6.48),(75.53,75.935,-6.79,-6.34)]:
  p.append(rect(x,X,y,Y,*clamp(s*1.24,s*(1.24+h))))
 return combine8(p)
def assembly8(lock=True,anc=False):
 ck,gr=scene()
 b=root_read('root8')
 if anc:b.update(root_read('root8_anchor'))
 rows=[]
 for i,s in enumerate((-1,1)):
  tag='neg' if i==0 else 'pos';pos=('ventral','dorsal')[i]
  n='root2_'+tag;t,k,g,d,st=b[n]
  if lock:b[n]=(t+insert8(s),k,g,d,st)
  for j,J in [(2,[11]),(3,[13,21]),(4,[15,19])]:
   nm='piece'+str(j)+'_'+tag
   names=['lid%d_%02d'%(j,j0+i)for j0 in J]
   if j<4:names+=[f'case{j}_'+pos]
   a=union8(ck,*names)
   assert len([x for x in stats(a)if x>1e-7])==1,(nm,stats(a))
   if j<4:
    b['bond'+str(j)+'_'+tag]=(ck.mesh(names[-1]+'_land'),'adh',j,(0,0,s),257+i)
    if j==2 and lock:
     m=axis_sleeve(10.,10.57,6.76,6.85,5.05)^rect(9.,11.,-6,6,*clamp(0,s*9))-rect(9.,11.,-2.79,2.79,-9,9)
     b['bondLip_'+tag]=(m,'adh',j,(0,0,s),257+i)
   else:
    pad=ck.mesh('pad4_'+str(17+i))
    b['pulp_'+tag]=(pad,'rubber',4,(0,0,s),257+i)
    if lock:
     m=arm8(s)
     rows.append([tag,'ARM5',m.volume(),(m-a).volume(),patch(ck.t['ARM5_drive'],2,s*1.24).intersection(patch(asmesh(m),2,s*1.24)).area])
     b['bondTip_'+tag]=(m,'adh',j,(0,0,s),257+i)
     a-=m
   b[nm]=(a,'skin',j,(0,0,s),257+i)
 return ck,gr,b,rows
def core8(ck):return [n for n in ck.t if not n.startswith(('case2','case3','case4','lid','skin','pad4'))]
def describe():
 ck,gr,b,rows=assembly8()
 print('tip',rows,flush=True)
 for n,(m,k,g,d,st) in b.items():
  ref=max(solid(S[g]).decompose(),key=lambda z:z.volume()) if n[:4]!='pulp'else solid(S[5])
  print(n,d,st,m.status(),stats(m),(m-ref).volume(),flush=True)
  for r in core8(ck)+[a for a in b if a<n]:
   mm=ck.mesh(r) if r in ck.t else b[r][0]
   if near(np.array(m.bounding_box()).reshape(2,3),np.array(mm.bounding_box()).reshape(2,3))<=1.e-7:continue
   if mm.is_empty():continue
   vol=(m^mm).volume()
   if vol>1.e-7:print('overlap',n,r,vol,flush=True)
if __name__=='__main__':describe()
