"""Caption the actual Blender renders. Measured samples for the key curve and counters."""
from plates10 import *
# Use the drawing state and text helpers from one module.
import plates10 as chart
def card(x,y,w,h,a,b,c,n,title,tag):
 box(x,y,w,h)
 heading(x+36,y+56,n,title)
 if tag:t(x+w-32,y+55,tag,23,blue,True,'rm')
 place(a,x+24,y+108,w-48,h-234,True)
 t(x+38,y+h-89,b,28,navy,True);t(x+38,y+h-41,c,24,muted)
def arrows(x,y,c=teal):
 chart.d.polygon([(x-11,y-11),(x+5,y),(x-11,y+11)],fill=c)
def architecture():
 fresh(1920,1692)
 top('01','两条机械臂负责换位，手指负责按键','Project 89 的系统结构。下方展示左食指 A10 的数字装配，腕位固定，另四指和机械臂尚未接入这次仿真。')
 for i,(tag,h,b)in enumerate([('01     输入','乐谱和指法','选目标琴键和起落时刻'),('02     换位','两臂各 7 轴','OpenArm 2.0 移动手腕'),('03     触键','单指 4 轴','弯曲、侧摆、回位'),('04     验收','对照琴键响应','看按下时刻、深度和松键')]):
  x=40+467*i;box(x,254,438,183,navy if i==2 else white)
  t(x+29,289,tag,22,gold if i==2 else blue,True)
  t(x+28,346,h,34,white if i==2 else navy,True)
  t(x+28,401,b,24,white if i==2 else muted)
  if i<3:arrows(x+456,345)
 box(40,465,1840,413)
 heading(78,517,'A','一台电机负责一根轴')
 t(1839,517,'左边是手掌    /    右边是指尖',25,blue,True,'rm')
 place('mech',73,565,1774,225,True)
 for x,s in [(263,'掌内屈伸 · 104 倍'),(753,'近节两台 · 侧摆和中间关节'),(1204,'中节一台 · 带动指尖'),(1590,'传动臂')]:t(x,829,s,24,muted,True,'mm')
 card(40,900,910,480,'unit','先用一对直齿减速，再用蜗杆换方向。','电机沿指长放，蓝色蜗轮带着关节绕横轴弯曲。','B','指内传动','4 × 13 = 52 倍')
 card(970,900,910,480,'p59','先固定内芯，下面托住，再从上面合壳。','青绿色夹具随后撤掉。转轴、轮廓、比例沿用公开模型。','C','合壳顺序','141 段内件路径')
 box(40,1404,1840,200)
 place('p96',70,1415,1110,178,True)
 t(1216,1454,'活动件估重约 24.73 g',32,teal,True)
 t(1216,1510,'不计掌内固定件、临时夹具和桌面功率板。',24,muted)
 t(1216,1556,'WUJI 2.3 提供外形参考，内部为自研候选。',24,muted)
 t(56,1654,'705 个姿态中仍有 55 个与静止中指表面相交。掌根和指尖在极限角处还会撞壳。',26,rust,True)
 save('01-system')
