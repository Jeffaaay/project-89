from net7 import *
from shapely.affinity import translate
def cases():
 e=json.load(open(D.parent/'electronics/endpoints.json'))
 seq=json.load(open(D.parent/'mech/sequence-cofeed.json'))
 cu={**load('busCu'),**load('tailCu')}
 for board in ['M1','M3','M4','M5','T3','T4','T5']:
  i=int(board[1])
  body={'M1':'L1_palmPCB','M3':'C_card0','M4':'C_card1','M5':'L5_board'}.get(board,'L'+str(i)+'_jointPCB')
  P=e[board]
  for connector in (['J1','J2']if board[0]=='M'and i!=1 else['J1']):
   name=('X'+str(i)+'_tail'if connector=='J2'or board[0]=='T'else{'M1':'B0_palm_pad','M3':'B2_in_pad','M4':'B2_out_pad','M5':'B3_out_pad'}[board])
   r=next(r for r in seq if name in r['moving'] and body in r['fixed'] or name in r['fixed']and body in r['moving'])
   d=np.array(r['start'])*(1 if name in r['moving']else -1)
   pads={};leads={}
   for j,b in P['pads'].items():
    if not j.startswith(connector+'.'):continue
    n=b['net'];angle=b['deg'];w,h=b['wh'];R=Rotation.from_euler('z',angle,degrees=True).as_matrix()[:2,:2]
    plane=np.array(b['xyz']);axis=np.argmax(abs(np.array(P['N'])))
    pts=np.array([[-w,-h],[w,-h],[w,h],[-w,h]])*.5@R.T
    polygon=pts@np.array([P['u'],P['v']])+plane
    pads[n]=sh.Polygon(polygon[:,[j for j in range(3)if j!=axis]])
    leads[n]=patch(cu[name+'_'+n],axis,plane[axis])
   yield board,connector,r['id'],d,axis,pads,leads
def test(pads,leads,h):
 valid=0;strong=0;wrong=[];minimum=10.
 for n,o in leads.items():
  p=translate(o,*h)
  v=p.intersection(pads[n]).area
  cv=o.intersection(pads[n]).area
  valid+=int(v>1.e-8);strong+=int(v>cv*.5-1e-8);minimum=min(minimum,v)
  for m,k in pads.items():
   if m!=n and p.intersects(k) and p.intersection(k).area>1.e-8:wrong.append(n+'-'+m)
 return [len(pads),valid,strong,minimum,len(wrong),' '.join(wrong)]
def go():
 rows=[];offs=[]
 for board,con,r,d,axis,pads,leads in cases():
  g=np.delete(d,axis)
  if np.linalg.norm(g)>1.e-8:
   for off in np.arange(0.,np.linalg.norm(g)+.0001,.025):
    h=off*g/np.linalg.norm(g)
    # Since J1 spans less than 3 mm, no contact beyond first 4 mm of travel.
    if off>4.000001:break
    rows.append([board,con,r,*d,off,*test(pads,leads,h)])
  else:rows.append([board,con,r,*d,0.,*test(pads,leads,[0,0])])
  p=[r for r in rows if r[0]==board and r[1]==con]
  print(board,con,r,d,len(p),sum(t[-2]>0 for t in p),max(t[-2] for t in p),max((t[6]for t in p if t[-2]>0),default=0))
  for delta in [0,.01,.015,.025,.04,.05,.06,.075,.1,.125]:
   for a,b in list(itertools.product([-1,0,1],repeat=2)):
    if not (a or b)and delta>0 or delta==0 and(a or b):continue
    offs.append([board,con,r,delta,a,b,*test(pads,leads,[delta*a,delta*b])])
 table('lapinsert.csv','board connector op relX relY relZ offset nets contact half area_min_mm2 wrong which',rows)
 table('lapregister.csv','board connector op delta sign1 sign2 nets contact half area_min_mm2 wrong which',offs)
 for delta in [0,.01,.015,.025,.04,.05,.06,.075,.1,.125]:
  rows=[r for r in offs if r[3]==delta]
  print('offset',delta,[sum(r[j] for r in rows)for j in [6,7,8,10]],min(r[9]for r in rows))
if __name__=='__main__':go()
