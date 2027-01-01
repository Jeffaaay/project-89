from pathlib import Path
V=Path(__file__).resolve().parent
P=V.parents[1]/'A07/visual'
exec((P/'studio.py').read_text(encoding='utf8').replace("Z/'colors.json'","P/'colors.json'"))
data=np.load(V.parent/'shell/example.npz')
sc.cycles.samples=15
K=col('Example')
def make(n,c):return mesh(n,data[n+'_v'],data[n+'_f'],c,K)
i=make('blue','out')
m=make('still','shell')
g=make('moved','shell')
red=make('hit','mag')
for step in [0,1]:
 m.hide_render=red.hide_render=bool(step);g.hide_render=not step
 snap('avoid%d'%step,(-.51,-.84,.48),(31.,19.,-2.),147,1560,1112)
 snap('avoid_top%d'%step,(-.055,-.88,.34),(33.,20.,-6.),165,1536,940)
 i.hide_render=False
m.hide_render=g.hide_render=True;red.hide_render=False
snap('mark',(-.51,-.84,.48),(30.,19.,-3.),83,800,650)

red.hide_render=i.hide_render=True
a=make('secblue','out');b=make('secstill','shell');c=make('secmoved','shell');d=make('sechit','mag')
d.location.x+=.4
for k in [0,1]:
 b.hide_render=d.hide_render=bool(k);c.hide_render=not k
 snap('slot%d'%k,(1.,0,0),(32.,23.,6.5),41,1050,876)
