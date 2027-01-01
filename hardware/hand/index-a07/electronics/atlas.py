from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math
D=Path(__file__).resolve().parent
im=Image.new('RGB',(2440,1830),'#f3f6f5');dr=ImageDraw.Draw(im)
ink='#17364b';teal='#006e67';gold='#ad4f1e'
def label(x,y,s,fs=28,c=ink,b=False,an='lm'):
 f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if b else '')+'.ttc',fs)
 dr.text((x,y),s,font=f,fill=c,anchor=an)
def line(a,b,c='#ced9d8',w=2):dr.line([a,b],fill=c,width=w)
def pic(k,l,x,y,sz):
 img=Image.open(D/'textures'/(k+'_'+l+'.png'))
 img=img.resize((sz,round(sz*img.height/img.width)),Image.Resampling.LANCZOS)
 im.paste(img,(round(x-sz/2),round(y-img.height/2)),img)
def header(y,s,desc):
 label(58,y,s,40,ink,True);label(2378,y,desc,26,teal,False,'rm')
label(58,69,'A07    左食指的八个读头与四轴台架板',53,ink,True)
label(2380,73,'铜层与焊盘   /   9 份可编辑 PCB   /   单位 mm',29,teal,True,'rm')
line((56,125),(2384,125))
header(176,'01   电机尾轴与输出关节','上排为正面，下排从正面透视背铜。并排放大，直径见标注。')
positions=[180+297*j for j in range(8)]
for x,k,s in zip(positions,['M1','M3','M4','M5','T2','T3','T4','T5'],['掌内','侧摆','中节','末节','指根','侧摆','中节','末节']):
 m=json.loads((D/'endpoints.json').read_text())[k]
 label(x,242,k+'   '+s,29,ink,True,'mm')
 for l,y in [('F',400),('B',683)]:pic(k,l,x,y,256)
 label(x,854,'Ø%.2f × %.2f'%(m['outer_r']*2,m['t']),24,ink,True,'mm')
 label(x,893,('MA736  /  CS'+k[1])if k[0]=='M'else 'TMAG3001  /  '+m['addr'],22,teal,False,'mm')
line((56,944),(2384,944))
header(994,'02   台架正面   /   100 × 22 × 1.0','四区独立馈电，外接控制器。传感电源与驱动参考电源分开。')
for i,t in enumerate(['A1   指根   12 V','A3   侧摆   6 V','A4   中节   6 V','A5   末节   6 V','E   传感   3.53 V']):
 label(300+i*460,1057,t,30,gold if i==4 else teal,True,'mm')
pic('BENCH','F',1220,1343,2300)
for i in range(5):
 x=300+i*460
 label(x,1635,['腕 21–23','腕 01–03','腕 04–06','腕 07–09','腕 10–20'][i],29,ink,True,'mm')
label(60,1710,'A1/A3/A4/A5 下沿左为供电与回流，右为 U V W。上沿采样及配置，右侧控制。E 区左边第 5 脚为腕 20，其余 10 芯在下沿。',27)
label(60,1769,'金色为开窗焊盘。KiCad 反读共 633 焊盘、1,626 线段、282 孔。未验证工厂规则、供电瞬态、信号完整性或温升。',26,teal)
im.save(D/'boards.png')
im.resize((1220,915),Image.Resampling.LANCZOS).save(D/'small.png')
