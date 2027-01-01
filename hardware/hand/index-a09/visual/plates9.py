"""Render captions for the Blender frames, plus plots from the saved raw rollouts."""
from pathlib import Path
import numpy as np,sys,csv
V=Path(__file__).resolve().parent
A=V.parents[1]/'A07'/'visual'
exec((A/'plates.py').read_text(encoding='utf8').split('def anatomy():')[0].replace('P89-A07','P89-A09').replace('A07      +','A09      +'))
def read(n):return list(csv.DictReader((V.parent/(n+'.csv')).open(encoding='utf-8-sig')))
def label(x,y,w,s,c=blue):
 box(x,y-21,w,42,c,12);t(x+w/2,y,s,22,white,True,'mm')
def one():
 fresh(1920,1620)
 top('01','先看这根食指怎么装起来','左边连手掌，右边是指尖。青绿色是临时夹具，合壳后全部撤掉。这里没有把整只手或手腕算进去。')
 for y,n,txt in [(245,'mech','先把电机、传动和支架组起来'),(1160,'p96','合壳后仍保留原来的轮廓和四根关节轴')]:
  box(40,y,1840,363)
  heading(77,y+53,'1' if y<500 else '4',txt)
  place(n,83,y+91,1730,223,True)
  if y<500:
   t(1815,y+51,'4 台纵置电机   /   传动局部剖开',25,blue,True,'rm')
   for x,q in [(256,'掌内电机与四杆'),(794,'近节两台电机背靠背'),(1210,'中节一台'),(1575,'指尖传动臂')]:t(x,y+330,q,23,muted,True,'mm')
  else:
   t(1815,y+53,'活动件估重约 24.7 g',26,blue,True,'rm')
   t(960,y+328,'按三组钢轴一体件、轻合金肘架估算。掌内固定件、桌面功率板与夹具不计入。',23,muted,False,'mm')
 for j,(n,h,cap,foot) in enumerate([('p38','从下方送入三段下壳','指根两侧已由夹具暂时固定。','手指内部的排线和读头在这一步之前就要装好。'),('p59','再从上方合拢三段上壳','指腹预先与末端壳片结合。','先退上下夹具，最后松开指根两侧。')]):
  x=40+930*j;box(x,628,910,512)
  heading(x+35,681,str(2+j),h);place(n,x+26,726,858,279,True)
  t(x+39,1042,cap,28,blue,True);t(x+39,1091,foot,24,muted)
 t(58,1574,'141 段内件装入路径通过几何筛查，另外 120 项按预组或预成形处理。还没有验证夹紧力、胶层固化和返修。',25,rust,True)
 save('01-assembly')
def two():
 fresh(1920,1785)
 top('02','线和板怎么固定，装的时候怎么避开','八块读头板留在手指和掌内，一块四路功率板放在桌上。磁铁随轴转，只用来测角。')
 box(40,245,1840,354)
 heading(78,296,'1','卷带只跨前三根关节轴')
 t(1815,296,'腕口 23 路    /    带宽 1.50 mm    /    总厚 0.075 mm',26,blue,True,'rm')
 place('electric',76,337,1768,198,True)
 for x,s in [(175,'腕口'),(576,'指根  19 路'),(837,'侧摆  19 路'),(1259,'中间关节  11 路'),(1664,'末节无触觉线')]:t(x,555,s,25,teal,True,'mm')
 for j,(n,h,c,f)in enumerate([('disk','两片电机圆板','背靠背，外径 11.5 mm','端面定位，胶层和筒身共同支撑。'),('ex4','关节编码器','板背贴合凹座，两只折耳压边','红色磁环与读头隔开，随轴转。'),('coil','卷带收放','两端夹住，中段预弯成卷','转轴弯曲时，一边收，一边放。')]):
  x=40+620*j;box(x,618,600,465);heading(x+30,667,str(j+2),h)
  place(n,x+26,717,548,221,True)
  t(x+31,985,c,27,blue,True);t(x+31,1035,f,24,muted)
 box(40,1103,1840,552)
 heading(78,1157,'5','最难穿的最后一段，改用双座夹具')
 t(1817,1156,'先让开 0.150 mm    →    送入卷带    →    滑回压合',27,blue,True,'rm')
 for j,(n,h,sub) in enumerate([('j212','先固定末节','夹具套住两根轴，末节暂时错开。'),('j241','送入排线','尾端与支架至少留 0.120 mm。'),('m5','最后压回圆板一侧','11 对焊盘对齐，再固定并退夹具。')]):
  x=69+594*j;place(n,x+5,1209,566,260,True)
  t(x+21,1517,h,28,navy,True);t(x+21,1578,sub,24,muted)
 t(58,1711,'名义路径 361 个位置未见错接。横向偏移到 ±0.05 mm 再叠加 ±0.5° 时，176 组中有 14 组错接。',26,rust,True)
 save('02-routing')
def bar(ax,y,w,n,m,col):
 box(ax,y-10,w,20,edge,10);box(ax,y-10,w*n/m,20,col,10)
