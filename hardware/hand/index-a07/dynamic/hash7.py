from pathlib import Path
import hashlib,os,json
D=Path(__file__).resolve().parent
K=D.parent
sources=[K/'fixed.npz',K/'fixed.json',K/'shell7.npz',K/'shell7.json',K/'electronics/endpoints.json',K/'electronics/pinout.csv',K/'electronics/mcp.npz',K/'electronics/mcp.json',K/'mech/delta.npz',K/'mech/delta.json',K/'mech/sequence-cofeed.json']
sources+=[K.parent/name for name in ['A04/a4.npz','A04/a4.json','A05/new.npz','A05/new.json','A05/flex/flex.npz','A05/flex/pads.npz','A05/flex/spring.py']]
sources += [K.parent/'r26verify/motion/wuji/meshes/left'/n for n in ['l_wrist.STL','l_index_finger_proximal.STL','l_index_finger_proximal_abd.STL','l_index_finger_middle.STL']]
sources += sorted(D.glob('*.py'))
images=[D/n for n in ['dynamic.npz','continuous.npz','copper.npz','busCu.npz','tailCu.npz','pressTool.npz','joint4.png']]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def report(files):return {os.path.relpath(n,D):sha(n) for n in files}
(D/'hash7.json').write_text(json.dumps({'inputs':report(sources),'generated':report(images)},indent=1))