def wiring():
 fresh(1920,1820)
 top('02','从腕口进来的线，沿哪条路到指尖？','外部供电和控制。功率板留在桌上，四块电机读头板和四块关节读头板贴近各自的转轴。')
 box(40,247,1840,368)
 heading(78,299,'1','前三个关节各有一段卷带')
 t(1832,299,'宽 1.50 mm    /    厚 0.075 mm    /    无拖链',26,blue,True,'rm')
 place('electric',74,353,1770,191,True)
 for x,s in [(180,'腕口 23 路'),(602,'指根 19 路'),(867,'侧摆 19 路'),(1249,'中间关节 11 路'),(1660,'末节读头固定在中节')]:t(x,571,s,24,teal,True,'mm')
 for j,(n,h,c,f)in enumerate([('disk','电机端','两片圆板背靠背','环面定位，胶层和筒身托住圆板。'),('ex4','关节端','电路板嵌入凹座，折耳压边','红色磁环随轴转动，只用来测角。'),('coil','跨关节','两头压紧，中段收放','图中挡片已拉开，露出卷带。')]):
  x=40+620*j;box(x,635,600,427);heading(x+28,687,str(j+2),h)
  place(n,x+28,742,544,194,True);t(x+32,974,c,26,blue,True);t(x+32,1021,f,23,muted)
 for j,(n,h,c,f)in enumerate([('j241','先让开，再压合','末节先退开 0.15 mm，送入线尾。','平贴滑入会扫错焊盘，抬起后再压回。'),('contact2','放大看线尾','8 个端子各分成两条金属触点。','另改圆板背面一条线的末端拐弯。'),('bond','指腹怎么固定','橙红色是胶层，图中已拉开。','用夹具固定位置，再让肩面和侧面固化。')]):
  x=40+620*j;box(x,1083,600,440);heading(x+28,1134,str(j+5),h)
  place(n,x+30,1194,540,204,True);t(x+30,1436,c,25,blue,True);t(x+30,1482,f,22,muted)
 box(40,1543,1840,185)
 for j,(metric,body) in enumerate([('39 / 331  →  0 / 361','发生错接的进给位置'),('14 / 176  →  0 / 176','相同偏差下错接的端子位置'),('32 / 32','湿胶装入时无硬碰的角点')]):
  x=74+604*j;t(x,1600,metric,36,teal,True);t(x,1668,body,25,muted)
 t(56,1770,'端子按两个方向各 ±50 微米、转角 ±0.5° 检查。再加 ±10 微米制帽偏差会复现错接。导通、疲劳和胶强度仍要实测。',24,rust,True)
 save('02-routing')
def press():
 fresh(1920,1745)
 top('03','五次按键都到底，为什么还不能定力度？','同一枚 0.80 N 静阻虚拟键，每秒 8 次。碰键的瞬时峰力受传动接触算法影响，和琴键静阻是两个量。')
 for j,(n,h) in enumerate([('r185','同一时刻看外形'),('x185','隐藏外壳，看四轴传动')]):
  x=40+930*j;box(x,244,910,455);heading(x+30,292,str(j+1),h);place(n,x+28,333,854,334,True)
 box(40,720,1840,392);heading(76,775,'3','按键深度')
 t(1826,775,'准备 300 ms 后开始计时   /   一拍 125 ms   /   每轴 0.25 A 上限',24,blue,True,'rm')
 for val in [0,5,10]:
  y=850+16.7*val;line(175,y,1800,y);t(139,y,str(val),23,muted,False,'rm')
 t(76,839,'mm',20,muted,True,'mm')
 for i in range(6):
  x=175+1625*i/5;line(x,850,x,1017);t(x,1055,str(125*i),22,muted,True,'mm')
 t(1850,1055,'ms',20,muted,True,'rm')
 z=np.load(V.parent/'drive'/'active.npz')['monitor'];a=z[z[:,0]>=0]
 chart.d.line([(175+1625*x/.625,850+16.7*y)for x,y in a[:,:2]],fill=teal,width=6)
 for i in range(5):
  v=a[(a[:,0]>=i*.125)&(a[:,0]<(i+1)*.125)]
  t0,y0=v[np.argmax(v[:,1]),:2];x=175+1625*t0/.625;y=850+16.7*y0
  chart.d.ellipse((x-8,y-8,x+8,y+8),fill=orange)
 box(40,1134,1840,482);heading(76,1194,'4','同一控制器，换两种齿面模型')
 place('worm',66,1246,570,323,True)
 for j,(label,soft,hard) in enumerate([('','允许微小变形','刚性止挡'),('连续按键','5 / 5','5 / 5'),('碰键峰值','5.69 N','2.79 N'),('直齿超限帧','141 / 223','0 / 223'),('蜗杆超限帧','0 / 223','0 / 223')]):
  y=1275+j*65
  for x,w in [(687,label),(1281,soft),(1667,hard)]:
   t(x,y,w,28 if j else 26,(blue if not j else rust if j in [2,3]and x==1281 else navy),True,'lm' if x<700 else 'mm')
  if j<4:line(677,y+33,1822,y+33)
 t(56,1667,'超限表示相交体积超过 10⁻⁷ mm³。两种模型都未用实物校准，不能据此确认齿轮会卡或给出真实峰力。',25,rust,True)
 t(56,1714,'六档轻键在允许微小变形的模型中通过 480 / 480，3 N 重键通过 0 / 80。五次连击共享起始条件。',24,muted)
 save('03-press')
if __name__=='__main__':architecture();wiring();press()
