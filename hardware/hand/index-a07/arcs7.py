from close7 import *
ck,g=assembled()
rows=[]
for j,(lo,hi) in enumerate([(-60,90),(-40,40),(-60,120),(-60,90)]):
 raw=solid(S[j]); nextpart=max(solid(S[j+1]).decompose(),key=lambda a:a.volume())
 if j==3:nextpart=nextpart+solid(S[5])
 left=raw if not j else (ck.mesh('skin%d_0'%j)+ck.mesh('skin%d_1'%j))
 right=ck.mesh('skin%d_0'%(j+1))+ck.mesh('skin%d_1'%(j+1))
 if j==3:right=right+solid(S[5])+ck.mesh('case4_forkSocket')
 for deg in np.arange(lo,hi+1):
  x=np.zeros(4);x[j]=deg
  tt=frames(x)[j+1][:3]
  h=raw^nextpart.transform(tt)
  b=left^right.transform(tt)
  if j==3:
   ht=h-rect(56,78,5.999,6.001,-10,10)
   bt=b-rect(56,78,5.999,6.001,-10,10)
  elif j==0:
   seam=rect(-27,-6,-5.201,-5.199,-14,14)+rect(-27,-6,6.799,6.801,-14,14)
   ht=h-seam;bt=b-seam
  else:ht=h;bt=b
  rows.append([j+2,deg,h.volume(),b.volume(),ht.volume(),bt.volume()])
 z=np.asarray([r for r in rows if r[0]==j+2])
 print('joint',j+2,len(z),'counts',(z[:,2:]>1.e-7).sum(0),'bounds',z[:,2:].max(0),[(int(k[1]),round(k[5],6)) for k in z if k[5]>1.e-7][:14],flush=True)
with open('arcs.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['joint','deg','stock','sample','stock_away_from_seat','sample_away_from_seat']);w.writerows(rows)
