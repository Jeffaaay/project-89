import sys
sys.dont_write_bytecode=True
from seat import *
sys.path.insert(0,str(A/'electronics'))
from board import Board
from kiutils.board import Board as KBoard
def change():
 b=Board.load('M5')
 ts=[i for i,t in enumerate(b.tracks)if t['n']=='MOSI' and t['l']=='B']
 print('baseline',b.check())
 old=sum(math.dist(b.tracks[i]['a'],b.tracks[i]['b'])for i in ts)
 rem=ts[-3:]
 b.tracks=[t for i,t in enumerate(b.tracks)if i not in rem]
 for a,z in [((1.,1.25),(.80,1.25)),((.80,1.25),(.70,1.15))]:b.track('MOSI','B',a,z,.065)
 new=sum(math.dist(q['a'],q['b'])for q in b.tracks if q['n']=='MOSI' and q['l']=='B')
 chk=b.check()
 print('after',chk,old,new)
 assert not chk['opens']and not chk['bad']
 q=json.loads((A/'electronics/M5.json').read_text())
 q['tracks']=[{k:v for k,v in t.items()if k!='p'}for t in b.tracks]
 (D/'M5.json').write_text(json.dumps(q,indent=1))
 src=(A/'electronics/M5.kicad_pcb').read_text()
 left=src.index('(segment (start 101.000000 98.750000)')
 right=src.index('\n',src.index('(segment (start 100.775000 98.850000)',left))
 dst=src[:left]+'''(segment (start 101.000000 98.750000) (end 100.800000 98.750000) (width 0.065) (layer "B.Cu") (net 6))
(segment (start 100.800000 98.750000) (end 100.700000 98.850000) (width 0.065) (layer "B.Cu") (net 6))'''+src[right:]
 assert 'pad_to_mask_clearance 0.015' in dst
 (D/'M5.kicad_pcb').write_text(dst)
 board=KBoard().from_file(str(D/'M5.kicad_pcb'))
 print('segments and vias',len(board.traceItems))
 assert len(board.traceItems)==chk['segments']+chk['vias']
 (D/'check_board.json').write_text(json.dumps(dict(result=chk,MOSI_B_before_mm=old,MOSI_B_after_mm=new),indent=1))
if __name__=='__main__':change()
