"""Label the rendered views and plot the measured outputs. All 3D imagery comes from draw.py."""
from pathlib import Path
import math,sys,csv,json
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
D=Path(__file__).resolve().parent
O=D.parents[2]/'outputs/P89-A07';O.mkdir(parents=True,exist_ok=True)
navy='#102F46';blue='#066A83';muted='#475F70';teal='#087B70';pale='#E4F4F0';white='#FFFFFF';bg='#F0F5F7';edge='#D2E0E7';rust='#B64428';orange='#BD6215';gold='#FBB463'
@lru_cache(None)
def font(sz,b):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz)
def fresh(w,h,c=bg):
 global im,d
 im=Image.new('RGB',(w,h),c);d=ImageDraw.Draw(im)
def t(x,y,s,sz=27,color=navy,b=False,a='lm'):
 d.text((x,y),s,font=font(sz,b),fill=color,anchor=a)
def box(x,y,w,h,c=white,r=24):
 d.rounded_rectangle((x,y,x+w,y+h),r,fill=c)
def line(x,y,x1,y1,c=edge,w=2):d.line((x,y,x1,y1),fill=c,width=w)
def place(n,x,y,w,h,crop=False):
 a=Image.open(D/(n+'.png')).convert('RGBA')
 if crop:a=a.crop(a.getbbox())
 a.thumbnail((w,h),Image.Resampling.LANCZOS)
 im.paste(a,(int(x+(w-a.width)/2),int(y+(h-a.height)/2)),a)
def top(num,title,sub):
 t(58,50,'PROJECT  89     /     A07      +      左食指',23,blue,True)
 t(1860,50,'BLENDER     /     '+num,23,blue,True,'rm')
 t(54,125,title,54,navy,True)
 t(57,201,sub,28,muted)
def heading(x,y,code,head):
 box(x,y-24,54,50,navy,13);t(x+27,y,code,23,white,True,'mm');t(x+74,y,head,32,navy,True)
def txt2(x,y,s,z,c=blue):
 t(x,y,s,28,c,True);t(x,y+45,z,25,muted)
def save(n):
 im.save(O/(n+'.png'),optimize=True)
def anatomy():
 fresh(1920,1510)
 top('01','同一根食指，逐层看进去','白色是舞肌 2.3 公开外形。内部为自研候选，三行同一视角、同一比例。掌部只画这一指用到的机构。')
 for y in [250,637,1024]:box(40,y,1840,366)
 x0=60;w=1800
 pos=lambda x:round(960+(x-17.25)*w/162)
 for y,n in [(250,'fits'),(637,'fitm'),(1024,'fitw')]:
  place(n,x0,y+64,w,274)
  for j,x in enumerate([-14.5,0,37.6,67.1]):
   z=pos(x)
   line(z,y+62,z,y+95,edge,3);line(z,y+303,z,y+325,edge,3)
 heading(74,301,'1','外形与四根轴')
 for j,(x,s) in enumerate(zip([-14.5,0,37.6,67.1],['指根屈伸','侧摆','中间关节','指尖关节'])):
  z=pos(x);t(z,299,s,25,blue,True,'mm')
 t(90,409,'轴位间的纵距  14.5 / 37.6 / 29.5 mm',28,navy,True)
 t(90,462,'原始网格未缩放',25,muted)
 t(90,505,'极限姿态存在壳体重叠',25,rust,True)
 heading(74,689,'2','四台电机纵向放置')
 t(1810,689,'铜色为电机，金色为减速级，蓝色为输出机构',25,muted,False,'rm')
 for x,s in [(-42,'掌内电机 + 四杆'),(18.8,'近节内两台电机背靠背'),(54.2,'中节内一台'),(82,'指垫')]:t(pos(x),966,s,25,blue,True,'mm')
 heading(74,1076,'3','只看测角与走线')
 t(1810,1076,'驱动板放在桌上。掌部接口有 23 路，过缝后逐段减少。',25,muted,False,'rm')
 for x,s in [(-51,'掌侧接入'),(-14.5,'19 路'),(0,'19 路'),(18.8,'两片圆板'),(37.6,'11 路'),(64,'读头留在轴旁')]:t(pos(x),1351,s,25,teal,True,'mm')
 t(90,1452,'排线只跨前三根轴。末节没有触觉线路，最后一根轴只需磁环跟着指尖转。',30,navy,True)
 save('01-inside')
