"""Water boundaries shared by the surface, shore planting and walking.

The paving along T4 and the low island have different heights. In the
map the island is a hole in the lake. Keep that hole separate from all
the ground supporting the elevated teaching district.
"""
from math import atan2,pi,dist
from random import Random

import shapely
from shapely.geometry import Polygon,Point,LineString

from .catalogue import BASE,shape,way
from .model import parts,shift,shade,path_points
from .land import outline
from .circulation import add_walls
from .trees import shrub

PONDS=(214485156,214485161,214485162,850735214,1135574491,1135804395,
       1239888350,1239888351,1239888352,1239888363)
# The rail stays nearly straight under the projecting classroom. It
# returns behind the two short planting shelves toward the bridge.
FRONT=((-22.43,3.485),(7.10,6.215),(35.447,7.987),(35.73,11.972),
       (47.24,12.16),(48.96,16.887),(53.298,20.84),(56.19,22.429))


def basins(w):
    from .society_court import datum
    f=datum(w)
    bodies=[shape(body['rings']) for body in BASE['waters']]
    # Extend water to the retaining wall where the map generalises the
    # narrow apron. Terminate the correction within the mapped water.
    bay=Polygon([f.at(x,y)for x,y in [
        *FRONT[1:5],(49.061,16.937),(48.92,18.179),(35.13,15.994),
        (23.46,13.427),(12.071,12.397),(6.913,8.03)]])
    from .court_stone import inlet
    from .library_terrace import recess
    bodies[0]=bodies[0].union(bay).union(inlet(f)).union(recess())
    w.islands=shapely.union_all([Polygon(g)for poly in parts(bodies[0]) for g in poly.interiors])
    w.lake_bodies=bodies+[way(i) for i in PONDS]
    w.lakes=shapely.union_all([*w.lake_bodies,way(1378319853)])


def marsh(w,body,idx):
    """A soft edge on the outlying ponds, with grouped beds of emergent rushes."""
    rng=Random(idx)
    edge=body.buffer(1.438,quad_segs=3).difference(body)
    w.slab(edge,.013,.139,'667745','meadow')
    w.exclusion.append(body)
    for poly in parts(body):
        for pt,a in path_points(LineString(poly.exterior),9.17):
            if rng.random()<.36:continue
            for j in range(14):
                q=shift(pt,a,rng.uniform(-2.617,2.617),rng.uniform(-.46,.73))
                h=rng.uniform(.521,1.427)
                col=rng.choice(('759343','9c9e56','667e38','7d943d','798339'))
                w.item('tuft',q,.129,.811,.787,h,col,rng.uniform(0,2*pi),'foliage')
                if j%3==0:
                    shrub(w,q,h*.56,.129,col,width=1.427,lod=1)


def bed(w,f,x,X,d,D,z,seed):
    from .court_wings import rect
    p=rect(f,x,X,d,D)
    w.slab(p,.034,z-.141,'8c8f80','stone')
    w.slab(p,z-.15,z-.04,'55422e','surface')
    w.rim(p,z-.106,z,.126,'b5b29f','stone')
    rng=Random(seed)
    for i in range(round(p.area*11)):
        u=rng.uniform(x+.083,X-.084)
        v=rng.uniform(d+.076,D-.09)
        q=f.at(u,v)
        tall=u<x+1.34 or v>D-.53
        if tall and i%2:
            h=rng.uniform(.41,.913)
            w.item('tuft',q,z-.11,.538,.608,h,rng.choice(('899541','719042','688036')),
                   rng.random()*2*pi,'foliage',1)
        else:
            c=rng.choice(('883831','a14933','752e22','712c23','a35331','8c4032')) if not tall else '6c8635'
            shrub(w,q,rng.uniform(.241,.45),z-.045,c,width=.567,lod=1)
    add_walls(w,[(p,.147,z+.53)])


