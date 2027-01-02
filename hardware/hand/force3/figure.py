from pathlib import Path
from PIL import Image,ImageDraw, ImageFont
import numpy as np
P=Path(__file__).resolve().parent
out=P.parents[1]/'outputs/P89-force3';out.mkdir(exist_ok=True,parents=True)
navy='#112f47';blue='#1261a3';green='#087862';rust='#b14426';muted='#4d697c';line='#d3e1e9';bg='#eff4f7'
im=Image.new('RGB',(1728,1840),bg)
d=ImageDraw.Draw(im)
def t(x,y,s,k=26,c=navy,b=False,an='lm'):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if b else '')+'.ttc',k),anchor=an,fill=c)
def panel(x,y,w,h):
 d.rounded_rectangle((x,y,x+w,y+h),22,'white',line,2)
def photo(name,x,y,w):
 m=Image.open(P/(name+'.png')).convert('RGBA').resize((w,w),Image.Resampling.LANCZOS);im.paste(m,(x,y),m)
def seg(x,y,u,v,c=muted,w=3):
 d.line((x,y,u,v),fill=c,width=w)
def dash(x,y,u,v,c):
 for a in np.arange(0.,1.,12/max(1,np.hypot(u-x,v-y))):
  b=min(1.,a+7/np.hypot(u-x,v-y))
  seg(x+a*(u-x),y+a*(v-y),x+b*(u-x),y+b*(v-y),c,2)
def arrow(x,y,u,v,c,r=13,w=4):
 e=np.array([u-x,v-y],float);e/=np.linalg.norm(e);a=np.array([u,v]);p=np.array([e[1],-e[0]])*r*.58
 seg(x,y,*list(a-e*r*.6),c,w);d.polygon([tuple(a),tuple(a-e*r+p),tuple(a-e*r-p)],c)
def circle(x,y,c):
 d.ellipse((x-10,y-10,x+10,y+10),'white',c,5)
def key(x,y,w):
 d.rounded_rectangle((x-w/2,y,x+w/2,y+w*7.6/66),5,'#e2ebf0','#90aabc',2)
 t(x,y+17,'琴键',20,muted,True,'mm')
t(42,56,'同一根食指，怎么压住 3 N？',49,navy,True)
t(1681,59,'PROJECT 89    /    A11     +     测力台',26,blue,True,'rm')
t(45,119,'缩短指尖到关节的水平距离，手腕带着手指下压。能否压住，还要看掌内两颗销。',28,muted)
panel(38,166,814,668);panel(876,166,814,668)
t(72,213,'01    弯着手指，单靠关节按',32,navy,True)
t(909,213,'02    立起手指，手腕一起下压',32,navy,True)
# Same scale through both Blender renders. Origin in the scene is MCP + (14.5,0,1.2) mm.
scale=4.5
photo('before',40,241,594)
photo('after',912,195,630)
x,y=337+(-14.5-4)*scale,538+(10+1.2)*scale
px,py=x+41.795*scale,y-31.13*scale
cx,cy=x+63.31*scale,y+17.66*scale
key(x+91.96*scale,cy,66*scale)
circle(x,y,muted);t(x,y+40,'指根',23,muted,True,'mm')
circle(px,py,rust);t(px-23,py-28,'中间关节',23,rust,True,'rm')
dash(px,py-10,px,331,rust);dash(cx,cy-12,cx,331,rust)
arrow(px,340,cx,340,rust,10,3);arrow(cx,340,px,340,rust,10,3)
t((px+cx)/2,302,'21.5 mm',28,rust,True,'mm')
arrow(cx,cy-89,cx,cy+1,rust,17,6)
t(77,740,'原姿势的静态估算约 0.85 N',28,rust,True)
t(77,793,'原版轻键触底姿势。两图标出中间关节到受力线的水平距离。',23,muted)
x,y=1227+(-14.5+19)*scale,510+(-48+1.2)*scale
px,py=x+17.10*scale,y+49.23*scale
cx,cy=x+23.84*scale,y+104.85*scale
key(x+20*scale,cy,66*scale)
circle(x,y,muted);circle(px,py,green)
dash(px,py-11,px,397,green);dash(cx,cy-10,cx,397,green)
arrow(px-39,406,px,406,green,10,3);arrow(cx+39,406,cx,406,green,10,3)
t(cx+49,406,'6.7 mm',27,green,True)
t(px-57,py,'中间关节',23,green,True,'rm')
arrow(1006,407,1006,466,blue,15,6)
t(1030,415,'腕部下移',24,blue,True);t(1030,458,'13.15 mm',27,blue,True)
arrow(cx+104,cy-97,cx+104,cy,green,16,6)
t(cx+127,cy-60,'3.18 N',28,green,True)
arrow(cx-4,cy-5,cx-126,cy-5,rust,14,4)
t(cx-135,cy-43,'摩擦也在帮忙',22,rust,True,'rm')
t(910,598,'手指维持姿势',25,navy,True);t(910,640,'手腕提供行程',25,navy,True);t(910,682,'测力反馈调深浅',25,navy,True)
panel(38,856,1652,465)
t(74,903,'向下的力随时间怎么变',31,navy,True)
t(1640,905,'单次按压   /   取 1 ms 平均值   /   摩擦系数 0.30',22,muted,False,'rm')
z=np.load(P/'sense-ms.npy')[300:]
def X(x):return 140+1460*x/1.375
def Y(y):return 1191-54*y
d.rectangle((X(.65),952,X(.9),1191),'#def4ed')
for i in range(5):
 seg(X(0),Y(i),X(1.375),Y(i),line,2)
 t(115,Y(i),f'{i}',22,muted,False,'rm')
