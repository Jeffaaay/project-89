"""Chinese reading plates. All perspective views from native Blender scenes. Numeric plots use full solver samples."""
from pathlib import Path
import sys,numpy as np
V=Path(__file__).resolve().parent
A=V.parents[1]/'A07'/'visual'
src=(A/'plates.py').read_text(encoding='utf-8').split('def anatomy():')[0]
exec(src.replace("P89-A07","P89-A08").replace("A07      +","A08      +"))
def p7(n,*args):place('../../A07/visual/'+n,*args)
def line3(x,y,s,q,r):
 t(x,y,s,30,navy,True);t(x,y+50,q,25,blue,True);t(x,y+96,r,24,muted)
def mark(x,y,i):
 d.ellipse((x-20,y-20,x+20,y+20),fill=teal);t(x,y,str(i),24,white,True,'mm')
def mounting():
 fresh(1920,1690)
 top('01','一根食指，四次合壳','蓝灰色是永久壳片，绿色是临时夹具。先装内件，最后才退夹具。左侧伸入手掌，右侧是指腹。')
 box(40,246,1840,389)
 place('p1',59,287,1344,285,True)
 heading(75,293,'1','先把四个电机、八块读头板和排线装成内芯')
 t(1440,362,'4 个旋转轴',31,navy,True);t(1440,427,'掌内 1 台，指内 3 台',26,blue,True)
 t(1440,477,'功率板留在桌面',25,muted)
 t(1440,524,'它不占用手指截面',25,muted)
 for x,s in [(103,'掌内四杆'),(537,'指根'),(765,'两台电机背靠背'),(1056,'中节'),(1244,'末节')]:t(x,595,s,24,muted,True)
 box(40,655,900,505);box(960,655,920,505)
 heading(74,705,'2','左右各带两片，夹住指根')
 heading(995,705,'3','下方托三片，上方再盖三片')
 place('topjaw',71,750,425,275,True);place('edge',499,750,407,275,True)
 place('p57',981,757,870,275,True)
 t(79,1060,'侧盖先留在夹具上。橙红色短弧避开两条排线。',26,blue,True)
 t(79,1111,'同侧两片逐片装会卡。每片只固定到自己所在的关节。',24,muted)
 t(998,1060,'三段壳共用一个夹具。上下合拢后再退左右夹具。',26,blue,True)
 t(998,1111,'末端的软指腹分上下两半，预先与各自硬壳结合。',24,muted)
 box(40,1180,1840,398)
 heading(75,1232,'4','移走夹具，保留各关节的活动缝')
 place('p96',66,1283,1310,257,True)
 t(1428,1285,'26   →   10',51,teal,True)
 t(1430,1353,'需要单独拿放的外壳组件',26,navy,True)
 t(1430,1411,'约 24.56 g 活动部分',26,muted)
 t(1430,1463,'按模型估重，未称量',25,muted)
 t(60,1634,'装入与退夹试算覆盖单指台架。指尖每侧与驱动臂的胶接投影仅 0.504 mm²，夹持、软硬结合和抗剥离能力待测。',25,rust,True)
 save('01-assembly')
def wiring():
 fresh(1920,1590)
 top('02','编码器靠什么固定，排线怎么过关节','这根手指保留 8 块小读头板，功率板外置。细排线的铜宽有调整，板形、端子和安装位置沿用 A07。')
 box(40,247,1840,333)
 heading(78,296,'1','只看测角和走线')
 p7('fitw',78,340,1752,170,True)
 t(80,536,'腕口 23 路',26,navy,True)
 for x,s in [(550,'指根屈伸  19 路'),(840,'侧摆  19 路'),(1210,'中间关节  11 路'),(1575,'末端无需再跨轴')]:t(x,536,s,25,blue,True)
 for j,(n,head,l1,l2) in enumerate([('disk','两片圆板背靠背','直径 11.5 mm，厚 0.20 mm','靠环形定位面、胶区和筒身支撑。'),('t4ex','关节板卡在侧板凹座里','红色磁环随轴转动，只用来测角','两只折耳压住绿板，板背加胶。'),('roll','两头压住，中间预弯收放','卷带宽 1.50 mm，厚 0.075 mm','金色护圈挡住卷带，最小弯半径 2.83 mm。')]):
  x=40+j*620;box(x,598,600,493);heading(x+29,646,str(j+2),head)
  p7(n,x+32,695,536,237,True)
  t(x+26,980,l1,25,blue,True);t(x+26,1030,l2,23,muted)
 box(40,1112,1840,364);heading(76,1160,'5','末端最容易碰错焊盘')
 p7('seat5',80,1211,550,233,True)
 for x,s,c in [(690,'贴着焊盘滑入',rust),(1275,'先离开 0.040 mm 再压合',teal)]:
  t(x,1240,s,30,navy,True);t(x,1316,'36 / 331' if c==rust else '0 / 339',50,c,True)
  t(x,1404,'个位置碰到不该碰的焊盘' if c==rust else '个位置错接。最终 11 对焊盘对齐。',26,muted)
 t(60,1533,'最挤的位置只剩 0.030 mm。传感器按 3.53 V、每批两颗触发，直流工况 72/72 通过。总线电容假设仅 5/9 通过。',25,rust,True)
 save('02-feedback')