def fixing():
 fresh(1920,1600)
 top('02','读头怎么固定，排线怎么弯','以中间关节为例。零件按实际 CAD 拆开显示，局部放大比例不同。')
 for x in (40,972):
  for y in (250,902):box(x,y,908,624)
 heading(72,305,'1','电机尾端放两片圆板')
 place('disk',61,352,404,345,True);place('caps',465,356,449,344,True)
 txt2(78,764,'背面相贴，芯片各朝一台电机','两片 Ø11.5 板中间有 15 对接点。分壳从上下合拢。')
 heading(1004,305,'2','关节读头靠台阶和压耳')
 place('t4ex',988,350,536,362,True);place('boardfix',1548,350,298,359,True)
 t(1049,695,'磁环',23,rust,True);t(1280,695,'环板',23,teal,True);t(1431,695,'后座',23,blue,True)
 txt2(1010,764,'背面有支承和胶层，正面两只橙色压耳防脱','磁环随轴转，芯片留在板上。磁铁只负责测角。')
 heading(72,958,'3','过轴时，多余长度收在卷带里')
 place('j4',58,1018,440,325);place('j4fold',536,1018,349,325)
 t(269,1358,'伸直  0°',24,muted,True,'mm');t(696,1358,'屈曲  62°',24,muted,True,'mm')
 txt2(78,1419,'两端夹住，中间留给卷带自由收放','宽 1.50 mm，厚 0.075 mm。最小弯曲半径约 2.83 mm。')
 heading(1004,958,'4','末节先让开，再压合')
 place('seat5',1010,1008,840,295,True)
 t(1021,1327,'绿板与紫色接头分开展示，图中空隙放大了 50 倍。',23,muted)
 for i,(textv,stat,co) in enumerate([('贴面滑入','36 / 331 个位置误碰',rust),('留 0.040 mm 再压合','0 / 339 个位置误碰',teal)]):
  y=1401+i*60;t(1010,y,textv,26,navy,True);t(1825,y,stat,26,co,True,'rm')
 t(60,1560,'几何检验未包含折耳回弹、压接电阻和疲劳寿命。末节临时净空只有 0.030 mm，装入时需要定位夹具。',25,muted)
 save('02-mount')
def closing():
 fresh(1920,1535)
 top('03','壳怎么合，哪里还会顶住','保留公开外形，把内壁与外盖作为独立的装配试验。下面的红色分别标出预装位置和原壳重叠。')
 box(40,250,1840,622)
 heading(76,313,'1','先把三片小壳随排线送入，再用夹具分组合盖')
 place('spread',70,353,1260,500)
 for y,label,s in [(411,'指根从两侧进','先装红色小片，绕开连杆。'),(558,'中间和末端从上下进','两侧零件由夹具同步带入。'),(705,'剩下的工艺难题','薄壳怎么固定、能否反复拆装。')]:
  t(1325,y,label,30,blue if y<700 else rust,True);t(1325,y+53,s,25,muted)
 box(40,897,1840,532)
 heading(76,955,'2','只取舞肌的两节原始模型，沿中央剖开')
 for x,n,s in [(82,'sec0','伸直  0°'),(618,'sec60','指尖反翘  −60°')]:
  place(n,x,1004,489,326);t(x+247,1370,s,27,navy,True,'mm')
 t(1180,1049,'红色是两件占用同一处空间',31,rust,True)
 for i,s in enumerate(['极限处总重叠约 8.91 mm³。','单独转指尖，每 1° 取一个姿态，','排除轴座薄层后，36 / 151 有额外重叠。','这能说明公开网格的限制，','实物是否会碰仍需测量。']):
  t(1180,1120+i*54,s,26,muted)
 t(60,1476,'图中的壳片分开显示。仿真只检查装入路径，尚未验证夹具、壳厚、胶层和扣合强度。',25,muted)
 save('03-shell')