t(99,945,'N',21,muted,True)
dash(X(0),Y(3),X(1.375),Y(3),rust)
t(1614,Y(3),'3 N',20,rust,True)
d.line([(X(t0),Y(f))for t0,f in z[:,[0,18]]],fill=green,width=5)
for i in (0,.25,.5,.75,1,1.25):
 t(X(i),1223,('%g'%i)+' s',21,muted,False,'mm')
t(X(.775),977,'保持 250 ms',24,green,True,'mm')
t(X(.775),1084,'3.18 N',34,green,True,'mm')
t(X(.235),1145,'下压',24,muted,True);t(X(1.21),1145,'抬起',24,muted,True)
t(74,1282,'上图为连杆不另加空程的对照。手腕由虚拟直线台代替，尚未接入 OpenArm。单次按住不代表每秒能按 8 次。',23,muted)
panel(38,1343,1652,456)
t(74,1396,'把这两颗销的间隙算进去，结果就变了',34,navy,True)
m=Image.open(P/'crank.png').convert('RGBA').resize((825,317),Image.Resampling.LANCZOS)
im.paste(m,(64,1438),m)
t(121,1482,'指根摇臂',24,navy,True);t(453,1492,'连杆',25,green,True);t(740,1740,'蜗轮',24,blue,True)
arrow(240,1495,234,1563,rust,13,3);arrow(699,1452,714,1536,rust,13,3)
t(78,1749,'橙色是两颗销。先走完孔里的空隙，另一端才跟着动。',22,muted)
t(918,1462,'按原孔径估算',26,rust,True)
t(918,1513,'总空程 0.112 或 0.184 mm',31,navy,True)
t(918,1560,'6 组全在触键前触发角度保护。',24,rust,True)
seg(920,1604,1620,1604,line,2)
t(918,1652,'试改两处铰接，保留保护阈值',25,green,True)
t(918,1704,'总空程 0.010 或 0.020 mm',31,navy,True)
t(918,1752,'加测后分别通过 36/36 和 32/36 组。',23,green,True)
t(43,1821,'A11 机械模型   /   Blender 正投影与局部放大   /   MuJoCo 离线模拟   /   试改数字为两处合计，不能直接当作单孔公差。',20,muted)
im.save(out/'force.png');im.resize((902,960),Image.Resampling.LANCZOS).save(P/'small.png')
