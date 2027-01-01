from board import *
def signal():
 b=Board('SIG',box(-10,-11,10,11),1,.05,.1,.22,.44,.2)
 b.default=.15
 def row(a,nets,x,y,dx,dy,w,h,info):
  for j,n in enumerate(nets,1):b.pad(a+'.'+str(j),n,'F',x+dx*(j-1),y+dy*(j-1),w,h)
  b.parts[a]=info
 row('J1',S2,-5.715,-9.68,1.27,0,.76,1.65,'FINGER_10')
 row('J2',['SCLK','GND','3V3','MISO','CS1','MOSI'],-8.72,-3.175,0,1.27,1.65,.76,'MCP_6')
 row('J3',cols,8.72,-1.905,0,1.27,1.65,.76,'T2_4')
 row('J4',['MCU_CLK','GND','3V3','MCU_IN','CS1','CS3','CS4','CS5','MCU_OUT','SDA','SCL'],-6.35,9.68,1.27,0,.76,1.65,'CTRL_11')
 def two(a,f,g,x,y,v,ang=0):
  p,w,h=(1.95,.95,1.3)if '0805' in v else (.95,.55,.60)
  for j,n in enumerate((f,g),1):b.pad(a+'.'+str(j),n,'F',x+p*(j-1.5)*int(not ang),y+p*(j-1.5)*int(bool(ang)),w,h,ang=ang)
  b.parts[a]=v
 two('R1','SCLK','MCU_CLK',-5.8,5.35,'33R_0402',90)
 two('R2','MISO','MCU_IN',-2.45,5.35,'33R_0402',90)
 two('R3','MOSI','MCU_OUT',3.8,5.35,'200R_0402',90)
 two('R4','SDA','3V3',4.90,-3.90,'1k8_0402')
 two('R5','SCL','3V3',4.90,-2.75,'1k8_0402')
 two('C1','MOSI','GND',2.40,4.85,'10pF_0402')
 two('C2','3V3','GND',-3.70,-5.15,'10uF_10V_0805')
 two('C3','3V3','GND',-2.70,-3.40,'100nF_10V_0402')
 b.width={'3V3':.3,'GND':.3}
 return b
def gang():
 b=Board('BENCH',box(-50,-11,50,11),1,.05,.1,.22,.44,.2)
 for idx,x in zip(['1','3','4','5','S'],[-40,-20,0,20,40]):
  d=Board.load('SIG' if idx=='S' else 'CELL')
  def tag(n):return ('A'+idx+'_'+n) if idx!='S' else ('E_VSENS_3V53' if n=='3V3' else 'E_'+n)
  for name,v in d.parts.items():b.parts[tag(name)]="SMAJ7.0A" if name=="D1" and idx!="1" else v
  for k,p in d.pads.items():b.pad(tag(k),tag(p['n']),p['l'],x+p['c'][0],p['c'][1],*p['wh'],p['k'],p['ang'],p['cut'])
  for p in d.tracks:b.track(tag(p['n']),p['l'],[x+p['a'][0],p['a'][1]],[x+p['b'][0],p['b'][1]],p['w'])
  for p in d.vias:b.hole(tag(p['n']),[x+p['c'][0],p['c'][1]])
 return b
if __name__=='__main__':
 b=signal()
 f=Search(b).run(50,seed=16)
 print(b.check());b.save()
 d=gang();print(d.check());d.save()
