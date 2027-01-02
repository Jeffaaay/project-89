"""Chinese captions and dimensional explanations for the geometry rendered by Blender."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,sys,math,subprocess,imageio_ffmpeg as ff
from functools import lru_cache
D=Path(__file__).resolve().parent;O=D.parents[1]/'outputs/P89-flex-explained';O.mkdir(exist_ok=True)
info=np.load(D/'motion.npz')
tracks=json.loads((D/'tracks.json').read_text())
paper='#EFF4F7'; ink='#13344A'; gray='#405D6B'; white='#ffffff';aqua='#058574';ochre='#C0610C';dark='#103149';blue='#206FAF'
mint='#61E1C4';cold='#83C9F4'; cloud='#CEE0E9';gold='#FFBC5D';pink='#FF697E'
@lru_cache(None)
def font(sz,b=True):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz)
def tx(x,y,s,z,c=ink,b=True,a='lm'):d.text((x,y),s,font=font(z,b),fill=c,anchor=a)
def rr(x,y,w,h,c,r=16):d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=c)
def ln(x,y,X,Y,c,w=3):d.line((x,y,X,Y),fill=c,width=w)
def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def pic(name,i):
 global im,d
 im=Image.new('RGB',(1440,884),paper);d=ImageDraw.Draw(im)
 st='lwbf'.index(name);n=st+1
 tx(40,43,'PROJECT  89    /    A11     +     中间关节  F4',24,blue)
 tx(1395,43,'BLENDER    /    装配原理     %02d  /  04'%n,22,blue,True,'rm')
 for j,u in enumerate(['软板','卷绕','固定','弯指']):
  x=894+129*j
  rr(x,85,112,45,ink if j==st else '#DCE8ED',14)
  tx(x+56,106,u,23,white if j==st else gray,True,'mm')
 title=['11 路铜线，做进一条软板','从内端开始，整条带子顺着卷','胶只放在两头的夹口里','手指弯曲，卷带跟着收放'][st]
 tx(38,107,title,45)
 rr(34,164,926,562,white,24);rr(982,164,424,562,dark,24)
 b=Image.open(D/'render'/('%s%03d.png'%(name,i))).convert('RGBA')
 if name=='w':b=b.crop((165,0,1085,570))
 else:b=b.crop((162,0,1078,570))
 b.thumbnail((903,532),Image.Resampling.LANCZOS)
 xx=496-b.width//2;yy=443-b.height//2
 im.paste(b,(xx,yy),b)
 def right(y,s,z=25,c=cloud,b=False):tx(1015,y,s,z,c,b)
 if st==0:
  right(216,'板厂做好整条软板',28,white,True)
  for l,y,col,caption in [('P',266,gold,'一面  3 路电机相线'),('S',418,cold,'另一面  8 路供电和信号')]:
   right(y+12,caption,23,col,True)
   rr(1015,y+43,353,79,'#22485E',7)
   for net,k,u,v in tracks:
    if l!=k:continue
    x0=1015+(u+.75)*353/1.5;x1=1015+(v+.75)*353/1.5
    rr(x0,y+45,x1-x0,75,col,1)
  right(594,'宽 1.50 mm，厚 0.075 mm',23,white,True)
  right(642,'左图放大层间距离。',22)
  right(676,'右图按铜线实际宽度画。',22)
  note='板厂在绝缘薄膜两面做出铜线路，再压上保护膜。'
  sub='装配员拿到一整条柔性电路板。左图只截取中段，铜线已经封在里面。'
  if i==25:note='压好保护膜，11 路电路就能像一条带子那样拿起来。'
 if st==1:
  k,a,x,y,_,_=info['wind_info'][i]
  r=k/720
  right(216,'先在手指外面成形',28,white,True)
  right(280,'进入螺旋的软板长度',22)
  right(343,'%5.1f mm'%(63.080752*r),45,gold,True)
  rr(1015,389,354,15,'#315168',7)
  if r>.02:rr(1015,389,354*r,15,gold,7)
  right(451,'自由段全长 63.08 mm',22)
  for j,(txt,c) in enumerate([('蓝色夹口固定内端',cold),('灰色芯模带着内端转',white),('绿色导轮引导进料',mint)]):
   y=526+j*51;dot(1022,y,7,c);tx(1044,y,txt,23,c)
  note='软板从右侧送入。相邻两圈之间留空，不要粘在一起。'
  sub='卷绕是按目标形状做的等长演示。芯模和导轮为示意，实际定形、卸模和回弹还需要试做。'
 if st==2:
  right(216,'放大看一个固定端',28,white,True)
  right(271,'蓝色是端夹，红色是胶。',23)
  rr(1015,342,354,60,blue,6);rr(1015,462,354,60,blue,6)
  rr(1003,422,357,20,gold,3);rr(1130,402,221,18,pink,2);rr(1130,444,221,18,pink,2)
  tx(1233,368,'夹壁',22,white,True,'mm');tx(1233,491,'夹壁',22,white,True,'mm')
  ln(1130,533,1130,553,pink);ln(1351,533,1351,553,pink);ln(1130,543,1351,543,pink)
  tx(1240,580,'粘接长度 0.42 mm',22,'#FFAFB7',True,'mm')
  right(635,'每面胶厚假设 0.015 mm。',22,white,True)
  right(676,'剖面示意，胶层厚度放大。',21)
  note='夹具先把带端对准，在上下两面各留一片胶区，再保持位置等胶固化。'
  sub='蓝色夹体在图中剖开显示。实际夹体成形、上胶顺序和固化工艺尚未验证。'
 if st==3:
  q=info['angles'][i];rad=math.radians(q)
  right(216,'两头各跟一节手指',28,white,True)
  right(274,'中间关节    %+.0f°'%q,29,gold,True)
  cx,cy=1194,430
  ex,ey=cx+133*math.cos(rad),cy+133*math.sin(rad)
  ln(1041,cy,cx,cy,cold,39);dot(1041,cy,19,cold);ln(cx,cy,ex,ey,mint,37);dot(ex,ey,18,mint)
  dot(cx,cy,35,white);dot(cx,cy,25,gold);dot(cx,cy,13,dark)
  right(591,'蓝端固定在近节',24,cold,True)
  right(633,'绿端跟着中节转',24,mint,True)
  right(677,'橙色卷带在两端之间变形。',22)
  note='盯着蓝端和绿端看。转动时两头都不滑，变化的是每一圈的弯曲程度。'
  sub='卷带读取 A11 的等长弹性杆计算结果。手指连杆简化显示，未模拟胶层剥离和疲劳。'
 tx(39,778,note,31,ink);tx(40,838,sub,24,gray,False)
 return im
def anim():
 gif=[];dur=[];labels=[]
 enc=ff.write_frames(str(O/'F4.mp4'),(1440,884),fps=24,codec='libx264',pix_fmt_out='yuv420p',macro_block_size=1,output_params=['-crf','16','-movflags','+faststart','-preset','fast'],ffmpeg_log_level='error')
 enc.send(None)
 for n,size,hold0,hold1 in [('l',26,63,42),('w',69,30,45),('b',32,42,39),('f',73,21,39)]:
  for i in range(size):
   m=pic(n,i)
   labels.append((n,i))
   count=hold0 if i==0 else hold1 if i==size-1 else (25 if n=='b' and i==16 else 22 if n=='f' and i in [24,56] else 3 if n in 'lb' else 2)
   raw=m.tobytes()
   for j in range(count):enc.send(raw)
   v=m.resize((960,590),Image.Resampling.LANCZOS)
   gif.append(v.quantize(colors=176,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE));dur.append(round(count*1000/24))
 enc.close()
 gif[0].save(O/'F4.gif',save_all=True,append_images=gif[1:],loop=0,duration=dur,optimize=True,disposal=1)
 print(len(gif),sum(dur))
if __name__=='__main__':
 if 'quick'in sys.argv:
  for n,i in [('l',1),('w',49),('b',0),('f',24)]:pic(n,i).save(D/(n+'.png'))
 else:anim()
