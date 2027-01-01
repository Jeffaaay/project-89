from sweep import *
a,b=map(solid,map(read_mesh,[mid,dst]))
def extra(ang):
    u=a^b.transform(np.column_stack([matrix(ang),p]))
    assert u.status()==man.Error.NoError
    # x cut just past the outside edge of the common wafer. μm-scale classification only.
    pieces=u.trim_by_plane((1.,0.,0.),-5.99975042).decompose()
    return pieces
angles=np.r_[mn,np.arange(np.ceil(mn),np.floor(mx)+1),mx]
with (base/'separate.csv').open('w',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['deg','extra_volume_mm3','number_components','components_extra_mm3_and_bounds_xyz_mm'])
    for ang in angles:
        pieces=extra(ang)
        row=[ang,sum(q.volume() for q in pieces),len(pieces),[(q.volume(),q.bounding_box()) for q in pieces]]
        if ang in [mn,mx,-36,-35,79,80,0]: print(row)
        w.writerow(row)
for inside,outside in [(-35,-36),(79,80)]:
    for _ in range(16):
        x=(inside+outside)/2
        if extra(x): outside=x
        else: inside=x
    print('local transition', inside,outside)
