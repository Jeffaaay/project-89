from validate import *
def location(n):
 l=bb(n);return l.mean(axis=0)
def press(n,axis,inner,outer,length=28,extra=0):
 g=np.argmax(abs(axis));v=np.array(axis,float)
 o=location(n);o[g]=bb(n)[int(axis[g]>0),g]+extra*v[g]
 q=md.Manifold.cylinder(length,outer,circular_segments=144)
 if inner:q-=md.Manifold.cylinder(length+2,inner,circular_segments=144).translate((0,0,-1))
 a=v;b=np.eye(3)[(g+1)%3];c=np.cross(a,b)
 t=q.transform(np.column_stack((b,c,a,o))).to_mesh64()
 return tm.Trimesh(t.vert_properties[:,:3],t.tri_verts)
def case(label,n,obs,st,ri,ro,seqid,extra=0):
 d=np.array(st,float);v=d/np.linalg.norm(d)
 name='tool_'+str(len(rows))
 M[name]=press(n,v,ri,ro,extra=extra)
 q=bb(name);w=[]
 for b in obs:
  if b==n:continue
  c=bb(b)
  if (np.minimum(q[1],c[1])-np.maximum(q[0],c[0])).min()<-5.:continue
  z=gap(obj(name),obj(b))
  w.append((z,b))
 z,b=min(w,default=(None,''))
 rows.append([seqid,label,n,*v,ri*2,ro*2,len(obs),z,b,int(z is not None and z<1.e-6)])
def fixture(r):
 for d in r:
  if d['path']=='preformed':continue
  n=d['moving'][0];k=n.split('_')[1];big=n.startswith('L1')
  dims={'raceA':(2.025,2.10)if big else(.78,.89),'raceB':(2.025,2.10)if big else(.78,.89),'collar1':(.58,.98),'stop0':(.995,1.28),'stop1':(.995,1.28),'stopA':(.995,1.28),'stopB':(.995,1.28),'spur':(.585,1.34),'frontBearing':(3.38,3.81)if big else(1.95,2.43),'rearBearing':(3.38,3.81)if big else(1.95,2.43),'support1':(1.08,1.39),'support2':(1.08,1.39),'seat0':(1.35,2.03),'seat1':(1.35,2.03),'outputSeatA':(1.35,2.03),'bushing':(1.29,1.84)}
  if k in dims:
   ri,ro=dims[k]
   case('active',n,d['fixed'],d['start'],ri,ro,d['id'])
   case('wrong_side',n,d['fixed'],np.negative(d['start']),ri,ro,d['id'])
   if k in ('stop1','stop0','collar1','stopA','stopB','raceA','raceB'):
    case('solid_punch',n,d['fixed'],d['start'],0.,ro,d['id'])
  if d['path'].startswith('form'):
   pin=next(a for a in d['moving'] if a.startswith('Rivet'))
   for sign in (-1,1):case('swage',pin,d['fixed']+d['moving'],[0,sign,0],0.,.825,d['id'],.13*(.72/.522)**2-.13 if sign==1 and d['path']=='form_inside'else 0)
 # Each upright tab is rolled from the free side; only a simple straight access envelope is claimed.
 for d in r:
  if d['label']!='joint sensor onto ledge':continue
  for b in d['fixed']:
   if '_Tcap' not in b:continue
   case('tab_tip',b,d['fixed']+d['moving'],d['start'],0.,.27,d['id'])
 dumpcsv(('cofeed-integral-'if '--integral' in sys.argv and '--cofeed' in sys.argv else 'integral-' if '--integral' in sys.argv else 'cofeed-' if '--cofeed' in sys.argv else '')+'access.csv','id test target dir_x dir_y dir_z tool_ID_mm tool_OD_mm obs_count nearest_mm obstacle blocked',rows)
 print(Counter((r[1],r[-1])for r in rows))
 print('bad',[(u[2],u[-2])for u in rows if u[1] in ('active','swage','tab_tip') and u[-1]])
 print('min',min((w[-3],w[-2],w[2]) for w in rows if w[1] in ('active','swage','tab_tip')and w[-3]!=None))
def adversarial(r):
 checks=[];rework=[]
 def one(label,a,b,d,dist,h=.1):
  v=np.array(d,float);v/=np.linalg.norm(v)
  mx=(0.,'','',0.);bad=0;poses=np.linspace(0,dist,1+int(np.ceil(dist/h)))
  for x in poses:
   hit=False
   for n in a:
    if V(n).is_empty():continue
    for m in b:
     if V(m).is_empty():continue
     u=bb(n)+v*x;w=bb(m)
     if np.min(np.minimum(u[1],w[1])-np.maximum(u[0],w[0]))<1.e-7: continue
     volume=(V(n).translate(v*x)^V(m)).volume()
     if volume>1.e-7:
      hit=True;mx=max(mx,(volume,n,m,x))
   bad+=int(hit)
  checks.append([label,' '.join(a),' '.join(b),*v,len(poses),bad,*mx])
 for i in [1,3,4,5]:
  p='L'+str(i)+'_';v=[1 if i==3 else -1,0,0]
  one('spur_after_closed', [p+'worm'],[p+'support2',p+'endBridge'],np.negative(v),7.)
  one('rotor_magnet_early',[p+'backPilot',p+'rearBearing'],[p+('tailHub' if i==1 else 'magNew')],v,6.)
  one('shaft_offset_25um',[p+('output' if i==1 else 'keyshaft')],[p+('outputSeatA' if i==1 else 'seat1')],[1,0,0],.025,.005)
  if i!=1:
   one('closed_caps_before_sensor',[p+'jointPCB'],['X'+str(i)+'_Tcap0','X'+str(i)+'_Tcap1'],[0,0,1]if i==3 else [0,1,0],.9,.05)
   one('remove_shaft_before_stop',[p+'keyshaft'],[p+'stop1'],[0,0,1]if i==3 else [0,1,0],14,.1)
   one('bearing_preclosed',[p+'driver'],[p+'frontBearing'],v,5.)
 for i in [0,1]:
  one('preformed_rivet',['Rivet_'+str(i)],['PALM_302'],[0,-1,0],2,.05)
 one('magnet_late',['T2_mag'],['X2_tail'],[0,1,0],2,.025)
 one('cassette_after_elbow',['Cover2_1','F2_spiral'],['ARM2_elbow'],[0,-1,0],6,.1)
 one('cassette_L3_after_neck',['Cover3_0','F3_spiral'],['P_L3_in'],[0,0,1],6,.1)
 one('cassette_L4_after_neck',['Cover4_1','F4_spiral'],['P_L4_out'],[0,1,0],6,.1)
 for k,axis in [('3',[0,0,1]),('4',[0,1,0])]:
  one('remove_cassette_after_bridges',['Cover'+k+'_0','Cover'+k+'_1','F'+k+'_spiral'],['L'+k+'_keyshaft','L'+k+'_seat1'],axis,6,.1)
 dumpcsv('bad-order.csv','test moved context x y z poses interfered maximum_mm3 worst_a worst_b at_mm',checks)
 print('expect blocked',[(a[0],a[1])for a in checks if a[7]==0])
if __name__=='__main__':
 rows=[]
 if '--integral' in sys.argv:
  from integral import alter
  fixture(alter())
 else:
  full();r=steps();fixture(r);adversarial(r)
