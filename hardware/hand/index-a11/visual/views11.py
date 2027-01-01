"""Caption the actual Blender renders. Measured samples for the key curve and counters."""
from plates11 import *
# Use the drawing state and text helpers from one module.
import plates11 as chart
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
 top('01','两条机械臂负责换位，手指负责按键','Project 89 的系统结构。下方展示左食指 A11 的数字装配，腕位固定，另四指只用于几何检查，机械臂未接入闭环。')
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
 t(1216,1454,'活动件沿用约 24.7 g 估算',32,teal,True)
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
 for j,(n,h,c,f)in enumerate([('disk','电机端','两片圆板背靠背','环面定位，胶层和筒身托住圆板。'),('ex4','关节端','电路板粘在凹座内，折耳防脱','红色磁环随轴转动，只用来测角。'),('coil','跨关节','两端用胶固定，中段收放','橙色卷带在两片挡板之间收放。')]):
  x=40+620*j;box(x,635,600,427);heading(x+28,687,str(j+2),h)
  place(n,x+28,742,544,194,True);t(x+32,974,c,26,blue,True);t(x+32,1021,f,23,muted)
 for j,(n,h,c,f)in enumerate([('j241','先让开，再压合','末节先退开 0.15 mm，送入线尾。','平贴滑入会扫错焊盘，抬起后再压回。'),('contact2','放大看线尾','8 个端子各分成两条金属触点。','另改圆板背面一条线的末端拐弯。'),('bond','指腹怎么固定','橙红色是胶层，图中已拉开。','用夹具固定位置，再让肩面和侧面固化。')]):
  x=40+620*j;box(x,1083,600,440);heading(x+28,1134,str(j+5),h)
  place(n,x+30,1194,540,204,True);t(x+30,1436,c,25,blue,True);t(x+30,1482,f,22,muted)
 box(40,1543,1840,185)
 for j,(metric,body) in enumerate([('39 / 331  →  0 / 361','末节端子错接的进给位置'),('14 / 176  →  0 / 176','相同偏差下错接的端子位置'),('23 / 23','新走线按几何连通的网络')]):
  x=74+604*j;t(x,1600,metric,36,teal,True);t(x,1668,body,25,muted)
 t(56,1770,'端子按两个方向各 ±50 微米、转角 ±0.5° 检查。再加 ±10 微米制帽偏差会复现错接。导通、疲劳和胶强度仍要实测。',24,rust,True)
 save('02-routing')
def press():
 fresh(1920,1745)
 top('03','轻键能连按五次，重键还按不下去','同一枚 0.80 N 静阻虚拟键，每秒 8 次。用两组编码器的模拟读数闭环。下方曲线是琴键的实际仿真位移。')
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
 z=np.load(V.parent/'control'/'active.npz')['monitor'];a=z[z[:,0]>=0]
 chart.d.line([(175+1625*x/.625,850+16.7*y)for x,y in a[:,:2]],fill=teal,width=6)
 for i in range(5):
  v=a[(a[:,0]>=i*.125)&(a[:,0]<(i+1)*.125)]
  t0,y0=v[np.argmax(v[:,1]),:2];x=175+1625*t0/.625;y=850+16.7*y0
  chart.d.ellipse((x-8,y-8,x+8,y+8),fill=orange)
 box(40,1134,1840,482);heading(76,1194,'4','保持动作和电流限制，只改变琴键阻力')
 data=[p for p in read('control/clocksummary') if p['mode']=='C11' and p['load_N']!='light']
 for j,q in enumerate(data):
  h=float(q['max_depth_mm']);x=87+j*189
  y=1477-h*18
  box(x,y,134,max(4,1477-y),teal if j<6 else rust,3)
  t(x+66,y-27,q['passed']+' / 80',22,teal if j<6 else rust,True,'mm')
  t(x+66,1520,('%.2f N'%float(q['load_N'])),24,navy,True,'mm')
 t(81,1573,'柱高表示该档最大键程。图上的数字表示合格击数。每档 16 组条件，每组连续按 5 下。',24,muted)
 t(1482,1260,'3 N 键的最大位移',25,muted)
 t(1480,1321,'0.063 mm',43,rust,True)
 t(1480,1414,'轻键最低合格位移',25,muted)
 t(1480,1479,'9.70 mm',43,teal,True)
 t(56,1667,'示例中最大接触力 2.58 N 出现在松键时。触底阶段最高 0.63 N，不能由此推断可持续按住 0.80 N。',25,rust,True)
 t(56,1714,'六档轻键合计通过 480 / 480。每组共享起点，按键刚度、摩擦、编码器和电机均待实测。',24,muted)
 save('03-press')
def support():
 fresh(1920,1550)
 top('04','指根读头怎样装上去，弯指又会不会撞？','上排是掌内的装配工位。下排用同一食指姿态，单独改变中指的指根角度。两根手指都沿用舞肌公开外形。')
 for j,(n,h,a,b)in enumerate([('rootprobe','读头与磁环','绿板在支架上，红色磁环随轴转。','图中把磁环向外拉开，方便看清。'),('probefoot','加宽支架底脚','中间的薄片是 0.060 mm 胶层。','粘接面积从 1.03 增至 3.74 mm²。'),('probejaw','夹住底脚再装入','青色双爪夹住支架，沿轴送入。','胶固化后退爪。实物夹力还要测。')]):
  x=40+j*620
  box(x,252,600,530);heading(x+28,305,str(j+1),h)
  place(n,x+24,355,552,273,True)
  t(x+33,679,a,25,navy,True);t(x+33,731,b,23,muted)
 for j in range(2):
  x=40+j*930;box(x,807,910,573);heading(x+31,863,str(4+j),['中指不动，食指穿进中指','中指指根先抬起 15°'][j])
  place('avoid'+str(j),x+19,932,556,348,True)
  place('slot'+str(j),x+581,931,309,345,False)
  t(x+39,1320,['右侧剖面中，红色是两根手指占了同一个位置。','同一位置切开看，两面分离。最近距离约 0.55 mm。'][j],25,[rust,teal][j],True)
 t(56,1432,'蓝色是食指，白色是中指。第 66 号姿态用来演示让位，弹琴示范的 223 帧均不需要中指让位。',26,navy,True)
 t(56,1490,'让位只检查几何。另一根手指正要按键时，未必有空间让开。食指自身的极限角碰壳仍要单独处理。',25,muted)
 save('04-fit')
if __name__=='__main__':architecture();wiring();press();support()
