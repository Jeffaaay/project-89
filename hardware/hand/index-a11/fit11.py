"""A09 sequence with A11 terminal, T2 and A10 pad metal. Sample in 0.060 mm or finer increments."""
from pathlib import Path
import sys,os,inspect
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'A09'))
import install9 as g
g.D11=D
seed=g.start()
for n in ('T2_frame','T2_foot'):
 g.s.Z[n]=g.np.load(D/'sensor/candidate.npz')
 g.s.M.pop(n,None)
g.invalidate()
g.seed=seed
exec(inspect.getsource(g.conductors).replace("patches=dict(np.load(B/'rail/overlay.npz'))","patches={**dict(np.load(B/'rail/overlay.npz')),**dict(np.load(D11.parent/'A10/seat/tip10.npz')),**dict(np.load(D11/'flex/terminal_overlay.npz'))}"),vars(g))
v=inspect.getsource(g.run).split(' # Model all nominally')[0].replace('r=start()','r=seed').replace('ds=.1','ds=.06').replace(" json.dump(r,open(D/'stages.json','w'),separators=(',',':'))","")
exec(v,vars(g))
g.D=D;os.chdir(D)
g.run()
