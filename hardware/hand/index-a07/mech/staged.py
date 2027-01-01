from cofeed import *
import validate
import cofeed_validate as coppercheck
oldtest=validate.test
oldfit=validate.special
def revised(a,b,i):
 if (a,b)==('L5_barrel0','ARM4_drive'):return 'arc'
 return oldfit(a.replace('g5@',''),b.replace('g5@',''),i)
def shift(d,h,offset=False):
 d=d.copy()
 if 'jig_offset'in d:
  key=d['jig_offset']['names'];dx=d['jig_offset']['mm']
  def apply(n):
   if n not in key and not n.startswith('X5_'):return n
   a='g5@'+n
   if a not in M:M[a]=mesh(n).copy().apply_translation(dx)
   return a
  for x in ['moving','fixed']:d[x]=[apply(n)for n in d[x]]
 if d['label']=='distal preform':h=.025
 if d['label'].startswith('close M5'):h=.005;offset=False
 return oldtest(d,h,offset)
if __name__=='__main__':
 use='--integral'in sys.argv
 preset(use)
 name='cofeed'+('-integral'if use else '')+'-staged'
 r=json.load(open('sequence-'+name+'.json'))
 z=np.load('../shell7.npz')
 for n in ['feed_motor','feed_signal']:Z[n]=z
 validate.special=revised;coppercheck.test=shift
 result=[];hits=[]
 for d in r:
  if d['path']=='preformed':continue
  ff,nc,n=shift(d,.1,True)
  failed=[a for a in ff if a[-1] in ('blocked','unresolved')]
  if failed:print(d['id'],failed,flush=True)
  result.append([d['id'],d['label'],len(d['moving']),len(d['fixed']),n,nc,len(ff),len(failed)])
  hits+=ff
 print('staged',len(result),'samples',sum(t[4]for t in result),'pair poses',sum(t[5]for t in result),'failed',sum(bool(t[-1])for t in result),Counter(a[-1]for a in hits),flush=True)
 dumpcsv(name+'.csv','id step moving fixed poses bbox_pairs contacts failures',result)
 dumpcsv(name+'-pairs.csv','id moving installed hit_positions low high max_mm3 at_mm flag',hits)
 coppercheck.copper(r,name)
