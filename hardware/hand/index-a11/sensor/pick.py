import json,numpy as np
import shapely as shp
from pathlib import Path
def search():
 p=Path(__file__).resolve().parents[2]/'A07/electronics'
 d=json.loads((p/'T2.json').read_text());b=json.loads((p/'endpoints.json').read_text())['T2']
 def pad(x,y,w,h,*_):return shp.box(x-w/2,y-h/2,x+w/2,y+h/2)
 obstacles=[pad(*r['xy'],*r['uvsize'])for r in b['parts'].values()]
 obstacles+=[pad(*r['xy'],*r['wh'])for r in b['pads'].values()]
 obstacles+=[shp.Point(*r['c']).buffer(.101)for r in d['vias']]
 obstacles+=[shp.LineString([r['a'],r['b']]).buffer(r['w']/2+.001)for r in d['tracks']if r['l']=='F']
 u=shp.union_all(obstacles)
 rows=[]
 for x in np.arange(.0,2.1,.025):
  for y in np.arange(-1.9,1.95,.025):
   r=np.hypot(x,y)
   if 1.5<r<2.2:rows.append([min(shp.Point(x*s,y*s).distance(u) for s in [-1.,1.]),x,y,r])
 return rows
if __name__=='__main__':print(max((min(u,r-1.51,2.19-r),u,x,y,r) for u,x,y,r in search()))
