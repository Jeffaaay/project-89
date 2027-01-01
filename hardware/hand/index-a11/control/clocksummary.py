"""Check alignment and separate paired change into a clock-only step and sensor-interface step."""
from summary import *
if __name__=='__main__':
 rows=read(P/'grid.csv');g=read(P/'clockgrid.csv')
 ref={key(r):r for r in rows if r['mode']=='ideal'}
 new={key(r):r for r in rows if r['mode']=='C11'}
 mid={key(r):r for r in g}
 assert len(g)==112 and len(mid)==112 and mid.keys()==ref.keys()==new.keys()
 examples=read(P/'clock_cases.csv')
 for r in examples[1:]:assert r==mid[key(r)]
 out=[];summary=[];worst=[]
 metrics=['pass','min_depth_mm','max_depth_mm','max_return_mm','min_bottom_ms','peak_N','W']
 for k in sorted(mid):
  a,b,c=ref[k],mid[k],new[k]
  entry={k:b[k]for k in ('load_N','bias_deg','T_C','eta','delay_ms')}
  for col in metrics:
   x,y,z=[float(r[col])for r in (a,b,c)]
   entry.update({col+'_A10':x,col+'_same_clock':y,col+'_C11':z,col+'_clock_change':round(y-x,8),col+'_sensor_change':round(z-y,8)})
  out.append(entry)
 emit('clockpaired.csv',out)
 for f in [.50,.6,.65,.7,.75,.8,3.,'light']:
  for n,d in [('ideal',ref),('clock',mid),('C11',new)]:
   group=[v for k,v in d.items()if (k[0]<1 if f=='light' else k[0]==f)]
   case=lambda r:'/'.join(map(str,key(r)))
   stat=lambda col,fn:max(group,key=lambda r:fn*float(r[col]))
   s=dict(mode=n,load_N=f,groups=len(group),n=5*len(group),passed=sum(int(r['pass'])for r in group),
    max_peak_N=stat('peak_N',1)['peak_N'],median_peak_N=median(float(r['peak_N'])for r in group),max_return_mm=stat('max_return_mm',1)['max_return_mm'],
    shortest_ms=stat('min_bottom_ms',-1)['min_bottom_ms'],max_depth_mm=stat('max_depth_mm',1)['max_depth_mm'],min_depth_mm=stat('min_depth_mm',-1)['min_depth_mm'],median_W=median(float(r['W'])for r in group),
    worst_force_case=case(stat('peak_N',1)),worst_return_case=case(stat('max_return_mm',1)))
   summary.append(s)
   if f=='light' or f==3.:print(s)
 emit('clocksummary.csv',summary)
 for col in metrics:
  for step in ('clock','sensor'):
   key0=col+'_'+step+'_change'
   data=[row for row in out if float(row['load_N'])<1]
   x=[r[key0]for r in data]
   t=max(data,key=lambda r:abs(r[key0]))
   worst.append(dict(metric=col,step=step,n=len(x),increased=sum(n>0 for n in x),decreased=sum(n<0 for n in x),unchanged=x.count(0),min=min(x),max=max(x),median_absolute=median(map(abs,x)),abs_max_case='/'.join(map(str,key(t)))))
 emit('clockdelta.csv',worst)
