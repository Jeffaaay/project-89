"""Animated radial sections from turns.py / tune.py. Requires Pillow and Microsoft YaHei."""
from pathlib import Path
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
D=Path(__file__).resolve().parent
dest=Path(sys.argv[1]) if len(sys.argv)>1 else D
base=np.load(D/'paths.npz')
alt=np.load(D/'alt3.npz')
S=2;W,H=1170,655
ink='#102D43';mid='#466276';light='#EAF1F5';white='#FFFFFF';org='#D47210';blue='#1F63BE';red='#B3343C';green='#007B69'
@lru_cache(None)
def font(n,b):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n*S)
def frame(q):
 im=Image.new('RGB',(W*S,H*S),light);d=ImageDraw.Draw(im)
 def text(x,y,t,n=20,c=ink,b=False,a='mm'):d.text((x*S,y*S),t,font=font(n,b),fill=c,anchor=a)
 def box(x,y,w,h,r,fill):d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=r*S,fill=fill)
 def dot(x,y,r,c,edge=None,w=1):d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c,outline=edge,width=int(S*w))
 def line(x,y,X,Y,c,w):d.line((x*S,y*S,X*S,Y*S),fill=c,width=int(w*S))
 text(26,36,'手指一弯，多出来的线去哪儿？',32,ink,True,'lm')
 text(1140,36,'中间关节   '+str(q)+'°',27,blue,True,'rm')
 for i,(color,txt) in enumerate([(blue,'固定在近节'),(green,'跟着中节转'),(org,'连续软板')]):
  x=36+i*175;dot(x,84,6,color);text(x+15,84,txt,19,mid,False,'lm')
 text(1140,84,'沿关节轴看进去  /  同一比例  /  线厚放大',18,mid,False,'rm')
 current=base[f'n5q{q}'];short=alt[f'n3q{q}']
 for i,x in enumerate([201,585,969]):
  box(x-184,116,368,463,18,white)
  text(x,150,['如果拉成直线','少绕一圈  ·  1.5 圈','现有设计  ·  2.5 圈'][i],23,[red,ink,green][i],True)
  text(x,184,['假设两端直接相连','缩短并调整预弯形状','留出更大的弯曲半径'][i],17,mid)
  y=346;scale=22.3
  dot(x,y,5.965*scale+7,'#D5DFE7');dot(x,y,5.965*scale,'#F6F9FA')
  dot(x,y,2.49*scale,'#CAD7E1','#B9CAD6',1.5)
  text(x,y-15,'转轴',17,mid,True)
  R=np.array([scale,-scale]);a,b=current[[0,-1]]*R+[x,y]
  if i==0:
   for t in np.arange(0,1,.07):line(*(a+t*(b-a)),*(a+(t+.044)*(b-a)),red,3)
   text(x,516,'端点相距 %.2f mm'%np.linalg.norm(current[-1]-current[0]),22,red,True)
   text(x,550,'伸直时穿过轴，弯曲后会变短',17,mid)
  else:
   points=(short if i==1 else current)*R+[x,y]
   d.line([tuple(v)for v in S*points],fill=org,width=3*S,joint='curve')
   text(x,516,['','自由段恒长 35.10 mm','自由段恒长 63.08 mm'][i],22,ink if i==1 else green,True)
   text(x,550,['','全程最小外壁间隙 0.024 mm','全程最小外壁间隙 0.076 mm'][i],17,mid)
  line(*b,*(b+(b-[x,y])*.18),green,5)
  dot(*a,7,blue,white,2);dot(*b,7,green,white,2)
 text(24,614,'只固定两头，让中间的圈自由收放。',22,ink,True,'lm')
 text(1144,614,'A11  /  F4     −60° 至 120°     平面仿真，未验证寿命',17,mid,False,'rm')
 return im.resize((W,H),Image.Resampling.LANCZOS)
angles=[*range(0,120,4),*range(120,-60,-4),*range(-60,0,4)]
frames=[frame(q) for q in angles]
frames[30].save(D/'checkwhy.png')
frames[0].save(dest/'why.gif',save_all=True,append_images=frames[1:],duration=[1500 if q in (-60,0,120) else 90 for q in angles],loop=0,disposal=1,optimize=True)
