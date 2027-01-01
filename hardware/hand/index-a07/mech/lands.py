from exact import *
def main():
 ss=read()
 rows=[]
 for left,right in [
 ('MCP_rail','MCP_bushing'),('MCP_rail','L1_palmStrut'),('L1_palmStrut','L1_thrustBridge'),('L1_palmStrut','L1_endBridge'),
 ('L1_output','PALM_301'),('L2_keyshaft','MCP_303'),('L2_keyshaft','ARM2_elbow'),('L3_keyshaft','ARM2_elbow'),
 ('L4_keyshaft','ARM4_drive'),('L5_keyshaft','ARM5_drive'),('ARM4_drive','L5_barrel0'),
 ('L3_barrel0','L4_barrel0'),('L3_barrel1','L4_barrel0'),('L3_barrel0','L4_barrel1'),('L3_barrel1','L4_barrel1')]+[(p+'_'+a,p+'_'+b) for p in ['L1','L3','L4','L5']for a,b in [('nose','thrustBridge'),('hub','output' if p=='L1' else 'keyshaft'),('barrel0','nose'),('barrel1','nose')]]+[(p+'_'+a,p+'_'+b) for p in ['L3','L4','L5']for a in ['cheek0','cheek1']for b in ['endBridge','thrustBridge']]:
  x,y=ss[left],ss[right];o=x.fuse(y)
  rows.append([left,right,(x.Area()+y.Area()-o.Area())/2,o.Volume()-x.Volume()-y.Volume(),len(o.Solids())])
 dumpcsv('areas.csv','a b parent_area_mm2 volume_error_mm3 solids',rows)
 print(rows,flush=True)
 load=[]
 for row in list(csv.DictReader(open(A5/'force/head.csv',encoding='utf-8-sig'))):
  a=row['axis'];t=float(row['joint_mNm'])
  # Surface shear traction lower bound on a coaxial shoulder / circular shaft.
  if a=='MCP':
   for name,r,area in [('crank',.94,math.pi*.94**2),('rocker',.94,math.pi*.94**2),('hub',.94,2*math.pi*.94*3.32),('elbow',1.85,rows[6][2])]:
    load.append([row['load'],a,t,name,r,area,t/(r*area)])
  else:
   for name,r,area in [('hub',.94,2*math.pi*.94*3.06),('arm',1.85,rows[8 if a=='PIP' else 9][2])]:
    load.append([row['load'],a,t,name,r,area,t/(r*area)])
 dumpcsv('torque-limits.csv','case axis joint_mNm connection r_mm nominal_mm2 min_surface_traction_MPa',load)
if __name__=='__main__':main()