def tests():
 fresh(1920,1400)
 top('04','能按下琴键，也要能及时松开','MuJoCo 仿真  ·  43 g 虚拟琴键  ·  行程 10 mm  ·  每组 5 次  ·  电机电流上限 0.25 A  ·  无实测校准')
 box(40,252,1840,532)
 heading(78,309,'1','同一根手指，改变读数速度会怎样？')
 data=list(csv.DictReader(open(D.parent/'chord_mux.csv')))
 orig=list(csv.DictReader(open(D.parent/'chord_test.csv')))
 box(932,293,32,24,'#A4BCCB',6);t(980,306,'理想同步 1 kHz',24,muted,True)
 box(1300,293,32,24,teal,6);t(1348,306,'关节轮读 500 Hz',24,teal,True)
 for i,h in enumerate([1,4,8]):
  r=[x for x in data if float(x['mass_factor'])==1 and float(x['dt'])==.0001 and float(x['key_N'])==.6 and int(x['Hz'])==h]
  num=sum(int(s['hold_pass'])for s in r)
  y=418+85*i;t(90,y,'每秒 '+str(h)+' 次',28,navy,True)
  ref=sum(int(x['hold_pass'])for x in orig if float(x['mass_factor'])==1 and float(x['dt'])==.0001 and float(x['key_N'])==.6 and int(x['Hz'])==h)
  box(285,y-25,835,20,bg,8);box(285,y-25,int(835*ref/160),20,'#A4BCCB',8)
  box(285,y+3,835,25,bg,8);box(285,y+3,int(835*num/160),25,teal,8)
  t(1151,y-15,str(ref)+' / 160',21,muted);t(1151,y+16,str(num)+' / 160',25,teal,True)
 for j,s in enumerate(['0.6 N 指键底静态阻力。','每次要压到 9.70–10.50 mm，','在键底累计至少 5 ms，','周期末回到 0.50 mm 以内。']):
  t(1375,405+58*j,s,24,muted)
 line(90,659,1810,659)
 t(90,722,'3 N 重键在三档速度合计 0 / 60 次合格。轮读时，8 Hz 轻键最浅只压到 6.71 mm，最差回位还差 2.29 mm。',27,rust,True)
 box(40,809,1840,488)
 heading(76,870,'2','把功率板留在桌面，手上只放读头板')
 place('board',73,926,926,227)
 t(535,1221,'四路驱动共板  ·  100 × 22 mm  ·  控制器外接',25,blue,True,'mm')
 for j,(s,z)in enumerate([('4 块电机板 + 4 块关节板','四路看电机转了多少，四路看手指实际转了多少。'),('传感器供电最差只多 29 mV','3.53 V 独立供电、轮流读关节，直流筛选过 48 / 48。'),('长排线是功率瓶颈','四路各 0.55 A 的情形，估计线路损耗 5.45 W。')]):
  txt2(1048,943+124*j,s,z,teal if not j else rust)
 t(60,1350,'仿真数字只对所列工况有效。实际反驱、冲击、温升、排线寿命和噪声仍待验证。',25,muted)
 save('04-tests')
def animation():
 frames=[]
 for k in range(1,50,2):
  fresh(1440,614)
  u=(1-math.cos((k-1)*math.pi/48))/2
  for x,z,l in [(16,'e','舞肌 2.3 公开外形'),(728,'i','A07 内部候选  ·  隐去部分支架')]:
   box(x,18,696,474,white,17);t(x+25,55,l,25,navy,True)
   place(z+('%02d'%k),x+3,78,690,405)
  t(44,533,'指根  %2.0f°     侧摆  %+3.0f°     中间关节  %2.0f°     指尖  %2.0f°'%(26*u,16*math.sin(math.pi*2*u),62*u,34*u),25,blue,True)
  t(1400,533,'P89   /   A07     ·     BLENDER',21,muted,True,'rm')
  t(44,578,'同一动作，外壳与内部同步。此处演示屈伸和侧摆，按键性能另用 MuJoCo 检验。',22,muted)
  frames.append(im.quantize(colors=192,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE))
 frames=frames+frames[-2:0:-1]
 frames[0].save(O/'A07.gif',save_all=True,append_images=frames[1:],duration=[540 if i in (0,24)else 90 for i in range(len(frames))],loop=0,optimize=False,disposal=2)
if __name__=='__main__':
 if 'stills' in sys.argv:anatomy();fixing();closing();tests()
 if 'gif' in sys.argv:animation()
