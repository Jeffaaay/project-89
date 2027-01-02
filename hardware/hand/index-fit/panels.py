"""Typeset two CAD figures. Pillow + MS YaHei; read Blender renders from render_fit.py."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
import sys
D=Path(__file__).resolve().parent
dest=Path(sys.argv[1]) if len(sys.argv)>1 else D
S=2;W=1600
paper='#EAF0F4';ink='#102C40';teal='#007962';mid='#465F74';blue='#245C96';orange='#AD4907';red='#B43D41';pink='#A43568';purple='#6C48A1';white='#FFFFFF'
@lru_cache(None)
def font(n,b):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n*S)
def new(h):
 global im,d
 im=Image.new('RGB',(W*S,h*S),paper);d=ImageDraw.Draw(im)
def box(x,y,w,h,r=20,c=white):d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),r*S,fill=c)
def txt(x,y,t,n=24,c=ink,b=False,a='lm'):d.text((x*S,y*S),t,font=font(n,b),fill=c,anchor=a)
def draw(n,x,y,w):
 v=Image.open(D/(n+'.png')).convert('RGBA');h=round(w*v.height/v.width)
 v=v.resize((w*S,h*S),Image.Resampling.LANCZOS)
 im.paste(v,(round(x*S),round(y*S)),v)
def lead(p,x,y,word,c=ink,n=22,align='mm'):
 a,b=p
 d.line([(a*S,b*S),(a*S,(y+(21 if y<b else -21))*S),(x*S,(y+(21 if y<b else -21))*S)],fill=c,width=2*S)
 d.ellipse(((a-5)*S,(b-5)*S,(a+5)*S,(b+5)*S),fill=c,outline=white,width=1*S)
 txt(x,y,word,n,c,True,align)
def head(a,b):
 txt(38,52,a,43,ink,True);txt(1560,53,'PROJECT 89     /     A11     +     Blender',22,blue,True,'rm')
 txt(40,108,b,25,mid)
def write(n):im.resize((W,im.height//S),Image.Resampling.LANCZOS).save(dest/(n+'.png'))
new(1138)
head('一根食指，四台电机，八个测角点','外壳与部分支座已隐藏。上图是装配位置，下图把零件拉开，让你看清楚它们怎么配合。')
box(28,149,1544,404)
draw('index',48,217,1504)
for u,label,y in [(118,'掌内  ·  指根屈伸',188),(611,'侧摆',188),(692,'中间关节屈伸',188),(932,'末节屈伸',188)]:
 x=48+u*1504/1296
 lead((x,330),{118:181,611:677,692:910,932:1156}[u],y,label,orange,24)
lead((480,354),405,504,'指根关节',blue,23)
lead((801,334),744,504,'两块圆板背靠背',teal,23)
lead((981,367),1010,504,'中间关节',blue,23)
lead((1258,381),1305,504,'指尖关节',blue,23)
txt(66,504,'手掌',21,mid,True);txt(1514,504,'指尖',21,mid,True,'rm')
box(28,574,765,472);box(807,574,765,472)
txt(57,617,'①  电机尾端怎么知道自己转了多少？',29,ink,True)
txt(835,617,'②  怎么知道手指实际弯了多少？',29,ink,True)
draw('twins',72,672,675);draw('reduce',857,660,644)
lead((268,805),217,676,'轴尾磁片',pink,21)
lead((443,837),455,676,'MA736 读头',teal,21)
lead((353,853),345,962,'两块 Ø11.5 mm 圆板',teal,21)
lead((1138,784),1065,676,'直齿带动蜗杆',orange,21)
lead((1273,862),1328,676,'关节磁环',pink,21)
lead((1340,936),1203,965,'关节环板',teal,21)
txt(58,1014,'各读一台电机，板间留 0.10 mm 屏蔽层。',21,mid)
txt(838,1014,'蜗轮带动关节，TMAG3001A2 读输出角。',21,mid)
txt(38,1092,'已完成数字装配与模拟读数。四路功率驱动仍在外置台架板上，未制作实物。',25,ink,True)
write('motor')
new(1410)
head('同一个中间关节，三种排线摆法','从手指另一侧看，左边是指尖，右边是手掌。橙色是排线，紫色是夹口，红色是干涉的电机座。')
for i,(img,badge,title,c,rows) in enumerate([
 ('ring','A   /   现版','围着关节轴卷 2.5 圈',teal,['两端夹内粘住，圈与圈分开。','自由段 63.08 mm，厚 0.075 mm。','名义尺寸通过 181 / 181 个角度。','端夹偏差放大后只过 34 / 48 组。']),
 ('outside','B   /   外置对照','把回弯放到外侧导槽',blue,['弯头藏在右侧直槽内，左侧绕轴。','活动带在 54 / 54 个姿势避开骨架。','但含盖单侧多出约 2.24 mm。','最小弯曲半径也偏小，不能直接用。']),
 ('clash','C   /   失败对照','把同一个回弯塞回壳内',red,['将外侧带向内平移 3.07 mm。','回弯正好挤进电机座，54 / 54 都碰。','画面只保留活动带，隐藏盖与固定段。','若要内藏，需要重做路径或移开电机。'])
]):
 y=151+i*391;box(28,y,1544,377)
 draw(img,60,y+3,604)
 box(692,y+25,221,45,10,c);txt(802,y+47,badge,22,white,True,'mm')
 txt(695,y+108,title,33,ink,True)
 for j,line in enumerate(rows):txt(696,y+171+j*49,line,25,c if j==2 else mid,j==2)
 if i==0:lead((273,y+211),262,y+42,'转轴',blue);lead((322,y+263),395,y+333,'活动卷带',orange)
 if i==1:lead((465,y+265),414,y+337,'回弯可移动',orange);lead((316,y+180),314,y+42,'导向槽',blue)
 if i==2:lead((487,y+222),484,y+42,'占用同一块空间',red);lead((388,y+259),373,y+332,'只看活动带',orange)
txt(40,1342,'B、C 用 A06 的弯曲路径放入 A11，检查 0° 至 120°，弯曲半径达到 2.5 mm 的仅 1 / 54。',22,ink,True)
txt(40,1380,'三图同一尺度。隐藏外壳与部分挡片，B 的端接仍待设计，C 只检验直接平移的做法。',21,mid)
write('route')
