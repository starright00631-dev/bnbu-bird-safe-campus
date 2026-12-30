"""Junction opposite Shakespeare House, BNBU Living Area photo 22.

The aligned view down the paved lane looks between the screened V28
stair and the medical office on the V25 podium. The photo supports a
level threshold and a clear sight line along the residential street.
Only the adjoining road lines come from the map. Slopes farther east
and the join to the academic terrace are interpolated in the model.
"""
from math import atan2,dist,cos,sin,pi
from random import Random
from shapely.geometry import Point,LineString,Polygon
import shapely
from .catalogue import WAYS,way
from .square import SQUARE,shape,at,uv,surface
from .grounds import grade
from .levels import plane,strip,plinth
from .facade import Elevation,WHITE
from .land import outline
from .model import shift,path_points,parts,shade
from .stonework import joints
from .circulation import add_walls
from .trees import shrub

STREET=.134
# One border is shared by the upper forecourt and the side of the
# bank. The other stops short of Virtue Road. Stations are in the
# square's coordinates, u along Changsheng Road and v towards the gate.
RIDGE=((-212.879,7.468),(-205.23,41.015),(-199.13,55.73),
       (-164.,63.34),(-139.,68.216),(-119.,71.744),(-119.,172.))
TOE=((-222.51,9.11),(-215.7,34.21),(-209.17,50.41),
     (-197.24,66.87),(-191.314,72.02),(-189.441,74.835),(-166.,172.))
APPROACH=1256778265
HINGE=1256778267
CHANGSHENG=664082925
VIRTUE=1238241278


def line(i):
    return LineString(WAYS[i]['xy'])


def apron_cut():
    return shape(*RIDGE,(-119.,236.),(-355.,236.),(-355.,7.468))


def grade_patch(w,control,road,pave,foot,margin):
    a,b,c=[at(x,y) for x,y,_ in control]
    face=Polygon([a,b,c])
    za,zb,zc=[k[2] for k in control]
    x,y=b[0]-a[0],b[1]-a[1]
    u,v=c[0]-a[0],c[1]-a[1]
    dx=((zb-za)*v-(zc-za)*y)/(x*v-y*u)
    dy=(x*(zc-za)-u*(zb-za))/(x*v-y*u)
    intercept=za-dx*a[0]-dy*a[1]
    def z(off):
        return lambda x,y:dx*x+dy*y+intercept+off
    # Clip the road, paving, margin and paint to exactly the same planes.
    grade(w,face,z(-.039),.133,'809852','meadow',True)
    grade(w,margin.intersection(face),z(-.025),.018,'bcafa0','stone')
    grade(w,road.intersection(face),z(-.009),.022,'807e79','asphalt')
    grade(w,pave.intersection(face),z(-.012),.031,'c5c2b8','paving')
    grade(w,foot.intersection(face),z(.021),.061,'ccc8b9','paving')
    points=[[round(x,6),round(y,6)] for x,y in (a,b,c,a)]
    w.access.setdefault('inclines',[]).append([points,dx,dy,intercept])
    w.exclusion.append(face)


def hillside(w):
    w.use('Changsheng_verge')
    # Drop away from the classroom bank to the residential entrance
    # along the approach, not across the line of bollards.
    road=w.roads.union(line(CHANGSHENG).buffer(3.573,cap_style=2))
    margin=road.buffer(.326)
    foot=line(HINGE).buffer(1.856,cap_style=2)
    pave=w.paving.difference(road).difference(foot)
    top=[(*p,SQUARE) for p in RIDGE]
    base=[(*p,STREET) for p in TOE]
    for i in range(len(RIDGE)-1):
        for triangle in ((top[i],top[i+1],base[i+1]),(top[i],base[i+1],base[i])):
            grade_patch(w,triangle,road,pave,foot,margin)
    # Blend into the road beyond the southern boundary.
    grade_patch(w,(top[-1],(-119.,209.,.105),base[-1]),road,pave,foot,margin)
    grade_patch(w,(base[-1],(-119.,209.,.105),(-180.,209.,.105)),road,pave,foot,margin)
    grade_patch(w,(top[0],base[0],(-205.43,-3.516,SQUARE)),road,pave,foot,margin)
    grade_patch(w,((-205.43,-3.516,SQUARE),base[0],(-217.04,-3.516,STREET)),road,pave,foot,margin)
    # A flush continuation at the classroom landing.
    g=foot.intersection(w.south_terrace)
    w.slab(g,SQUARE+.012,SQUARE+.049,'d2cfc5','paving')
    entrance(w)


