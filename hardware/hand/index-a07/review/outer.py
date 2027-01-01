from sweep import *
A,B=map(read_mesh,[mid,dst])
outside=max(B.split(only_watertight=False,repair=False),key=lambda x:len(x.faces))
a,b=map(solid,[A,outside])
with (base/'dip.csv').open('r') as f: rows=list(csv.DictReader(f))
diff=[]
for row in rows:
    u=a^b.transform(np.column_stack([matrix(float(row['q_deg'])),p]))
    diff.append(abs(u.volume()-float(row['mid_dist_mm3'])))
print('Outer-only max volume difference [mm^3]',max(diff),'N=',len(diff))
