"""Plot same-lever statics with two pre-existing explanatory renderings."""
from PIL import Image,ImageDraw
import numpy as np,csv
import film as u
from film import tx,rr,ln,dot,ink,aqua,gray,cold,white,dark,blue,D,O,paper
from compare import oldkt,newkt,oldrat,newrat
z=list(csv.DictReader((D/'arms.csv').open()))
a=np.array([[float(d['arm_min_mm']),float(d['arm_max_mm'])]for d in z])
old=oldkt*oldrat*.25*.65
new=newkt*newrat*.25*.65
K=np.stack([old,new])
f=K[:,:,None]/a
u.im=im=Image.new('RGB',(1500,1380),paper)
u.d=d=ImageDraw.Draw(im)
slate='#6B8096'
tx(46,48,'PROJECT  89     /     左食指      +      R30    →    A11',24,blue)
tx(1454,48,'静力估算    /    相同力臂',24,blue,True,'rm')
tx(43,121,'换成细长手指后，中间关节先到极限',53)
tx(45,197,'按同一弯指姿势比较。每轴限流 0.25 A，统一假设传动效率 65%，先不计自重。',28,gray,False)
for j,(n,h,a1,a2) in enumerate([('claudeFirst/whole1','R30    横置电机','三级直齿带动屈伸，侧摆用两级行星。','指尖在左'),('A11/visual/mech','A11    指内纵置电机','指内直齿加蜗杆，传动参数与 A10 相同。','指尖在右')]):
 x=40+720*j
 rr(x,246,697,295,white)
 tx(x+28,291,h,31,slate if not j else aqua)
 tx(x+670,291,a2,22,gray,False,'rm')
 y=Image.open(D.parent/(n+'.png')).convert('RGBA');y=y.crop(y.getbbox());y.thumbnail((643,132),Image.Resampling.LANCZOS)
 im.paste(y,(int(x+348-y.width/2),int(404-y.height/2)),y)
 tx(x+28,500,a1,24,gray,False)
rr(40,565,1417,564,white)
tx(71,617,'每个关节单独折算到指尖的力',32)
for x,c,n in [(800,slate,'R30'),(962,aqua,'A11')]:
 rr(x,606,49,19,c,7);tx(x+68,615,n,22,c)
tx(1421,616,'牛顿  N',23,gray,True,'rm')
for j,(n,s) in enumerate([('指根屈伸','MCP    向下'),('中间关节','PIP       向下'),('末端关节','DIP       向下'),('指根侧摆','ABD     横向')]):
 i=[0,2,3,1][j];y=719+j*111
 if i==2:rr(54,y-53,1388,108,'#EAF7F4',13)
 tx(78,y-17,n,28)
 tx(78,y+21,s,21,gray,False)
 for k,col in enumerate([slate,aqua]):
  w=290*f[k,i,1]
  row=y-22+k*44
  rr(297,row-12,w,24,col,6)
  tx(312+w,row,'%.2f–%.2f'%(f[k,i,1],f[k,i,0]),24,col)
 tx(1419,y,'−%.0f%%'%((1-new[i]/old[i])*100),30,'#AB4B30',True,'rm')
rr(40,1152,1417,133,dark)
tx(75,1194,'整指可向下施加的力，取三个屈伸关节中最小的一项',27,white)
tx(74,1243,'R30   1.63–1.64 N     →     A11   0.85–0.87 N',35,'#77E0C8')
tx(1416,1244,'侧摆不计入下压力',23,white,False,'rm')
tx(46,1333,'按 A11 的 13,376 个触底接触采样点折算。图中两代装配未按同一比例显示。实际效率、持续出力和温升待测。',23,gray,False)
im.save(O/'force.png',optimize=True)
