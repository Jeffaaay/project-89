from PIL import Image,ImageDraw,ImageFont
import json
from pathlib import Path
D=Path(__file__).resolve().parent
def parts(k):return json.loads((D/(k+'.json')).read_text())
im=Image.new('RGB',(2600,2020),'#f8fbfa');dr=ImageDraw.Draw(im)
ink='#12394a';green='#00665d';red='#994727';grey='#526d79';brown='#975417'
fonts={}
def txt(x,y,s,sz=26,color=ink,heavy=False,align='lm'):
 if (sz,heavy)not in fonts:fonts[(sz,heavy)]=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if heavy else '')+'.ttc',sz)
 dr.text((x,y),s,font=fonts[(sz,heavy)],fill=color,anchor=align)
def line(a,b,color=green,w=3):dr.line([a,b],fill=color,width=w)
def block(x0,y0,x1,y1):dr.rectangle((x0,y0,x1,y1),fill='#edf4f1',outline=green,width=3)
txt(55,65,'A07   四轴台架与双反馈电路',53,ink,True)
txt(2540,71,'同区域同名网络相连   /   各区电源分开，地线在外部台架单点连接',28,red,False,'rm')
line((55,125),(2545,125),'#bccfce')
txt(55,182,'A1 / A3 / A4 / A5   功率区各复制一次',36,ink,True)
txt(1390,182,'A1 用 12 V，其余用 6 V    ·    J3 参考 3.30 V',28,green)
b=parts('CELL');sig=parts('SIG')
def nn(b,k):return b['pads'][k]['n']
def leg(x,y,pin,name,net,side):
 dx=1 if side=='L'else -1
 al='lm' if dx==1 else 'rm';bl='rm' if dx==1 else 'lm'
 txt(x+dx*19,y,name,23,ink,False,al)
 txt(x-dx*10,y,pin,19,brown,False,bl)
 line((x-dx*41,y),(x-dx*100,y))
 txt(x-dx*111,y,net if not net.startswith('NC')else '×',24,green,True,bl)
block(264,252,679,1237)
txt(471,290,'U1    DRV8316R',28,ink,True,'mm')
left='NC AGND FB_BK GND_BK SW_BK CPL CPH CP VM VM VM PGND OUTA OUTA PGND OUTB OUTB PGND OUTC OUTC EP'.split()
right='DRVOFF nFAULT nSLEEP NC AVDD AGND INHA INLA INHB INLB INHC INLC SDO SDI SCLK nSCS VREF SOC SOB SOA'.split()
for side,ns,ids,x in [('L',left,[*range(1,21),41],264),('R',right,range(21,41),679)]:
 for j,(k,name)in enumerate(zip(ids,ns)):leg(x,342+j*42,str(k),name,nn(b,'U1.'+str(k)),side)
def passive(b,id,x,y):
 n1=nn(b,id+'.1');n2=nn(b,id+'.2');val=b['parts'][id].rsplit('_',1)[0]
 txt(x-115,y,n1,24,green,True,'rm');txt(x+115,y,n2,24,green,True)
 txt(x,y-29,id+'   '+val.replace('_','  '),22,ink,False,'mm')
 line((x-101,y),(x-46,y));line((x+46,y),(x+101,y))
 if id[0]=='R':block(x-46,y-10,x+46,y+10)
 elif id[0]=='C':
  for s in (-1,1):
   line((x+s*46,y),(x+s*8,y));line((x+s*8,y-18),(x+s*8,y+18),ink,4)
 else:
  line((x-46,y),(x-20,y));line((x+20,y),(x+46,y));line((x-20,y-20),(x-20,y+20),ink,4)
  dr.polygon([(x+20,y-20),(x-20,y),(x+20,y+20)],fill=green)
for i in range(8):passive(b,'C'+str(i+1),1180,302+i*108)
for i in range(5):passive(b,'R'+str(i+1),1610,302+i*108)
passive(b,'D1',1610,842)
txt(1610,914,'A3 / A4 / A5 改装 SMAJ7.0A',23,red,True,'mm')
txt(1331,1102,'热焊盘与背面铜以 12 孔相连',25,ink,True,'mm')
txt(1331,1152,'外接电源需限流并能处理回馈',25,red,False,'mm')
txt(1331,1202,'缺独立硬件快断、反接保护和隔离',24,grey,False,'mm')
def port(b,ref,x,y,desc='',step=35):
 p=[q['n']for k,q in b['pads'].items()if k.startswith(ref+'.')]
 txt(x,y,ref+'  '+desc,25,ink,True)
 for i,n in enumerate(p,1):txt(x,y+i*step,'%02d   %s'%(i,n),23,green)
port(b,'J1',1980,267,'供电');port(b,'J2',2275,267,'电机')
port(b,'J3',1980,465,'采样与配置',42);port(b,'J4',2275,465,'使能与 PWM',42)
txt(1980,982,'四路均自带电流检测，三相',24)
txt(1980,1029,'SOA/B/C 交给外部 ADC。',24)
txt(1980,1099,'控制器及调试电源另计。',24,red)
line((55,1284),(2545,1284),'#bccfce')
txt(55,1344,'M   转子  ×4',32,ink,True);txt(887,1344,'T   输出  ×4',32,ink,True);txt(1705,1344,'E   传感器接口',32,ink,True)
for x,k,title,labs,idx in [(254,'M3','MA736','SCLK MGL TEST GND MISO ERR nCS MOSI NVM IRQ MGH NC VDD NC'.split(),list(map(str,range(1,15)))),(1050,'T2','TMAG3001A2','VCC ADDR INT GND SDA SCL'.split(),'A1 A2 B1 B2 C1 C2'.split())]:
 b=parts(k)
 block(x,1402,x+320,1402+87+len(labs)//2*40);txt(x+160,1440,title,26,ink,True,'mm')
 for j,(m,u)in enumerate(zip(labs,idx)):
  side='L'if j<len(labs)//2 else 'R'
  t=nn(b,'U1.'+u)
  if m=='ADDR':t='SEL'
  if m=='nCS':t='CSi'
  leg(x+(0 if side=='L'else 320),1494+(j%(len(labs)//2))*40,u,m,t,side)
 passive(b,'C1',x+160,1402+87+len(labs)//2*40+64)
txt(70,1911,'CSi 依次为 CS1、CS3、CS4、CS5。',24,grey)
txt(910,1743,'T2 / T3 / T4 / T5 的 SEL 分别接',23,ink,True)
txt(910,1792,'GND / 3V3 / SDA / SCL',25,green,True)
txt(910,1845,'7 位地址   34h / 35h / 36h / 37h',23)
txt(910,1900,'仅一颗触发转换，其余留在待机。',23,red)
for j,k in enumerate(['R1','R2','R3','R4','R5']):passive(sig,k,1888,1444+j*98)
for j,k in enumerate(['C1','C2','C3']):passive(sig,k,2380,1444+j*98)
txt(2249,1710,'接口中 3V3 表示',22,red,True)
txt(2249,1754,'传感器轨 3.53 V',22,red,True)
txt(2249,1798,'台架误差 ±0.5%',22,red)
txt(2249,1842,'与 A 区电源分开',22,red)
line((55,1944),(2545,1944),'#bccfce')
txt(60,1978,'由板级网表生成，端子总表见 pinout.csv 和 wrist23.csv。电流与信号按数字模型筛选，未完成原生 ERC、工厂 DFM 或实测。',24,grey)
im.save(D/'circuit.png');im.resize((1300,1010),Image.Resampling.LANCZOS).save(D/'review.png')
