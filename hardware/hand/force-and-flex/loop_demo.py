"""A11 numerical curves + fixed-length educational U-loop. No vendor geometry or physical validation."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np,sys
D=Path(__file__).resolve().parent
dst=Path(sys.argv[1]) if len(sys.argv)>1 else D
paths=np.load(D/'paths.npz')
S=2;W,H=1200,638
white='#FFFFFF';bg='#EAF1F5';ink='#122F45';sub='#435F74';red='#AE423E'
blue='#1C64B7';green='#00846F';orange='#DF7202';slate='#C2D2DE';line='#7F9CB3'
@lru_cache(None)
def font(n,b):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n*S)
def frame(q):
 im=Image.new('RGB',(W*S,H*S),bg);d=ImageDraw.Draw(im)
 def txt(x,y,t,n=19,c=ink,b=False,a='mm'):d.text((x*S,y*S),t,font=font(n,b),fill=c,anchor=a)
 def box(x,y,w,h,r,c):d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=r*S,fill=c)
 def ball(p,r,c,e=None,w=1):
  x,y=p;d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c,outline=e,width=int(S*w))
 def path(pts,c,w):d.line([tuple(p) for p in np.array(pts)*S],fill=c,width=int(S*w),joint='curve')
 def bar(a,b,r,f):path([a,b],f,2*r);ball(a,r,f);ball(b,r,f)
 def arc(p,r,a,b):
  v=np.linspace(a,b,96);return p+r*np.c_[np.cos(v),np.sin(v)]
 txt(26,37,'关节弯曲时，多余的排线收在哪里？',32,ink,True,'lm')
 txt(1170,39,'食指中间关节   '+str(q)+'°',25,blue,True,'rm')
 for i,(color,name) in enumerate([(blue,'近节固定点'),(green,'跟着中节转的固定点'),(orange,'连续软板')]):
  x=[37,212,460][i];ball((x,85),6,color);txt(x+15,85,name,19,sub,False,'lm')
 txt(1170,85,'原理对照   /   两图比例不同',18,sub,False,'rm')
 for i,(x,w) in enumerate([(20,497),(531,649)]):
  box(x,117,w,448,17,white)
  txt(x+24,151,['A11  ·  绕在关节轴周围','备选  ·  在指节里留个弯'][i],25,ink,True,'lm')
  txt(x+24,187,['本项目的平面仿真，线厚放大','借鉴 iCub 的余量腔，图中位置和形状为示意'][i],18,sub,False,'lm')
 C=np.array([268,367]);K=23;v=paths[f'n5q{q}']*[K,-K]+C
 ball(C,5.965*K+8,slate);ball(C,5.965*K,'#F7FAFC')
 ball(C,2.49*K,slate,line);txt(*C,'关节轴',17,sub,True)
 path(v,orange,3.5)
 for pos,col in [(v[0],blue),(v[-1],green)]:ball(pos,7,col,white,2)
 txt(268,536,'两端夹住，圈与圈之间分开',20,ink,True)
 O=np.array([894.,308.]);a=np.radians(q);f=np.array([np.cos(a),np.sin(a)]);n=np.array([f[1],-f[0]])
 r=40.;h=18.;u=240.-r*a/2.
 A=O+[-292.,0.];B=O+170*f
 bar(A,O,53,slate);bar(O,B,53,'#CEE5E0')
 box(577,254,230,65,24,'#F7FAFC')
 ball(O,r-5,'#EAF1F5',line);ball(O,12,line);ball(O,5,white)
 p=O+[-u,-r+h];fixed=O+[-112.,-r+2*h];end=O+r*n+f*155
 curve=np.vstack([fixed,arc(p,h,np.pi/2,1.5*np.pi),arc(O,r,-np.pi/2,a-np.pi/2),end])
 assert abs(np.linalg.norm(np.diff(curve,axis=0),axis=1).sum()-(480-112+np.pi*h+155))<.01
 path(curve,orange,5)
 ball(fixed,8,blue,white,2);ball(end,8,green,white,2)
 txt(665,229,'收纳余量的空腔',17,sub,True)
 path([[650,241],[650,255]],line,1.5)
 path([[p[0]-h,p[1]+25],[p[0]-h,382]],sub,1.5)
 txt(p[0]-h,402,'弯头位置',17,sub,True)
 txt(855,536,'关节弯下，弯头向右，放出一段排线',20,ink,True)
 txt(25,602,'两种走法都只固定两端，中间活动段不粘死。',21,ink,True,'lm')
 txt(1170,602,'右图仅演示等长收放，未验证装入或寿命',17,sub,False,'rm')
 return im.resize((W,H),Image.Resampling.LANCZOS)
angles=[*range(0,121,4),*range(116,0,-4)]
frames=[frame(q) for q in angles]
for n in [0,15,30]:frames[n].save(D/f'view{n}.png')
frames[0].save(dst/'routing.gif',save_all=True,append_images=frames[1:],duration=[1450 if q in (0,120) else 105 for q in angles],loop=0,optimize=True,disposal=1)