def axes(a,left,top,w,h,tm,mm):
 # Continuous depth curve, downward plot.
 for val in (0,5,10):
  y=top+val/11*h
  line(left,y,left+w,y,edge,2);t(left-15,y,str(val),24,muted,False,'rm')
 for i in range(6):
  x=left+w*i/5
  line(x,top,x,top+h,edge,1);t(x,top+h+32,str(i*125),22,muted,False,'mm')
 pts=[(left+w*max(0,p)/.625,top+h*max(0,v)/11) for p,v in zip(tm,mm)if p>=0]
 d.line(pts,fill=teal,width=5,joint='curve')
def performance():
 fresh(1920,1630)
 top('03','能连续轻按，换一颗更重的键就会失手','控制器提前 6 毫秒准备 8 Hz 动作。下图取一组完整仿真，按键曲线用 0.1 毫秒的积分记录。')
 box(40,246,1840,414)
 heading(73,295,'1','静阻 0.60 N，五次连击')
 place('kl134',70,353,818,270,True)
 tr=np.loadtxt(V.parent/'ctrl'/'tracePair.csv',delimiter=',',skiprows=1)
 axes(tr,1010,359,790,187,tr[:,0],tr[:,1]);t(1007,297,'下沉量  /  mm',24,muted,True);t(1774,618,'时间  /  ms',23,muted,False,'rm')
 t(76,621,'一次示例最大下沉 %.2f mm。活动时间 625 ms。'%max(tr[:,1]),24,blue,True)
 box(40,680,900,418);box(960,680,920,418)
 heading(73,729,'2','同一琴键，同一组参数，换控制方法')
 heading(993,729,'3','固定 8 Hz，加大静阻')
 for j,(tag,num,c)in enumerate([('A07',88,'#89A4B7'),('A08',160,teal)]):
  y=839+j*82;t(79,y,tag,30,navy,True);box(198,y-16,515,32,bg,9);box(198,y-16,int(515*num/160),32,c,9);t(892,y,f'{num} / 160',30,navy,True,'rm')
 t(78,1013,'两版都用五个凸包接触琴键，每组连按五次。',25,muted)
 t(78,1058,'A08 在 1、4、8 Hz 的独立参数组也各过 160/160。',24,muted)
 with open(V.parent/'ctrl'/'pairstress_summary.csv')as f:rows=list(csv.DictReader(f))
 for j,r in enumerate(v for v in rows if float(v['key_N']) in (.6,.65,.7,.8)):
  y=805+j*59;p=int(r['pass']);t(1005,y,'%.2f N'%float(r['key_N']),26,navy,True)
  box(1160,y-12,485,24,bg,8);box(1160,y-12,int(485*p/40),24,teal if p==40 else orange,8);t(1829,y,'%d / 40'%p,27,navy,True,'rm')
 t(1005,1056,'每档抽测 8 组。另测 3 N，三种频率均为 0/20。',24,muted)
 box(40,1116,1840,413)
 heading(75,1167,'4','为什么不能说全行程都没问题')
 place('original',80,1220,493,265);place('new',588,1220,493,265)
 t(321,1500,'公开实心外形',24,blue,True,'mm');t(836,1500,'内部挖空后的 A08',24,blue,True,'mm')
 t(1120,1250,'指尖向后翘 60° 时，红色区域仍相交。',30,rust,True)
 t(1120,1323,'去掉轴座处 ±0.001 mm 薄层再诊断，',25,muted)
 t(1120,1372,'指尖仍有 165/705 个姿态出现重叠。',25,muted)
 t(1120,1440,'同步保留原外形与行程，未修改网格避让。',25,blue,True)
 t(60,1580,'次数反映模型在选定条件下的表现。同组击键相关，不能当作实物成功率。0.60 N 是键的静阻，8 Hz 最坏瞬时接触力约 7.48 N。',24,muted)
 save('03-press')
