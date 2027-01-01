from joint7 import *
import itertools
import fcl
import manifold3d as md
def foil(k,q=0,N=720):
 p,u,v=strip(k,q,N)
 for n,l,a,W,off,w in leads(k):
  y=.015 if l=='P' else -.015
  ctr=p+u*a+y*v
  ctr[0]=ctr[1]+basis(k)[1]*(.05 if y>0 else .12)
  ctr[-1]=ctr[-2]+(.05 if y<0 else .12)*(rot(q if k==3 else -q)@[0,1])@basis(k)[:2]
  yield n,mesh(ctr,u*(W*.5),v*.009)
def term(k,o):
 x,t,face,z=notes(k,o)
 for n,l,a,W,off,w in leads(k):
  y=(.015 if l=='P' else -.015)*(-1 if o else 1)
  v=.6+z*off
  c=a+centers[k]
  cf=face+z*(.015 if l=='P' else -.015)
  a0=.026 if y>0 else .092
  layer=x+(.166 if y>0 else .084)
  r=w*.5;h=.015
  via=b(k,x+y,layer,a0-h,a0+h,c-r,c+r)
  rise=b(k,layer-.009,layer+.009,min(a0-h,v-r),max(a0+h,v+r),c-r,c+r)
  across=b(k,layer-.009,layer+.009,v-r,v+r,c,cf)
  out=b(k,t,layer,v-r,v+r,cf-.009,cf+.009)
  L=abs(layer-(x+y))+abs(a0-v)+abs(c-cf)+abs(t-layer)
  R=(abs(layer-(x+y))/w/(2*h)+(abs(a0-v)+abs(c-cf)+abs(t-layer))/w/.018)*1.72e-5
  m=combine(via,rise,across,out)
  assert m.is_volume and m.body_count==1,(n,m.body_count)
  yield n,m,L,R
def model():
 z={};rows=[]
 for k in centers:
  foils=dict(foil(k))
  a,b=[{n:(m,L,R)for n,m,L,R in term(k,o)}for o in [0,1]]
  for n,l,off,W,f,w in leads(k):
   s=foils[n]
   z[f'F{k}_spiral_{n}']=(k-2,'cu'+l,s)
   z[f'F{k}_in_{n}']=(k-2,'cu'+l,a[n][0])
   z[f'F{k}_out_{n}']=(k-1,'cu'+l,b[n][0])
   L=s.volume/(W*.018)
   R=L/W/.018*1.72e-5
   rows.append([k,n,l,W,w,L,a[n][1],b[n][1],R,a[n][2],b[n][2],R+a[n][2]+b[n][2],s.volume+a[n][0].volume+b[n][0].volume])
 return z,rows
def check(z):
 from local7 import fm,obj,solid,gap,nearby,table
 checkrows=[]
 for k in centers:
  mesh0={n:g[2]for n,g in z.items()if n.startswith('F'+str(k)+'_')}
  O={n:obj(fm(m))for n,m in mesh0.items()}
  V={n:solid(m)for n,m in mesh0.items()}
  for a,b in itertools.combinations(mesh0,2):
   if nearby(mesh0[a].bounds,mesh0[b].bounds)<-.046:continue
   same=a.split('_')[-1]==b.split('_')[-1]
   d=gap(O[a],O[b])
   v=(V[a]^V[b]).volume()if d<1.e-5 else 0.
   ok=bool(v>1.e-8)if same else d>.01199
   if not ok:print(a,b,d,v,same,flush=True)
   checkrows.append([k,a,b,int(same),d,v,int(ok)])
  print(k,len(O),len(checkrows),sum(r[-1]==0 for r in checkrows),flush=True)
 table('contacts7.csv','joint a b same gap_mm overlap_mm3 ok',checkrows)
 print('matched',sum(r[3]for r in checkrows),'min',min(r[4]for r in checkrows if not r[3]))
if __name__=='__main__':
 z,rows=model();write7('copper',z)
 from local7 import table
 table('resistance7.csv','joint net layer free_width fixed_width foil_mm in_mm out_mm foil_ohm in_ohm out_ohm all_ohm gross_cu_mm3',rows)
 check(z)
