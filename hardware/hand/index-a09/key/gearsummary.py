from gearaudit import out,median,csv,D
from itertools import groupby
def extend(data,h,name,rows):
 for f in ('.50-.80','0.5','0.6','0.65','0.7','0.75','0.8','3.0'):
  g=[r for r in rows if float(r['F_N'])<1] if f=='.50-.80' else [r for r in rows if r['F_N']==f]
  if not g:continue
  def val(k,fn=max):return fn(float(r[k])for r in g)
  def worst(k,fn=max):
   row=fn(g,key=lambda r:float(r[k]))
   return '/'.join(row[v]for v in ['case','F_N','bias_deg','temp','eff','lat'])
  weak=dict(policy=name,hz=h,F_N=f,groups=len(g),sweeps=sum(int(r['passes'])==5 for r in g),
   tests=5*len(g),ok=int(val('passes',sum)),first=int(val('first_ok',sum)),fail_down=int(val('fail_press',sum)),fail_return=int(val('fail_ret',sum)),min_mm=val('min_mm',min),max_mm=val('max_mm'),bottom_ms=val('bottom_ms',min),return_mm=val('return_mm'),peak_N=val('peak_N'),median_N=val('peak_N',median),pre_mm=val('pre_mm'),pre_N=val('pre_N'),other_N=val('max_other_N'),edge_mm=round(val('min_x_mm',min)-44.461913,6),Wmed=val('Wmean',median),Whigh=val('Wmean'),Jmed=median(float(r['Eprep_J'])+5*float(r['Wmean'])/int(h) for r in g),min_peak_case=worst('min_mm',min),max_force_case=worst('peak_N'),max_return_case=worst('return_mm'),least_ms_case=worst('bottom_ms',min))
  for fld in 'mlo mhi plo phi dlo dhi pk1_A pk3_A pk4_A pk5_A maxstep_deg'.split():weak[fld]=val(fld,min if fld.endswith('lo') else max)
  data.append(weak)
if __name__=='__main__':
 data=[]
 for (h,name),grp in groupby(csv.DictReader(open(D/'gear_hold.csv')),lambda r:(r['hz'],r['policy'])):
  g=list(grp)
  if len(g)==224:extend(data,h,name,g)
 extend(data,8,'mid_prior',[r for r in csv.DictReader(open(D/'gear_grid.csv'))if r['case']=='mid'])
 extend(data,8,'mid_best',list(csv.DictReader(open(D/'gear_midgrid.csv'))))
 out('summary',data)
 for row in data:
  if row['F_N']in('.50-.80','3.0'):print(*list(row.values())[:27])