if 'stills' in sys.argv:mounting();wiring();performance()

def gif():
 seq=[];delays=[]
 tr=np.loadtxt(V/'poses.csv',delimiter=',',skiprows=1)
 path=np.loadtxt(V.parent/'ctrl'/'tracePair.csv',delimiter=',',skiprows=1)
 stages=[
 (1,'四轴内芯','指内三台纵置电机，左边一台在掌内。橙色是排线。'),
 (6,'前侧夹具送入两片壳','绿色是装配夹具。它先托住两片，等筒身装好再退出。'),
 (21,'从另一侧装入两片','两侧夹具各自托住指根。关节之间保留活动缝。'),
 (36,'下面三片一起托上去','最右端是预先结合的软指腹。夹具退开，左右两侧仍留在原位。'),
 (55,'从上方盖上最后三片','三段壳各自固定在对应的骨架上，关节仍能动。'),
 (67,'依次撤回临时夹具','先撤上方，再撤两侧。胶层固化和实际拆装力未仿真。'),
 (95,'合壳完成','外形沿用舞肌公开模型。关节极限位置仍有原壳重叠。'),
 (97,'五次轻按   /   放慢 10 倍','0.60 N 虚拟琴键，固定手腕。曲线跟随手指的实际仿真轨迹。')]
 for f in list(range(1,97,2))+[96]+list(range(97,269,2)):
  fresh(1040,616)
  on=f>=97
  _,title,note=max(x for x in stages if x[0]<=f)
  t(33,34,'PROJECT 89    /    A08    •    左食指',18,blue,True)
  t(1007,34,'BLENDER    +    MuJoCo' if on else 'BLENDER    +    装配路径',17,blue,True,'rm')
  t(31,83,title,32,navy,True)
  box(21,124,998,389,white,20)
  place(('r' if on else 'm')+'%03d'%f,25,126,990,384)
  if not on:
   for j,(a1,txt) in enumerate([(6,'前侧'),(21,'后侧'),(36,'下方'),(55,'上方'),(67,'退夹')]):
    X=560+91*j
    box(X,65,80,38,teal if f>=a1 else edge,9)
    t(X+40,84,txt,17,white if f>=a1 else muted,True,'mm')
  else:
   sec,v=tr[f-97,:2]
   t(1008,83,'8 Hz      /      下沉  %5.2f mm'%max(0,v),23,teal,True,'rm')
   def pt(t0,v0):return (int(49+942*max(0,t0)/.625),int(419+73*max(0,v0)/10.5))
   z=[pt(p,vv)for p,vv in path[::8,:2]if p>=0]
   d.line(z,fill=edge,width=3)
   u=[pt(p,vv)for p,vv in path[::8,:2]if 0<=p<=sec]
   if len(u)>1:d.line(u,fill=teal,width=4)
   x,y=pt(sec,v);d.ellipse((x-6,y-6,x+6,y+6),fill=orange)
  t(32,552,note,21,navy,True)
  t(32,590,'单指数字样机    ·    运动按轨迹回放，夹具进退为示意速度    ·    未做实物验证',16,muted)
  seq.append(im.quantize(colors=192,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE))
  delays.append(1020 if f in [1,95,267]else 410 if f in [9,25,39,57,67,97]else 120 if not on else [80,80,90][f%3])
 seq[0].save(O/'A08.gif',save_all=True,append_images=seq[1:],duration=delays,loop=0,optimize=True,disposal=1)
if 'gif' in sys.argv:gif()
