from board import *
def tile(tag='CELL'):
 b=Board(tag,box(-10,-11,10,11),1,.05,.1,.22,.44,.2)
 b.default=.15
 b.parts={'U1':'DRV8316RRGFR'}
 G='GND'
 names=['NC1',G,'FB',G,'SW','CPL','CPH','CP','VM','VM','VM',G,'U','U',G,'V','V',G,'W','W','OFF','nFAULT','nSLEEP','NC24','AVDD',G,'HA','LA','HB','LB','HC','LC','SDO','SDI','CLK','nCS','3V3','SOC','SOB','SOA',G]
 for j,n in enumerate(names,1):
  if j<=12: x,y,w,h=-2.40,(6.5-j)*.5,.60,.25
  elif j<=20:x,y,w,h=(j-16.5)*.5,-3.40,.25,.60
  elif j<=32:x,y,w,h=2.40,(j-26.5)*.5,.60,.25
  elif j<=40:x,y,w,h=(36.5-j)*.5,3.40,.25,.60
  else: x,y,w,h=0.,0.,3.7,5.7
  b.pad('U1.'+str(j),n,'F',x,y,w,h)
 b.pad('TH1.1',G,'B',0,0,3.7,5.7)
 b.parts['TH1']='THERMAL_COPPER'
 for x in [-1.25,0,1.25]:
  for y in [-2.025,-.675,.675,2.025]:b.hole(G,(x,y))
 def two(a,f,g,xy,ang,val,size='0402'):
  pitch,w,h={'0402':(.95,.55,.6),'0603':(1.55,.78,.95),'0805':(1.95,.95,1.3),'1210':(3.1,1.15,2.6)}[size]
  x,y=xy;dx,dy=round(math.cos(math.radians(ang))),round(math.sin(math.radians(ang)))
  for j,n in enumerate((f,g),1):b.pad(a+'.'+str(j),n,'F',x+(j-1.5)*pitch*dx,y+(j-1.5)*pitch*dy,*((w,h)if dx else(h,w)))
  b.parts[a]=val+'_'+size
 two('C1','CPL','CPH',(-3.5,.20),-90,'47nF_50V')
 two('C2','CP','VM',(-4.5,-1.32),-90,'1uF_16V','0603')
 two('C3','VM',G,(-3.5,-2.55),-90,'100nF_50V')
 two('C4','VM',G,(-2.43,-4.45),-90,'100nF_50V')
 two('C5','VM',G,(-6.93,-5.3),-90,'22uF_25V','1210')
 two('C6','AVDD',G,(3.55,-.5),90,'1uF_10V')
 two('C7','3V3',G,(-.3,4.92),180,'100nF_10V')
 two('C8','FB',G,(-5.20,4.88),-90,'22uF_10V','0805')
 two('R1','SW','FB',(-4.75,1.82),90,'22R_0.125W','0603')
 two('R2','nFAULT','AVDD',(4.9,-1.20),90,'10k')
 two('R3','SDO','3V3',(2.75,5.70),180,'4k7')
 two('R4','OFF','AVDD',(6.2,-1.72),90,'4k7')
 two('R5','nSLEEP',G,(6.2,.38),90,'10k')
 def row(a,nets,x,y,dx,dy,w,h,info):
  for j,n in enumerate(nets,1): b.pad(a+'.'+str(j),n,'F',x+dx*(j-1),y+dy*(j-1),w,h)
  b.parts[a]=info
 row('J1',['VM',G],-7.25,-9.4,2.65,0,1.85,1.65,'PWR_2')
 row('J2',['U','V','W'],-1.5,-9.4,2.25,0,1.4,1.85,'MOTOR_3')
 row('J3',['SOA','SOB','SOC',G,'3V3','nCS','CLK','SDI','SDO'],-5.08,9.68,1.27,0,.76,1.65,'SENSE_CONFIG_9')
 row('J4',['OFF','nFAULT','nSLEEP',G,'HA','LA','HB','LB','HC','LC'],8.72,-5.715,0,1.27,1.65,.76,'COMMAND_10')
 b.parts['D1']='SMAJ13A'
 b.pad('D1.1','VM','F',-8.4,-1.52,1.9,2.1)
 b.pad('D1.2',G,'F',-8.4,2.78,1.9,2.1)
 b.width={'VM':.28,G:.23,'U':.32,'V':.32,'W':.32}
 return b
if __name__=='__main__':
 b=tile()
 fail=Search(b).run(70,seed=88,first=['GND','VM','CP','CPL','CPH','AVDD','SW','FB'])
 print(b.check(),flush=True);b.save()