def entrance(w):
    """Stone apron, pedestrian margins and the photographed row of posts."""
    from .trees import tree
    from .stonework import flags
    from .model import edges
    g=next(parts(w.sites['V28'][2].simplify(.15)))
    a,angle,length=next((p,a,l) for p,a,l in edges(g) if l>50 and 2.39<a<2.5)
    f=Elevation(w,a,angle,length,clip=False)
    def poly(*points):
        return Polygon([f.at(*v) for v in points])
    w.use('V28_gate')
    # Use the same green island and service lane as the map, with a
    # flared pedestrian apron near the bollards. The bollards replace
    # the lane markings in this view.
    clinic=way(1256778263)
    avenue=LineString(WAYS[APPROACH]['xy'][:5])
    spur=LineString(WAYS[VIRTUE]['xy'][7:9])
    road=avenue.buffer(4.01,quad_segs=8).union(spur.buffer(3.132))
    square=poly((-14,2.04),(-1.31,1.284),(3.457,3.763),(9.31,3.621),
                (9.34,13.354),(4.15,14.095),(1.795,17.344),(-6.05,17.594),(-14,11.296))
    ground=road.union(square).difference(clinic)
    verge=poly((-4.63,1.155),(-.167,.046),(52.711,.082),(56.412,4.195),
               (3.745,4.118),(-.382,2.489),(-4.615,2.504))
    paved=ground.difference(verge).difference(w.base)
    plinth(w,paved,STREET,'898987')
    flags(w,paved,STREET+.008,f.at(8.41),angle,.562,.299,seed=49,dated=True,
          palette=lambda i,j:'a19f9b' if i%18 else 'b0ada4')
    plinth(w,verge,STREET+.097,'a29b89')
    core=verge.buffer(-.182,join_style=2)
    flags(w,core,STREET+.108,f.at(8.41),angle,.248,.185,seed=80,
          palette=lambda i,j:'b77860' if i%13 else 'ac6f62')
    w.slab(verge.difference(core),STREET+.099,STREET+.116,'d7d2c4','stone')
    # The vestibule brick continues around the screened end wall.
    # Follow the slight angle of the adjoining facade.
    street=Elevation(w,(-49.943,-83.5834),.885213,13.017,clip=False)
    run=strip(street.at(-1.,3.02),street.at(13.8,3.02),3.768)
    brick=run.difference(verge).difference(ground).difference(w.base)
    plinth(w,brick,STREET+.09,'b67f60')
    joints(w,brick,STREET+.098,street.start,street.a,.271,.15,'875d4b',width=.009)
    w.rim(brick,.104,STREET+.101,.13,'c0b9a9','stone')
    ext=poly((8.,12.28),(3.11,14.64),(3.36,18.936),(7.83,21.56),
             (22.48,16.1),(33.44,12.46),(24.21,12.18))
    green=clinic.union(ext).difference(avenue.buffer(4.062)).difference(spur.buffer(2.958))
    w.slab(green,.021,.212,'75934f','meadow')
    surface(w,green,.212)
    w.exclusion.extend([ground.buffer(4.9),green.buffer(3.381),street_wall(street,0,6.3)])
    # Small stainless steel posts, a paired set and a clear offset
    # walking gap. Keep both curb margins and the central aisle open.
    feet=[]
    for v in (3.553,5.469,6.944,7.54,10.632,12.513):
        pt=f.at(8.447,v)
        for z,h,r,c in ((0,.042,.179,'505252'),(.041,.664,.151,'b2b4b3'),
             (.401,.088,.154,'eeae28'),(.616,.041,.154,'535254'),(.7,.024,.152,'eee9dd')):
            w.pole(pt,.142+z,.142+z+h,r,c,'metal')
        feet.append((Point(pt).buffer(.154),.14,.87))
    add_walls(w,feet)
    for d in (4.297,11.926):
        w.box(f.at(20.279,d),.157,23.414,.091,.011,'eee6cf',angle,'mark')
    sign=Elevation(w,f.at(10.021,14.175),angle+pi/2,1.092,clip=False)
    sign.box(.552,.993,0,1.081,1.691,.22,'494949','slate')
    for i in range(10):
        sign.band(.269+.129*i,.12,.029,.022,'c0b59c','stone',1)
    sign.box(.372,2.06,.042,.758,1.051,.267,'68a741','frame')
    sign.sign('⌃',2.184,.201,.354,.268,WHITE,.37)
    sign.sign('会',1.857,.201,.287,.282,WHITE,.37)
    # Low planting in front of the staircase and the foot of the lawn.
    for j in range(41):
        p=street.at(j*.183,2.32)
        shrub(w,p,.73,.208,'5f803c',width=.773,lod=1)
    for j in range(95):
        p=f.at(1.523+j*.498,1.89)
        shrub(w,p,.28,.193,'738a4b','lily',.46)
    for x,d,h in [(11.928,14.713,5.73),(21.32,15.56,6.163),(29.81,13.611,6.92),
                  (15.42,2.382,4.081),(29.284,2.366,4.51),(44.71,2.437,5.23)]:
        tree(w,f.at(x,d),h,.217,'slim' if d<4 else 'broad')
    tree(w,street.at(7.49,2.519),8.55,.22)
    tree(w,(-37.96,-43.36),9.63,.225)
    for v in (3.747,13.644):
        w.use('V28_gate')
        q=f.at(10.432,v)
        w.pole(q,.142,3.101,.051,'414445','metal')
        w.pole(q,2.992,3.474,.131,'fef2d9','lamp')
        w.pole(q,3.463,3.552,.182,'424649','metal')
    approach_light(w,(-31.713,-59.024),angle)


def street_wall(f,d0,d1):
    return Polygon([f.at(x,y) for x,y in ((-2,d0),(f.l+2,d0),(f.l+2,d1),(-2,d1))])


def approach_light(w,q,a):
    w.pole(q,.085,.731,.155,'b5b9b6','metal')
    w.pole(q,.704,9.05,.096,'bfc1c0','metal')
    for s in (1,-1):
        p=(*q,7.854)
        for i in range(1,10):
            t=i/9
            end=(*shift(q,a,0,s*t*2.438),7.854+1.901*t-1.523*t*t)
            w.bar(p,end,.067,.057,'adadab','metal')
            p=end
        r=shift(q,a,0,s*2.546)
        w.box(r,8.198,.367,.844,.118,'666965',a,'metal')
        w.box(r,8.131,.304,.756,.071,'f4e4bf',a,'lamp')
    for z in (6.92,4.14):
        w.box(shift(q,a,0,.57),z,.094,1.409,.069,'aaaaa8',a,'metal')
    w.box(shift(q,a,0,.695),5.53,.058,1.067,2.741,'376883',a,'fabric')
