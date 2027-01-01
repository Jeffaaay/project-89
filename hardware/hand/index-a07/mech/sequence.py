from base import *
def load():
 delta=json.load(open('delta.json')); X=np.load('delta.npz')
 for row in delta:
  Z[row[0]]=X;parts[row[0]]=row
def steps(wire=True):
 active={n:[n]for n in parts};records=[]
 if wire:
  active.update({n:[n]for n in Z if n.startswith(('F','P_','Cover','B1_neck'))})
 def put(a,b,d,label,kind='slide'):
  fixed=active[a];moving=active.pop(b)
  if d:
   axis=np.array(d);k=np.nonzero(axis)[0][0];assert (abs(axis).sum()==1)
   l=max(max(bb(n)[:,k]*axis[k])for n in fixed)-min(min(bb(n)[:,k]*axis[k])for n in moving)
   D=math.ceil(max(.5,l+.5)*4)/4
   start=(D*axis).tolist()
  else:start=[0.,0.,0.]
  records.append(dict(id=len(records)+1,label=label,moving=moving,fixed=fixed,start=start,path=kind))
  active[a]=fixed+moving
 def make(a,s,kind):
  for b in s.split():put(a,b,None,kind,'preformed')
 X=(1,0,0);Y=(0,1,0);Zp=(0,0,1);xm=(-1,0,0);ym=(0,-1,0);zm=(0,0,-1)
 xp=lambda n:(xm if n=='L3' else X)
 for p in ('L1','L3','L4','L5'):
  x=xp(p);u=X if p=='L3'else xm; y=Zp if p=='L3'else Y;v=zm if p=='L3'else ym
  z=Y if p=='L3'else Zp;w=ym if p=='L3'else zm
  s=lambda k:p+'_'+k
  big=p=='L1';m=s('inputAxis'if big else 'shaftNew')
  make(m,s('frontDriver')+' '+s('driver'),'one spindle and pinion')
  put(s('nose'),s('frontBearing'),u,'front bearing into cap')
  put(m,s('nose'),u,'cap over journal')
  put(m,s('raceA'),u,'front thrust ring from rear')
  make(s('rotor'),s('rotorBond'),'coat bore')
  put(m,s('rotor'),u,'slide and retain rotor in jig')
  put(m,s('raceB'),u,'rear thrust ring')
  if big:make(s('stator'),'L1_lead1 L1_lead2 L1_lead3','factory lead group')
  make(s('stator'),s('statorBond'),'stator bond')
  put(m,s('stator'),u,'stator around rotor')
  put(s('backPilot'),s('rearBearing'),x,'seat rear bearing')
  put(m,s('backPilot'),u,'rear pilot')
  if not big:make(s('magNew'),s('magGlue'),'coat magnet')
  put(m,s('tailHub' if big else 'magNew'),u,'rotor magnet')
  if big or p=='L5':
   board=s('palmPCB' if big else 'board')
   make(board,s('tailSensor'),'prepopulated board')
   if 'M'+p[1]+'_C1' in parts:make(board,'M'+p[1]+'_C1','decoupling cap')
   put(m,board,u,'locate rotor sensor board')
  if p=='L4':
   make('C_card0','C_screen C_epoxy C_card1 L3_ICNew L4_ICNew','prepopulated board pair')
   if 'X4_ACF' in parts:make('C_card0','X4_ACF','anisotropic bond between cards')
   if 'M3_C1' in parts:make('C_card0','M3_C1 M4_C1','decoupling cap')
   put('L3_shaftNew','C_card0',X,'center encoder sandwich')
   put('L3_shaftNew',m,X,'join opposing motor')
   m='L3_shaftNew'
  if p!='L3':
   for L in (['3','4'] if p=='L4' else [p[-1]]):
    for h in ('0','1'):
     a='X'+L+'_Mseat'+h
     if a in parts:make('L'+L+'_barrel'+h,a,'coat encoder seat')
   if p=='L4':
    put(m,'L3_barrel0',zm,'close lower split shell')
    put(m,'L3_barrel1',Zp,'close upper split shell')
   put(m,s('barrel0'),v,'close negative shell')
   put(m,s('barrel1'),y,'close positive shell')
  worm=s('worm')
  make(worm,s('wormBack')+' '+s('wormTip')+' '+s('collar2'),'one worm and inner collar')
  put(s('thrustBridge'),s('support1'),u,'seat thrust bushing')
  put(worm,s('thrustBridge'),u,'bridge along worm shaft')
  put(worm,s('collar1'),u,'outer collar')
  put(worm,s('spur'),u,'press spur')
  put(m,worm,x,'mesh spur from face')
  put(s('endBridge'),s('support2'),x,'seat tip bushing')
  put(m,s('endBridge'),x,'capture worm tip')
  wh=s('wheel')
  make(wh,s('hub'),'one output blank')
  if big:
   put(wh,s('output'),ym,'install palm axle')
   put(wh,s('stopB'),ym,'inner output ring')
  else:
   make(s('jointMag'),s('magBond'),'magnet backing')
   put(wh,s('jointMag'),v,'output magnet')
  put(m,wh,w,'radial wheel engagement')
  if big:
   put(s('palmStrut'),s('outputSeatA'),ym,'seat output bushing')
   put(m,s('palmStrut'),ym,'palm strut')
   put(m,s('stopA'),ym,'outer output ring')
   put('MCP_rail','MCP_bushing',Y,'seat MCP bushing')
   put(m,'MCP_rail',X,'palm rail')

  else:
   for k,d in [('0',v),('1',y)]:
    c=s('cheek'+k)
    put(c,s('seat'+k),d,'cheek bushing')
    if k=='0':
     make(s('jointPCB'),s('jointHead'),'prepopulated joint board')
     if 'T'+p[1]+'_C1' in parts:make(s('jointPCB'),'T'+p[1]+'_C1','decoupling cap')
     xpfx='X'+p[1]+'_'
     if xpfx+'tail' in parts:
      for j in (0,1):make(c,xpfx+'Tcap'+str(j),'form lip after board')
      make(c,xpfx+'Tseat','coat seat')
      put(s('jointPCB'),xpfx+'tail',y,'mount flex to PCB')
     put(c,s('jointPCB'),y,'joint sensor onto ledge')
     if xpfx+'tail' in parts:

      make(c,xpfx+'cableBond','coat flex')
    if p!='L3':put(m,c,d,'close cheek')
 put('L3_shaftNew','L3_cheek0',zm,'close cheek')
 put('L3_shaftNew','L3_cheek1',Zp,'close cheek')
 # Arm and output posts
 for p,arm,d in [('L3','ARM2_elbow',Zp),('L4','ARM4_drive',Y),('L5','ARM5_drive',Y)]:
  key=p+'_keyshaft'
  if p=='L3':
   put('L2_keyshaft','MCP_stop0',Y,'MCP outer collar')
   put('L2_keyshaft',arm,X,'seat elbow around head')
   put('L2_keyshaft',key,zm,'seat lateral axle head')
   put('L2_keyshaft','L3_stop0',Zp,'lateral outer collar')
  else:
   put(key,arm,X,'arm onto shoulder')
   put(key,p+'_stop0',d,'outer collar')
 put('L5_shaftNew','L5_keyshaft',ym,'distal post')
 put('L5_shaftNew','L5_stop1',Y,'distal retaining ring')
 put('L5_shaftNew','L4_keyshaft',ym,'join driving arm to barrel')
 put('L3_shaftNew','L5_shaftNew',ym,'middle post with distal drive')
 put('L3_shaftNew','L4_stop1',Y,'middle retaining ring')
 main='L1_inputAxis'
 if wire:
  for k in ['0','2','3']:
   for a in [n for n in active if n.startswith('B'+k) and n.endswith('_pad')]:
    put(a[:-4],a,None,'formed flex pad','preformed')
  for b,c in [('B2_in','X3_busBond'),('B2_out','X4_busBond')]:
   if b in active:make(b,c,'bus adhesive')
  for a,seq,d in [(main,'P_L2_in B0_palm',ym),('L3_shaftNew','P_L3_out B2_in',Zp),('L3_shaftNew','P_L4_in B2_out',Y)]:
   for n in seq.split():
    if n in active:put(a,n,d,'fixed base route')
  for k in '234':make('F'+k+'_spiral',f'F{k}_entry F{k}_exit Cover{k}_0 Cover{k}_1','cassette')
  put(main,'F2_spiral',ym,'root cassette')
 put(main,'L2_keyshaft',ym,'root post and offset elbow')
 put(main,'MCP_stop1',Y,'root retaining ring')

 if 'T2_mag' in parts:

  make('T2_mag','T2_bond','coat T2 magnet')
  put(main,'T2_mag',Y,'MCP magnet')
  make('T2_pcb','T2_head T2_C1','prepopulated MCP head')
  make('T2_frame','T2_seat T2_foot','coat MCP seat')
  put('T2_frame','T2_pcb',ym,'MCP board on carrier')
  put(main,'T2_frame',Y,'MCP sensor')
 if 'X2_tail' in parts:
  if 'X2_foot' in parts:make('X2_tail','X2_foot','bond flex to rail')
  put(main,'X2_tail',Zp,'root sensor branch')
 # swaged posts, inner and outer ends formed in separate operations
 put('PALM_301','Rivet_0',Y,'crank stud','form_inside')
 put('MCP_303','Rivet_1',Y,'rocker stud','form_inside')
 put('PALM_302','PALM_301',ym,'rod over crank stud','form_outside')
 put('PALM_302','MCP_303',ym,'rod over rocker stud','form_outside')
 put(main,'PALM_302',Y,'join rockers to axle ends')
 put(main,'L3_shaftNew',Zp,'slide finger over side post')
 put(main,'L3_stop1',Zp,'side retaining ring')
 if wire:
  for n,d in [('P_L2_out',ym),('F3_spiral',Zp),('F4_spiral',Y),('B3_out',Y),('P_L4_out',Y)]:
   if n in active:put(main,n,d,'cassette or bridge')
  if 'B1_roof' in active:
   for n in ['B1_neck','B1_neck_pad','B1_turn']:
    if n in active:make('B1_roof',n,'formed elbow bus')
   put(main,'B1_roof',Zp,'elbow route')


  put(main,'P_L3_in',Zp,'elbow cap')
 assert len(active)==1,active.keys()
 assert len(records)==len(active[main])-1
 return records
if __name__=='__main__':
 load();r=steps();Path('sequence.json').write_text(json.dumps(r,indent=1))
 print(len(r))
