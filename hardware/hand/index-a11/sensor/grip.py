from anchor import *
def lower(u):
 return int(u['id'])<59
def slide(a,u,n,others,sign=1):
 d=np.array(u['start'])*sign
 if np.linalg.norm(d)>0:a.plate(n,d/np.linalg.norm(d),others,.025,np.linalg.norm(d),u['id'])
def jig(a,prefix,x,w):
 x0,x1=x-w/2,x+w/2
 return {prefix+'top':f.rect(x0,x1,-2.91,-2.47,-.37,12),
         prefix+'bot':f.rect(x0,x1,-2.91,-2.47,-14,-2.03)}
def run(a,mod,name,x,w):
 for k,m in mod.items():a.attach(k,m)
 fingers=jig(a,name,x,w)
 before=seq[49]['moving']
 after=seq[58]['moving']+seq[58]['fixed']
 a.bad=[];a.ticks=[]
 rows=[]
 for k,m in fingers.items():
  a.attach(k,m)
  d=np.array([0,0,1 if k.endswith('top')else -1])
  a.plate(k,d,before,.025,4.,'grasp')
  for j in (49,52,53,55,56,58):
   u=seq[j]
   if P in u['moving']:slide(a,u,k,u['fixed'])
   else:slide(a,u,k,u['moving'],-1)
  a.plate(k,d,after,.025,14.,'release')
  for b in after:
   if f.near(a.bb[k],a.bb[b])<-1.5:continue
   rows.append([k,b,gap(a,k,b),vol(m^a.shape[b]),max(area(m,a.shape[b]))if b==P else 0])
 print(name,a.bad,sorted(rows,key=lambda row: row[2])[:8],flush=True)
 return a.ticks,a.bad,rows
if __name__=='__main__':
 a=init();m=take();baseline={k:a.shape[k]for k in m};ticks=[];bad=[];peers=[]
 for mod,name,x,w in [(baseline,'baseline',-19.41,.42),(m,'wider',-20.535,1.2)]:
  t,b,r=run(a,mod,name,x,w)
  ticks+=t;bad+=b;peers+=r
 save('grip','stage part dx dy dz step n obstacles checked hits',ticks)
 save('grip_fail','stage part peer offset_mm volume_mm3',bad)
 save('grip_gap','part peer gap_mm overlap_mm3 area_mm2',peers)
