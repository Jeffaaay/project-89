"""Render captions for the Blender frames, plus plots from the saved raw rollouts."""
from pathlib import Path
import numpy as np,sys,csv
V=Path(__file__).resolve().parent
A=V.parents[1]/'A07'/'visual'
exec((A/'plates.py').read_text(encoding='utf8').split('def anatomy():')[0].replace('P89-A07','P89-A11').replace('A07      +','A11      +'))
def read(n):return list(csv.DictReader((V.parent/(n+'.csv')).open(encoding='utf-8-sig')))
def label(x,y,w,s,c=blue):
 box(x,y-21,w,42,c,12);t(x+w/2,y,s,22,white,True,'mm')
def gif():
 seq=[];dur=[]
 a=np.loadtxt(V/'poses.csv',delimiter=',',skiprows=1)
 full=np.load(V.parent/'control/active.npz')['monitor']
 cards=[(1,'先装内芯','掌内 1 台电机，指内 3 台。上方藏着三段会收放的卷带。'),(6,'两侧先夹住指根','青绿色夹具从侧面送壳。板、编码器和卷带已经放好。'),(36,'下方三段一起托上去','下壳托住内芯，指腹和末端盖已预先连接。'),(55,'从上方盖住筒身','每片壳只固定在自己那一节，关节缝保持可动。'),(67,'撤掉临时夹具','先撤上下，再撤两侧。固化和夹紧力仍要测。'),(96,'合壳完成','外形沿用舞肌 2.3 公开模型。原件在大转角处存在冲突。')]
 for f in [1]+list(range(6,97,3))+list(range(97,320,2)):
  fresh(1056,628);on=f>=97
  t(32,31,'PROJECT  89    /    A11     +     左食指',18,blue,True)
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
   d.line([pos(t0,h) for t0,h in full[:,:2] if t0>=0],fill=edge,width=4)
   p=[pos(t0,h)for t0,h in full[:,:2] if 0<=t0<=sec]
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
 seq[0].save(O/'A11.gif',save_all=True,append_images=seq[1:],duration=dur,loop=0,optimize=True,disposal=1)
if 'gif' in sys.argv:gif()
