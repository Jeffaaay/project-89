from pathlib import Path
import subprocess,sys,os,hashlib
D=Path(__file__).resolve().parent
os.chdir(D)
files=['endpoints.py','mcp.py']
if '--route' in sys.argv:
 subprocess.run(['g++','-O3','-shared','-static','-o','path.dll','path.cpp'],check=True)
 files.append('reroute.py')
if '--mcp' in sys.argv:files.append('checkmcp.py')
files+=['export.py','reverse.py','dc.py','rail.py','laminate.py','atlas.py','circuit.py']
for f in files:
 subprocess.run([sys.executable,'-B',f],check=True)
inputs=[D.parent/'dynamic'/n for n in ['resistance7.csv','busres.csv','tailres.csv']]+[D/(n+'.json')for n in ['M1','M3','M4','M5','T2','T3','T4','T5','CELL','SIG','BENCH']]
with open('sha256.txt','w')as out:
 for p in inputs:out.write(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(D.parent).as_posix()+'\n')
