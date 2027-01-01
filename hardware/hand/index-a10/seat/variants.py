from stress import *
def tests():
 ss=cases(.05,.5);f=design('twin',.027,.19)[1]
 rows=[]
 for ext in [.015,.020,.025,.030]:
  w=sh.union_all([p.buffer(ext,join_style=2)for p in P])
  for um in [0,10,15,20,25,30]:
   res=[stats(sh.intersection(new,translate(w,y,z)),f,ss)for y,z,_ in cases(.001*um,0)]
   summary={k:(sum if k in ['n','wrong','open','weak_old','weak_own']else max if k=='cross_mm2'else min)(w[k]for w in res)for k in res[0]}
   rows.append(dict(J1_mask_extra_mm=ext,bridge_um=round((.090-2*ext)*1000),shift_um=um,**summary))
 save('mask_margin',rows)
 proposed=(D/'M5.kicad_pcb').read_text().splitlines()
 start=next(i for i,t in enumerate(proposed)if '(fp_text reference "J1"'in t)
 count=0
 for i,line in enumerate(proposed):
  if i>start and line.startswith('(footprint'):break
  if i>start and line.startswith('(pad '):
   proposed[i]=line[:-1]+'(solder_mask_margin 0.030))';count+=1
 assert count==11
 (D/'M5_wider_test.kicad_pcb').write_text('\n'.join(proposed)+'\n')
 rows=[]
 for um in [0,1,2,3,5,8,10,15]:
  res=[]
  for x,y,_ in cases(.001*um,0):
   newf=[translate(f[i],x,y) if i<8 else f[i]for i in range(11)]
   res.append(stats(expose(new),newf,ss))
  summary={k:(sum if k in ['n','wrong','open','weak_old','weak_own']else max if k=='cross_mm2'else min)(w[k]for w in res)for k in res[0]}
  rows.append(dict(cap_error_um=um,**summary))
 save('cap_error',rows)
 rows=[]
 masks=expose(new)
 a,b,g,n=evalall(masks,f,ss)
 for i,net in enumerate(names):
  rows.append(dict(ref='J1.'+str(i+1),net=net,n=len(ss),old_nominal=S0[i],new_nominal=n[i],worst=a[:,i].min(),ratio_A09=a[:,i].min()/S0[i],ratio_new=a[:,i].min()/n[i],min_neighbor_gap=g[:,i].min(),n_open=sum(a[:,i]<1.e-9),n_cross=sum(b[:,i]>1.e-9)))
 save('eleven',rows)
if __name__=='__main__':tests()
