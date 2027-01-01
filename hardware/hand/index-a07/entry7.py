"""23 handoff lands and branches for root encoder. Uses the same termination geometry as the joint solver."""
from motion7 import *
import shapely as sh
from net7 import patch,parea,load
def rectbox(x,X,y,Y,z,Z):return rect(*sorted([x,X]),*sorted([y,Y]),*sorted([z,Z]))
def srect(x1,x2,y1,y2,z1,z2):
 return rectbox(x1,x2,y1,y2,z1,z2)
def make_entry():
 via={}
 def give(n,m):via[n]=asmesh(m)
 bp=load('busCu')
 for n,l,_,_,off,w in j7.leads(2):
  y=-8.75+(.015 if l=='P'else -.015);z=-.60+off
  give('Port_'+n,rect(-59.86,-53.48,y-.009,y+.009,z-w/2,z+w/2))
 give('Port_CS1',rect(-59.86,-53.48,-7.6975,-7.6025,-.3775,-.2825))
 # winding launch from a separate 3-way ribbon: pre-shift to clear the B0 pad
 for i,n in enumerate(('U1','V1','W1')):
  y=-8.34+i*.045;z=-2.44+i*.44
  x=-51.10
  target=-2.30+i*1.20
  path=[[-59.86,z],[-52.94,z],[-51.54,target],[x+.09,target]]
  p=sh.LineString(path).buffer(.086,cap_style=2)
  m=tm.creation.extrude_polygon(p,.018,engine='manifold')
  t=np.eye(4);t[:3,:3]=np.eye(3)[:,[0,2,1]];t[1,3]=y-.009
  give('Port_'+n,solid(m.apply_transform(t))+rect(x-.075,x+.075,y,-8.05,target-.063,target+.063))
 # top bridge around MCP_rail with a comb of plated pads making contact to surface tap
 contacts={'GND':-.99375,'3V3':-.88125,'SDA':-.20625,'SCL':-.09375}
 for i,n in enumerate(['SCL','SDA','GND','3V3']):
  z=contacts[n];x=-18.387+.078*i
  yz0=np.linspace(0,np.pi/2,20)
  bend=np.vstack(([-3.90,.019],np.c_[-3.27-.63*np.cos(yz0),-.14+.63*np.sin(yz0)][6:],np.c_[-1.45+.67*np.sin(yz0),-.18+.67*np.cos(yz0)],[-.78,-1.24]))
  bend=np.vstack(([-3.90,.019],[-3.88,.028],[-3.865,.049],np.c_[-3.27-.63*np.cos(yz0),-.14+.63*np.sin(yz0)][4:],np.c_[-1.45+.67*np.sin(yz0),-.18+.67*np.cos(yz0)],[-.78,-1.12]))
  path=strip(bend,x,.046,.018).transform(np.eye(4)[[2,0,1],:])
  # reserve local solder fillet at corner
  start=rect(x-.023,x+.023,-3.978,-3.9375,z-.022,z+.022)+rect(x-.023,x+.023,-3.977,-3.959,z-.005,.025)+rect(x-.023,x+.023,-3.977,-3.895,.014,.032)
  d=-1.56+i*.24
  path=strip(bend[:-1].tolist()+[[-.78,d]],x,.046,.018).transform(np.eye(4)[[2,0,1],:])
  path+=start+rect(x-.008,-16.17,-.789,-.771,d-.023,d+.023)+rect(-16.39,-16.18,-.78,-.74,d-.039,d+.039)
  give('Tap_'+n,path)
 return via
if __name__=='__main__':
 v=make_entry()
 ck,gr=model()
 b=load('busCu');feeds=ck.mesh('feed_signal')+ck.mesh('feed_motor')
 rows=[];err=[];gaps=[]
 for n,m in v.items():
  r=feeds if n.startswith('Port') else ck.mesh('X2_tail')
  out=solid(m)-r
  net=n.split('_')[-1]
  if net in ('U1','V1','W1'):
   area=parea(m,ck.t['L1_lead'+str('UVW'.index(net[0])+1)],1,-8.05)
  elif n.startswith('Tap'):
   area=parea(m,b['B0_tap_'+net],1,-3.9375)
   pad=next(o for o in json.load(open('electronics/endpoints.json'))['T2']['pads'].values() if o['net']==net)
   x,y,z=pad['xyz']
   mate=patch(m,1,-.74).intersection(sh.box(x-.21,z-.07,x+.21,z+.07)).area
   print('joint',net,'vs PCB',mate)
   if mate<1.e-6:err.append(n)
  else:area=parea(m,b['B0_palm_pad_'+net],0,-53.48)
  if not (m.is_volume and m.body_count==1 and out.volume()<1e-7 and area>1e-7):
   err.append(n);print('issue',n,m.body_count,out.volume(),np.round(out.bounding_box(),5),area)
  rows.append([n,m.body_count,area,out.volume()])
 for i,j in itertools.combinations(v,2):
  d=gap(obj(fm(v[i])),obj(fm(v[j])));gaps.append(d)
  if d<1e-6:err.append([i,j])
 with open('connections.csv','w',newline='')as f:
  w=csv.writer(f);w.writerow(['conductor','bodies','touch_mm2','excess_mm3']);w.writerows(rows)
 save7('connectorCu',v,dict.fromkeys(v,0),dict.fromkeys(v,'metal'))
 print(len(rows),len(gaps),min(gaps),'fail',err)
