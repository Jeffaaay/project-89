from press import *
def link(job):
 gap,e,*extra=job
 code,delta,mu=extra or (8,0.,.3)
 if code==-2:
  z=run((code,gap),0.,None,e,F=.8)
  k=np.argmax(z[:,19])if z[:,19].max()else len(z)-1
  u=z[120000:,1].reshape(5,50000);hits=(u.max(1)>=9.7)&(u.max(1)<=10.5)&((u>=9.7).sum(1)>=2000)&(u[:,47000:].max(1)<=.5)
  return [gap,e,int(not z[k,19] and all(hits)),z[k,19],z[k,20],z[k,0]if z[k,19]else '',np.degrees(z[k,3])if z[k,19]else '',z[:k+1,1].max(),'','','',z[:k+1,16].max(),abs(z[:k+1,7:11]).max(),z[:k+1,30].max(),code,delta,mu,z[:k+1,18].max()]
 z=run((code,gap),delta,mu,e)
 i=np.flatnonzero(z[:,19]);k=i[0] if len(i)else len(z)-1
 h=z[380000:480000]
 lo=h[:,18].reshape(-1,4000).mean(1).min();hi=h[:,18].reshape(-1,4000).mean(1).max()
 ok=int(not len(i)and lo>=3 and hi<=3.5 and h[:,1].min()>=9.7 and z[:,1].max()<=10.5 and z[-12000:,1].max()<.5 and z[:,16].max()<.00001 and z[:,30].max()<1e-10 and z[-1,20]==1675)
 return [gap,e,ok,z[k,19],z[k,20],z[k,0] if len(i)else '',np.degrees(z[k,3]) if len(i)else '',max(z[:k+1,1]),h[:,1].min() if not len(i)else '',lo if not len(i)else '',hi if not len(i)else '',z[:k+1,16].max(),abs(z[:k+1,7:11]).max(),z[:k+1,30].max(),code,delta,mu,z[:k+1,18].max()]
if __name__=='__main__':
 mixed='mixed'in sys.argv
 cases=list(product([.010,.020],[.30,.45,.65],[9,10],[-.1,.1],[.3,.15,.7]))+[(g,.65,-2,0.,None)for g in [0.,.01,.02,.03,.112,.184]]if mixed else list(product([0.,.010,.020,.030,.040,.060,.112,.184],[.30,.45,.65]))
 with Pool(10,initializer=init)as pool,(P/('mixed.csv' if mixed else 'link.csv')).open('w',newline='')as fp:
  w=csv.writer(fp);w.writerow('total_clearance_mm eta pass fault valid first_fault_s joint_deg maxdepth_mm holdminimum_mm min10_N max10_N shellpeak_N Ipk_A maxerr code dz_mm mu peak_N'.split())
  for row in pool.imap(link,cases):
   w.writerow(row);fp.flush()