def shoreline(w,apron,top):
    """Panel seams, face drains, clamp-mounted glass, lamps and wetland shelves."""
    from .society_court import datum
    from .library import funnel_lamp
    from .facade import Elevation
    f=datum(w)
    w.use('T4_quay')
    rng=Random(782)
    for j,((x,y),(X,Y)) in enumerate(zip(FRONT,FRONT[1:])):
        p,q=f.at(x,y),f.at(X,Y)
        axis=atan2(q[1]-p[1],q[0]-p[0])
        face=Elevation(w,p,axis,dist(p,q),clip=False)
        n=max(1,round(face.l/1.318))
        spacing=face.l/n
        # Each pale ashlar is individually backed. A narrow continuous
        # channel and the separation between panes survive at low angles.
        face.band(.686,.038,1.172,.125,'777e7e','metal')
        face.band(top-.05,.008,.143,.412,'b9b9af','surface')
        face.band(.222,.103,.124,.157,'4e605e','slate')
        for i in range(n):
            u=(i+.5)*spacing
            face.box(u,.684,.094,spacing-.013,1.02,.121,shade('c9c6bd',rng.uniform(.91,1.03)),'surface')
            if i%3==1:
                face.box(u,.479,.173,.16,.077,.119,'65686a','screen')
            face.box(u,top-.036,.039,spacing-.011,.114,.366,'d6d3c7','surface')
            for h in (.342,.412):
                face.box(u,h,.179,spacing+.002,.028,.042,'878177','metal',1)
            # The glass shoes are set back from the coping on the T4 side.
            face.box(u,top+.521,-.142,spacing-.083,.936,.032,'8aa8a0','balustrade')
            for k in (-1,1):
                for h in (.156,.792):
                    face.box(u+k*(spacing*.5-.065),top+h,-.136,.124,.044,.076,'a3a79f','metal',1)
        for i in range(n+1):
            u=i*spacing
            face.box(u,top+.513,-.165,.053,1.071,.081,'676f6d','metal')
            face.box(u,top+.088,-.171,.095,.199,.112,'93958f','metal')
            face.box(u,top+.028,-.168,.151,.034,.178,'686965','metal',1)
        face.band(top+1.073,-.167,.046,.078,'b5b9b1','metal')
        face.band(top+1.042,-.163,.032,.053,'686b68','metal')
        rail=LineString([face.at(0,-.163),face.at(face.l,-.163)]).buffer(.071,cap_style=2)
        add_walls(w,[(rail,.124,top+1.112)])
    for x,X,d,D,h,s in ((-3.954,5.524,5.29,7.612,.688,432),
                        (35.984,40.829,12.061,14.967,.671,439),
                        (43.43,47.159,12.104,14.832,.643,516)):
        bed(w,f,x,X,d,D,h,s)
    for i,(x,d) in enumerate(((-14.66,2.998),(-4.824,4.06),(5.741,5.261),(15.412,5.811),
                               (25.948,6.426),(34.209,6.821),(42.728,10.916))):
        pt=f.at(x,d)
        if not apron.contains(Point(pt)):continue
        funnel_lamp(w,pt,top)
        add_walls(w,[(Point(pt).buffer(.115),top,top+2.579)])
        if i in (0,3,6):
            face=Elevation(w,pt,f.a,1.)
            face.box(.328,top+1.784,0,.561,1.059,.04,'31729f','surface')
            face.sign('BNBU',top+1.826,.049,.471,.119,'ecefeb',.328)
            for h in (1.221,2.332):face.box(.302,top+h,0,.698,.047,.052,'c2c5c2','metal')
    for u in (-8.814,16.174,28.54,47.188):
        p=f.at(u,4.431 if u<0 else 5.227+u*.024)
        w.box(p,top+.018,.476,.413,.031,'535b60',f.a,'surface')
        for j in range(8):w.box(shift(p,f.a,.05*j-.17),top+.049,.021,.394,.023,'878788',f.a,'metal',1)
    # Small red hydrant on the corner beyond the cafe terrace.
    pt=f.at(-5.849,4.178)
    w.pole(pt,top,top+.794,.11,'bb241a','metal')
    w.pole(pt,top+.764,top+.835,.142,'e44233','metal')
    w.pole(pt,top+.803,top+.891,.068,'993626','metal')
    w.box(pt,top+.613,.351,.169,.144,'c6321f',f.a,'metal')
