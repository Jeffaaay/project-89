"""Check two-segment approach to each target from straight; angle sampling, not CCD."""
from neighbours import *
def go(which,job=0,jobs=1):
 q=np.loadtxt(D/(which+'.csv'),delimiter=',',skiprows=1)
 @lru_cache(None)
 def park(v):
  m,ds=middle(v)
  return min(closest(rest['index'],m)[0],ds)
 @lru_cache(None)
 def stage(v):
  return min(park(x) for x in np.linspace(0,v,int(abs(v)*2)+1))
 def route(idx,a,nom):
  def samplepath(h):
   return [index.pose(a*x) for x in np.linspace(0,1,max(1,int(np.ceil(abs(a).max()/h)))+1)]
  def touch(path,v,early):
   m=middle(v)[0]
   d=stage(v)
   for j,y in enumerate(path):
    if d<.2 and early:break
    d=min(d,closest(y,m,d)[0])
   return d
  initial=samplepath(2.)
  b=touch(initial,0,False)
  def othergap(pl):
   return min(closest(y,rest[n])[0]for n in other for y in pl)
  g=othergap(initial)
  if min(b,g)>=.2:return [idx,*a,nom,b,g,0,b,g,len(initial),2.,0]
  fine=samplepath(.5)
  h=othergap(fine)
  fixed=touch(fine,0,False)
  for v in [0]+[s*i for i in range(5,56,5)for s in (1,-1)]:
   if stage(v)<.2 or h<.2:continue
   d=touch(fine,v,True)
   if d>=.2:return [idx,*a,nom,fixed,g,v,d,h,len(fine)+2*abs(v),.5,0]
  return [idx,*a,nom,fixed,g,0,fixed,h,len(fine),.5,1]
 rr=[]
 for n,p in enumerate(q):
  if n%jobs!=job:continue
  rr.append(route(n,p[1:5],p[5]))
  if n%100<jobs:print(n,len(rr),flush=True)
 data=np.array(rr)
 save(which+'_path'+str(job),'i flex side pip dip end_mid fixed_path other_path mid_deg after_path other_fine samples step_deg fail',rr)
 print('touch',sum(data[:,6]<1e-7),'close',sum(data[:,6]<.2),'fails',sum(data[:,-1]),'largest',abs(data[:,8]).max(),'count',sum(data[:,11]))
if __name__=='__main__':go(sys.argv[1],*map(int,sys.argv[2:]))
