"""Stage a fresh numerical study from the adjacent A05 baseline. No download or in-tree mutation."""
from pathlib import Path
import os,sys,subprocess,shutil,hashlib
src=Path(__file__).resolve().parent
def prepare():
 target=Path(sys.argv[1]).resolve()
 base=(Path(sys.argv[2]) if len(sys.argv)>2 else src.parent/'index-a06'/'a05').resolve()
 body=Path(os.environ['WUJI_BODY']).resolve()
 lin=Path(os.environ['LIN_STEP']).resolve()
 assert not target.exists() and not target.is_relative_to(src) and not target.is_relative_to(base)
 w=target/'work';a=w/'A07';old=w/'A05';stub=w/'A04'
 upstream=w/'r26verify/motion/wuji'
 for manifest,rd in [(base/'base'/'inputs.sha256',body),(base/'base'/'motors.sha256',lin),(src/'extra.sha256',body)]:
  for row in manifest.read_text(encoding='utf-8-sig').splitlines():
   key,p=row.split(maxsplit=1)
   assert hashlib.sha256((rd/p).read_bytes()).hexdigest()==key,p
 for n in ('meshes/left','mjcf'):shutil.copytree(body/n,upstream/n)
 for r in (body,body.parent,body.parent.parent,body.parent.parent.parent):
  if (r/'LICENSE').is_file():
   shutil.copyfile(r/'LICENSE',upstream/'LICENSE');break
 assert (upstream/'LICENSE').exists()
 shutil.copytree(base,old)
 # Self-contained relative lookup even from a different shell after prepare.
 config=old/'ref.py'
 code=config.read_text(encoding='utf-8-sig')
 config.write_text(code.replace("W=Path(os.environ.get('WUJI_BODY',D/'ref')).resolve()", "W=D.parent/'r26verify/motion/wuji'"),encoding='utf-8')
 shutil.copytree(src,a,ignore=shutil.ignore_patterns('modules','__pycache__','*.dll','*.log','*.npz','*.png','*.jpg'))
 env=dict(os.environ,WUJI_BODY=str(upstream),LIN_STEP=str(lin),PYTHONUTF8='1')
 def run(p,cmd):subprocess.run([sys.executable,'-B',*cmd.split()],cwd=p,env=env,check=True)
 for s in ('base/build.py step','hardware.py','flex/driver.py','check.py','assembly.py export','swing.py'):run(old,s)
 stub.mkdir()
 for n in ('a4.json','a4.npz','colors.json','A04-axes.step'):shutil.copyfile(old/'base'/n,stub/n)
 dst=target/'outputs/P89-A05';dst.mkdir(parents=True)
 shutil.copyfile(old/'out/A05.step',dst/'A05.step')
 for name in ('electronics/endpoints.py','electronics/mcp.py','mech/rework.py','dynamic/joint7.py','interconnect.py','skin7.py','cover7.py','panel7.py'):run(a,name)
 for name in ['fan7','bus7','tail7','integral7','net7']:run(a/'dynamic',name+'.py')
 for name in ('entry7.py','fullnet.py','inertia7.py calc','motion7.py test'):run(a,name)
 print('A07 ready',a)
if __name__=='__main__':prepare()
