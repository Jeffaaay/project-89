from anchor import *
def sweep():
 a=init();m=delta(a,take())
 names=[k for k in a.ints+a.added if (a.gr[k]if k in a.ints else a.parts[k][2])!=0 or 'spiral'in k]
 ids=np.array([a.gr[k]if k in a.ints else a.parts[k][2] for k in names]);arr=np.array([a.bb[k]for k in names])
 c=arr.mean(axis=1);e=np.ptp(arr,axis=1)/2;rows=[];hits=[]
 for n,s in m.items():a.attach(n,s)
 for ix,q in enumerate(f.samples()):
  frames=f.frames(q)[ids];R=frames[:,:3,:3];p=frames[:,:3,3]
  for j in (2,3,4):
   n='F%d_spiral'%j;k=names.index(n)
   t=f.j7.spiral(j,q[j-2],N=360)
   c[k]=t.bounds.mean(axis=0);e[k]=t.extents/2;a.T[n]=f.fm(t);a.shape[n]=f.solid(t)
  y=(R@c[:,:,None])[:,:,0]+p;r=(abs(R)@e[:,:,None])[:,:,0]
  dmin=1.5;sel='';count=0
  for n in m:
   center=a.bb[n].mean(axis=0);radius=a.bb[n][1]-center
   tests=np.max(abs(y-center)-r-radius,axis=1)
   for j in np.flatnonzero(tests<1.5):
    count+=1;k=names[j];d=f.gap(a.obj(n),f.obj(a.T[k],p[j],R[j]))
    if d<dmin:dmin=d;sel=k+' '+n
    if d<1e-7:
     v=vol(m[n]^a.shape[k].transform(frames[j,:3]))
     if v>1e-7:hits.append([ix,n,k,v])
  rows.append([ix,*q,len(names)*len(m),count,dmin,sel])
 print('pose',len(rows),sum(x[5]for x in rows),sum(x[6]for x in rows),min(x[-2]for x in rows),hits[:3])
 save('motion','index q2 q3 q4 q5 pairs tested min_mm_capped_1p5 peer',rows)
 save('motion_fail','index part peer volume_mm3',hits)
if __name__=='__main__':sweep()
