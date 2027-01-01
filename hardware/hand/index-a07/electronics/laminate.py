from board import *
from export import tags
from dc import save
def bill():
 rows=[]
 for name in tags:
  b=Board.load(name);isbench=name=='BENCH';cu=.035 if isbench else .018
  bore=len(b.vias)*math.pi*(b.drill*.5)**2
  ar=b.outline.area-bore
  sides=[]
  for side in ['F','B']:
   mix=unary_union([p['p']for n,p in b.geom() if p['l'] in (side,'*')])
   sides.append(mix.area-bore)
  core=(b.t-2*cu)*ar
  holewall=len(b.vias)*math.pi*b.drill*(.018 if isbench else .012)*(b.t-2*cu)
  C=(sum(sides)*cu+holewall)*8.96
  avoid=holewall
  m0=(core-avoid)*1.85
  sh=(2*ar-sum(sides))*cu*1.25
  rows.append(dict(board=name,plan_mm2=ar,copper_front_mm2=sides[0],copper_back_mm2=sides[1],Cu_mg=C,glass_epoxy_mg=m0,resin_fill_mg=sh,subtotal_mg=C+m0+sh,upper_if_t_is_laminate_mg=b.t*ar*1.85+C))
 save('laminate',rows)
 print('in finger',sum(x['subtotal_mg']for x in rows[:-1]),'bench',rows[-1]['subtotal_mg'])
if __name__=='__main__':bill()