def three():
 fresh(1920,1680)
 top('03','能连续按五下，离真实演奏还有多远','固定腕部，键阻 0.80 N，8 Hz。下面是更新后的齿隙模型与控制器。图中的压力和位移来自仿真。')
 for j,(n,h) in enumerate([('s157','先拱起，准备按键'),('s185','下压约 10 mm')]):
  x=40+930*j;box(x,244,910,444);heading(x+30,292,str(j+1),h);place(n,x+29,330,852,324,True)
 z=np.loadtxt(V.parent/'key'/'phasealt.csv',delimiter=',',skiprows=1)
 box(40,708,1840,405);heading(74,762,'3','同一次仿真的五次按键')
 t(1808,762,'先预备 300 ms    /    每拍 125 ms    /    碰键力峰值 4.50 N',25,blue,True,'rm')
 for val in [0,5,10]:
  y=837+17.8*val;line(176,y,1798,y);t(143,y,str(val),23,muted,False,'rm')
 t(75,828,'mm',20,muted,True,'mm')
 for i in range(6):
  x=176+1622*i/5;line(x,836,x,1023);t(x,1057,str(125*i),22,muted,False,'mm')
 t(1851,1057,'ms',20,muted,True,'rm')
 a=z[z[:,0]>=0]
 d.line([(176+1622*t0/.625,837+17.8*y0)for t0,y0 in a[::3,:2]],fill=teal,width=6)
 for i in range(5):
  pt=a[(a[:,0]>=i*.125)&(a[:,0]<(i+1)*.125)]
  t0,y0=pt[np.argmax(pt[:,1]),:2];x=176+1622*t0/.625;y=837+17.8*y0
  d.ellipse((x-8,y-8,x+8,y+8),fill=orange)
 box(40,1133,910,436);box(970,1133,910,436)
 heading(75,1187,'4','同一组轻键，调整回程时机')
 for j,(n,h,c)in enumerate([(440,'调整前',orange),(480,'调整后',teal)]):
  y=1287+81*j;t(82,y,h,26,navy,True);bar(243,y,473,n,480,c);t(902,y,str(n)+' / 480',29,c,True,'rm')
 t(82,1461,'每根轴按齿形计算 96 个位置，再按转角插值。',24,muted)
 t(82,1514,'3 N 重键仍为 0 / 80。',26,rust,True)
 heading(1004,1187,'5','只改键面高度，也会影响结果')
 for j,(off,n,c,z0)in enumerate([('低 0.5 mm',440,orange,'7.14 N'),('对准',480,teal,'5.47 N'),('高 0.5 mm',480,teal,'10.91 N')]):
  y=1270+72*j;t(1012,y,off,25,navy,True);bar(1180,y,322,n,480,c);t(1672,y,str(n)+' / 480',26,c,True,'rm');t(1844,y,z0,24,muted,True,'rm')
 t(1012,1510,'右列为最坏峰力。此组另换了效率和测角偏差。',24,muted)
 t(57,1621,'每组 6 档键阻 × 16 种条件 × 5 次。图中积分步长 100 µs。细步长、齿面相交与指尖极限冲突请同时看复核表。',25,rust,True)
 save('03-press')
if 'plates' in sys.argv:one();two();three()


def gif():
 seq=[];dur=[]
 a=np.loadtxt(V/'poses.csv',delimiter=',',skiprows=1)
 full=np.loadtxt(V.parent/'key'/'phasealt.csv',delimiter=',',skiprows=1)
 cards=[(1,'先装内芯','掌内 1 台电机，指内 3 台。上方藏着三段会收放的卷带。'),(6,'两侧先夹住指根','青绿色夹具从侧面送壳。板、编码器和卷带已经放好。'),(36,'下方三段一起托上去','下壳托住内芯，指腹和末端盖已预先连接。'),(55,'从上方盖住筒身','每片壳只固定在自己那一节，关节缝保持可动。'),(67,'撤掉临时夹具','先撤上下，再撤两侧。固化和夹紧力仍要测。'),(96,'合壳完成','外形沿用舞肌 2.3 公开模型。原件在大转角处存在冲突。')]
 for f in [1]+list(range(6,97,3))+list(range(97,320,2)):
  fresh(1056,628);on=f>=97
  t(32,31,'PROJECT  89    /    A09     +     左食指',18,blue,True)
  t(1021,31,'BLENDER    /    MuJoCo'if on else 'BLENDER    /    装配',17,blue,True,'rm')
  if on:
   sec,mm=a[f-97,:2]
   t(32,85,'先拱起手指' if sec<0 else '连续按五下',35,navy,True)
   t(1023,85,'8 Hz      /      键程   %5.2f mm'%max(0,mm),25,teal,True,'rm')
   for j,(key,n)in enumerate([('r','看外面'),('x','看里面')]):
    x=23+j*512;box(x,135,497,282,white,16)
    label(x+20,169,115,n,blue if j==0 else teal)
    place(key+'%03d'%f,x+5,189,487,224)
   box(23,429,1009,117,white,15)
   def pos(t0,h):return 54+945*t0/.625,449+73*h/10.7
   d.line([pos(t0,h) for t0,h in full[::15,:2] if t0>=0],fill=edge,width=4)
   p=[pos(t0,h)for t0,h in full[::15,:2] if 0<=t0<=sec]
   if len(p)>1:d.line(p,fill=teal,width=4)
   x,y=pos(max(0,sec),max(0,mm));d.ellipse((x-6,y-6,x+6,y+6),fill=orange)
   t(30,582,'0.80 N 虚拟键   /   放慢 10 倍   /   同一条轨迹，右图隐藏硬壳和夹具',21,navy,True)
  else:
   _,h,c=max(k for k in cards if k[0]<=f)
   t(32,85,h,34,navy,True)
   box(23,137,1010,412,white,18)
   place('r%03d'%f,24,142,1008,400)
   t(30,582,c,21,navy,True)
  seq.append(im.quantize(colors=160,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE))
  dur.append(1210 if f in (1,96,319)else 650 if f in (12,24,39,57,69,97)else 140 if f<97 else (80,80,90)[f%3])
 seq[0].save(O/'A09.gif',save_all=True,append_images=seq[1:],duration=dur,loop=0,optimize=True,disposal=1)
if 'gif' in sys.argv:gif()
