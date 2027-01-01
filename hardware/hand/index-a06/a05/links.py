def links(h):
 box,y,fuse,put,omit=h.box,h.cyly,h.fuse,h.put,h.omit
 for n,cx,cz,k,lo,hi,face in [('L3',0.,0,1,-7.62,-6.42,-6.28),('L4',37.6,0,3,-7.40,-6.44,-6.30),('L5',67.1,0,4,-7.38,-6.42,-6.30),('L2',-14.5,-1.2,1,-7.64,-6.47,-6.31)]:
  def tr(s):
   if n=='L3':s=s.rotate((0,0,0),(1,0,0),90)
   return s.translate((cx,0,cz))
  def post(r,start,end):return y(0,0,start,end,r)
  shaft=fuse(post(.94,-7.80,2.2 if n=='L2' else 7.8),post(1.85,lo,hi))
  omit.add(n+'_output' if n!='L2'else 'MCP_L2')
  put(n+'_keyshaft','shaft',k,tr(shaft),'joint')

  if n in ['L4','L5']:
   arm=box(.20,7.6,lo+.34,hi,-1.24,1.24).cut(post(1.85,lo-.2,hi+.2))
   if n=='L4':
    arm=fuse(arm,box(7.50,12.58,-6.88,-5.9,-1.24,1.24),box(12.45,15.9,-6.86,-5.65,-1.24,1.24))
    arm=arm.cut(h.cylx(12.47,16.3,6.34)).cut(box(12.40,13.77,-6.60,-5.,-2,2))
   else:
    arm=fuse(arm,box(7.42,8.89,-6.9,-6.36,-1.12,1.12),box(8.1,8.89,-6.84,-6.28,-1.24,1.24))
   put('ARM'+n[-1]+'_drive','fork',k,tr(arm),'joint')
 # yoke between L2 and lateral axis
 link=fuse(box(-14.5,-5.25,-7.57,-6.56,-3.88,-1.40),box(-5.96,-5.25,-7.57,-6.56,-7.45,-1.8),box(-5.96,-5.25,-6.6,.93,-7.45,-6.53),box(-5.9,-.2,-1.14,1.14,-7.45,-6.53))
 link=link.cut(y(-14.5,-1.2,-8.,-6.,1.85)).cut(h.cq.Solid.makeCylinder(1.85,3.,(0,0,-8.5),h.Z))
 put('ARM2_elbow','fork',1,link,'joint')
 l2=y(-14.5,-1.2,-4.09,-2.47,1.93,.958)
 put('MCP_bushing','bush',0,l2)
 for j,(a,b)in enumerate([(-4.35,-4.12),(-2.44,-2.20)]):put('MCP_stop'+str(j),'fix',1,y(-14.5,-1.2,a,b,1.35,.94),'joint')
 beam=box(-31,-14.5,-3.73,-3.05,-2.35,-.05).cut(y(-31,-1.2,-4.,-3.,2.58)).cut(y(-14.5,-1.2,-4.2,-2.4,1.93))
 put('MCP_rail','frame',0,beam)
