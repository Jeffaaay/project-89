from replay import *
from itertools import product
def benchmark():
 (P/'setup.bin').write_bytes(bytes(setup()))
 subprocess.run(['gcc','-std=c11','-Wall','-Wextra','-pedantic','-Werror','-O2','bench.c','kernel.c','-o','bench.exe'],check=True)
 with open('hostbench.csv','wb')as fp:subprocess.run([P/'bench.exe'],stdout=fp,check=True)
def timing():
 rows0=rows(R/'transactions.csv')
 g=[r for r in rows0 if r['kind']=='pairs']
 out=[];clocks=[]
 for i in range(4):
  trigger=float(g[i]['start_us']);end=float(g[4+i]['end_us'])
  clocks.append(dict(axis=i+2,trigger_us=trigger,pointer_decoded_estimate_us=trigger+45,X_proxy_us=trigger+143,Y_proxy_us=trigger+199,Z_proxy_us=trigger+255,read_start_us=float(g[4+i]['start_us']),ready_us=end,atomic_tick_us=2000,use_tick_lag1_us=3000,age_min_to_publish_proxy_us=3075.-trigger-255,age_max_to_publish_proxy_us=4075.-trigger-143,spi_latch_us=8.3*i,spi_done_us=8.3*(i+1)))
 write('epochs',clocks)
 for r in rows(R/'timing.csv'):
  if r['mode']!='pairs' or float(r['overhead_us'])!=10 or r['wait_us']!='300' or r['crc']!='1':continue
  freq=int(r['kHz']);tend=float(r['I2C_end_us'])
  assert abs(2000-tend-66.4-float(r['slack_us']))<1.e-6
  for cpu,extra,retry in product([20,41.8,80],[0,10],[0,1]):
   repeat=retry*(99000/freq+10)
   total=tend+8*extra+repeat;slack=2000-total-66.4-2*cpu
   out.append(dict(kHz=freq,local_control_budget_us=cpu,extra_per_tx_us=extra,result_retries=retry,I2C_end_us=round(total,3),ungated_bulk_budget_us=round(slack,3),frame_ready_margin_us=round(2000-total,3),publication_us=round(33.2+cpu,3),bulk_pass=int(slack>=-1.e-8),exact_A08_schedule=int(freq==400 and not extra and not retry)))
 write('budget',out)
 assert len(out)==48
 ext=rows(P/'host_pads.csv')
 assert len(ext)==87 and len(set(r['pad']for r in ext))==87
 for net1,net2,ref in [('MCU_CLK','SCLK',1),('MCU_IN','MISO',2),('MCU_OUT','MOSI',3),('VSENS_3V53','SDA',4),('VSENS_3V53','SCL',5)]:
  pins=rows(E/'pinout.csv')
  assert {r['net']for r in pins if r['board']=='BENCH' and r['ref.pin'].startswith(f'E_R{ref}.')}=={'E_'+net1,'E_'+net2}
 cap=rows(R/'capacitance.csv')
 print('caps',[(v['design'],v['net'],v['screen']) for v in cap if v['design']=='A08'and v['net']=='SDA'])
if __name__=='__main__':
 benchmark();timing()
