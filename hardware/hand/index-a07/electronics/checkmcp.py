from mcp import *
import sys, os, csv,itertools
if __name__=='__main__':
 from pathlib import Path
 sys.path.insert(0,str(D.parent));old=D
 import base7 as a
 os.chdir(old)
 orig={n:(a.M[n],int(i)) for n,i in zip(a.N,a.G)}
 other={n:(a.asmesh(s),g)for n,(_,g,_,s) in head().items()}
 allm={**orig,**other}
 F={n:a.fm(m)for n,(m,g) in allm.items()}
 b={n:(m.bounds.mean(axis=0),np.ptp(m.bounds,axis=0)/2)for n,(m,g) in allm.items()}
 hits=[];gaps=[]
 for theta in range(-60,91):
  H=a.frames([theta,0,0,0])
  V={}
  for n,(m,g)in allm.items():
   A=H[g,:3,:3];p=H[g,:3,3]
   c,r=b[n];V[n]=(A@c+p,abs(A)@r,a.obj(F[n],p,A))
  for n in other:
   if not n.startswith('T2') and theta!=0:continue
   for k in allm:
    if n==k or k in other and k<n:continue
    if allm[k][1]==allm[n][1] and theta!=0:continue
    c,r,s=V[n];d,t,u=V[k]
    if np.max(abs(c-d)-r-t)>.65:continue
    x=a.gap(s,u)
    if x>.65:continue
    y=0
    if x<1e-5:
     m,g=allm[n];l,h=allm[k];y=(a.solid(m).transform(H[g,:3,:])^a.solid(l).transform(H[h,:3,:])).volume()
    gaps.append([theta,n,k,x,y])
    if y>1e-6: hits.append(gaps[-1])
 with open('mcp_checks.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['MCP_deg','added','other','gap_mm','intersection_mm3']);w.writerows(gaps)
 print(len(gaps),'near',len(hits),'hits',hits[:10])
 print('pairs',set((i[1],i[2])for i in hits))
 print('gaps',sorted(set((round(x,5),n,k)for q,n,k,x,y in gaps if x>.00001))[:15])
