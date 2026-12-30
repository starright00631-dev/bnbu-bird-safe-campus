"""The upper residential square, crossed by mapped footways 1091010389
and 1201597832. Limits of the raised area and planting are inferences from
the public aerial tour and Arts Hill pool photo.
"""
from math import pi,sin,cos,atan2,dist
from random import Random

import shapely
from shapely.geometry import Polygon,Point,LineString
from .residence_fronts import front
from .court_wings import rect
from .catalogue import WAYS
from .model import edges,parts,shift
from .land import outline,rail
from .landmarks import stairs
from .grounds import bench
from .levels import plinth,slope_rail,strip,ramp,plane
from .house_levels import CENTRE,SHELF,UPPER as Z
from .excellent_road import PROFILE,EAST,north,edge,SIDE,flanked_steps
from .circulation import add_walls
from .facade import Elevation
from .trees import shrub,tree

LIP=2.974
FOOT=5.118
FACE=6.369
WEST=-15.647
EAST_STAIR=60.281
LOW_STAIR=(204.26,87.1)
HIGH_STAIR=(210.611,91.034)
ENTRANCE=(203.1,70.99)
TURN=(211.819,72.715)
SECOND=(214.52,76.804)
LANDING=(212.866,86.782)


def outline_court(f):
    # The top landing interrupts the foreground rail at either end. Leave
    # an open recess for each flight and a second one for the plaza steps.
    area=Polygon([f.at(x,d) for x,d in (
        (-33.156,-12.374),(-25.384,-4.1),(-20.962,-1.06),(-16.967,2.934),
        (-11.7,LIP),(61.488,LIP),(68.842,-9.969),(68.842,-66.048),
        (62.79,-71.47),(46.51,-80.19),(30.51,-87.35),(-32.54,-90.94),
        (-32.91,-44.553))])
    for x in (WEST,EAST_STAIR):
        area=area.difference(rect(f,x-1.135,x+1.135,.286,5.136))
    recess=LineString([TURN,(215.23,73.39),SECOND,LANDING]).buffer(2.102,join_style=2,cap_style=2)
    area=area.difference(recess)
    area=area.difference(strip(LOW_STAIR,HIGH_STAIR,5.017))
    rear=LineString(WAYS[664082919]["xy"][32:38]).buffer(3.236,join_style=2)
    return area.union(rear)


def court(w):
    w.use('Residence_square')
    f=front(w,w.sites['V16'][2])
    at=f.at
    # Faces towards Excellence Road, from the stepped entrance to the grass
    # slope. Keep the service road around the hill on the lower grade.
    fbase=outline_court(f)
    w.v16_court=fbase
    houses=shapely.union_all([w.sites[k][2] for k in ('V15','V16')])
    assert fbase.buffer(.1).contains(houses)
    plinth(w,fbase,Z,'bcb9b1')
    lower_terrace(w,f,fbase)
    w.use('Residence_square')
    # Planting islands and diagonal strips of red brick in front of V15.
    square=rect(f,-31.36,2.61,-40.419,-3.643).intersection(fbase).difference(houses)
    accent=Polygon([at(*pt) for pt in [(-13.47,-9.781),(-4.299,-1.33),(-1.512,-26.49)]])
    w.slab(accent.intersection(square),Z,Z+.051,'cd7962','paving')
    w.slab(Polygon([at(*pt) for pt in ((-33,-15),(-26,-40),(-7,-37),(-13,-24))]).intersection(square),
           Z,Z+.046,'b88a75','paving')
    # Leading path, small strips of paving and the walk between buildings.
    route=LineString(WAYS[1091010389]['xy']).buffer(2.343,join_style=2)
    route=route.union(LineString(WAYS[1201597832]['xy']).buffer(1.91))
    apron=route.intersection(fbase).difference(houses)
    w.slab(apron,Z+.008,Z+.059,'cfcabc','paving')
    open_area=fbase.difference(square).difference(houses.buffer(2.142,join_style=2)).difference(route.buffer(.121))
    open_area=open_area.difference(LineString(WAYS[664082919]["xy"][31:38]).buffer(2.508,join_style=2))
    w.slab(open_area,Z,Z+.074,'88a34e','meadow')
    w.rim(open_area,Z+.033,Z+.095,.153,'d3c9b0','stone')
    w.slab(rect(f,.9,55.96,2.192,3.299),Z+.02,Z+.098,'696e6d','paving')
    for k in range(8):
        x=-28.68+k*3.73
        joint=rect(f,x-.054,x+.054,-18.601,-6.228).intersection(square)
        w.slab(joint,Z+.037,Z+.067,'d8d3c7','stone',1)
    # The mottled brick band widens towards the V15 lobby.
    brick_walk=Polygon([at(x,d) for x,d in ((-32.915,-15.542),(-27.44,-26.28),(-17.75,-27.841),(-16.21,-33.127),(-6.21,-32.217),(-3.135,-26.478),(-19.105,-21.128),(-28.91,-13.7))]).intersection(square)
    for c in ('bd9b86','bc8c78'):
        w.slab(brick_walk,Z+.041,Z+.065,c,'paving')
        brick_walk=brick_walk.buffer(-.193)
    speckles=Random(314)
    for i in range(2436):
        x,d=speckles.uniform(-33,-3),speckles.uniform(-33,-13.412)
        x=round(x/.364)*.364;d=round(d/.219)*.219
        if brick_walk.contains(Point(at(x,d))):
            f.box(x,Z+.076,d,.352,.021,.209,speckles.choice(('e0d1c0','b96f54','c1b4a6','a15c48','bc846f')), 'paving',1)
    # Drain running across the red paving, metal posts and stepped seat.
    f.box(-20.07,Z+.077,-17.45,15.116,.033,.139,'595956','screen',1)
    bed=Polygon([at(*p) for p in [(-25.09,-31.6),(-17.74,-31.214),(-16.018,-28.72),(-19.33,-25.17),(-26.87,-25.368)]]).difference(houses.buffer(.203)).difference(route)
    if bed.area>1:
        w.slab(bed,Z+.052,Z+.286,'b2785b','stone')
        w.slab(bed.buffer(-.254),Z+.267,Z+.327,'5f803d','turf')
        w.rim(bed,Z+.29,Z+.412,.328,'b27554','frame')
    # Trees are planted on the higher level, leaving the steps in view.
    rng=Random(736)
    for x,d,h in ((-28,-30,7.73),(-4,-22,5.9),(-31,-46,6.55),(-13,-64,7.64),(-18,-56,5.86),
                  (-26.72,-20.91,7.411),(18,-50.35,6.4),(6,-46,5.188),(18,-39,6.4),(32,-30,6.2),(66.312,-9.6,4.166)):
        pos=at(x,d)
        if houses.distance(Point(pos))<2.043 or route.contains(Point(pos)):continue
        tree(w,pos,h,Z+.038,'blossom' if x==-28 else 'broad','Residence_square')
        w.slab(Point(pos).buffer(1.083),Z+.058,Z+.267,'cbbba9','paving')
        w.slab(Point(pos).buffer(.962),Z+.249,Z+.301,'778441','turf')
        for j in range(13):
            shrub(w,shift(pos,j*2.4,.701),rng.uniform(.301,.513),Z+.256,'7a9844','tuft',.563)
    bench(w,at(-26,-28.03),f.a,Z+.087)
    bench(w,at(-26,-24.19),f.a,Z+.093)

def landing_steps(w,p,q,b,t,width):
    """Split the long approaches at a level stone landing, as in Living Area 19."""
    from .stonework import flags
    a=atan2(q[1]-p[1],q[0]-p[0])
    l=dist(p,q)
    half=.914 if p==SECOND else .687
    start=shift(p,a,l*.5-half)
    end=shift(p,a,l*.5+half)
    z=(b+t)*.5
    flanked_steps(w,p,start,b,z,width,hand=p!=SECOND)
    plinth(w,strip(start,end,width),z,'c1bbaf',low=b-.088)
    flags(w,strip(start,end,width),z+.012,start,a,half,.511,joint=.008)
    flanked_steps(w,end,q,z,t,width,hand=p!=SECOND)
    for s in (-1,1):
        u,v=(shift(pt,a,0,s*(width*.5+.036)) for pt in (start,end))
        w.bar((*u,z+.088),(*v,z+.088),.193,.267,'e0d8c9','stone')
        if p!=SECOND:
            slope_rail(w,u,v,z+.09,z+.09,False,True)
        else:
            # Low stone cheeks at the broad flight. Pale cap, warm wall and
            # short horizontal rails only at the upper corners.
            for x,y,lo,hi in [(p,start,b,z),(start,end,z,z),(end,q,z,t)]:
                r,h=(shift(pt,a,0,s*(width*.5+.081)) for pt in (x,y))
                w.bar((*r,lo+.239),(*h,hi+.239),.191,.547,'c49d78','stone')
                w.bar((*r,lo+.539),(*h,hi+.539),.218,.065,'e2dbce','stone')
            slope_rail(w,v,shift(q,a,0,s*(width*.5+.036)),z+.52,t+.52,False,True,h=.674)
    if p==SECOND:
        head=strip(q,shift(q,a,3.089),width+.16)
        palette=('b77c66','deb393','c4b7a5','dacab6','e5d195','a89d95')
        flags(w,head,t+.086,q,a,.239,.214,palette=lambda i,j:palette[(i*31+j*j*23+j*17+i*j*67)%6],joint=.011)


def lower_terrace(w,f,upper):
    """Model the foreground in three pieces: the planted triangles at the
    steps, the sloping lattice and the tall, panelled white wall below it."""
    w.use('V16_retaining_wall')
    at=f.at
    west=Polygon([at(x,d) for x,d in ((-34.1,2.75),(-25.1,5.046),(-11.12,FACE),(-10,-3.6),(-29.61,-15.9),(-34.1,-9.4))])
    deck=west.union(rect(f,-12.98,61.827,-2.12,FACE)).union(rect(f,60.,67.,-5.2,3.541))
    toe=LineString([TURN,(215.23,73.39),SECOND]).buffer(2.24,join_style=2,cap_style=2)
    deck=deck.union(toe).union(strip(SECOND,LANDING,4.192))
    deck=deck.union(Point(LANDING).buffer(2.54)).difference(upper)
    deck=deck.difference(strip(ENTRANCE,TURN,4.16)).difference(strip(LOW_STAIR,HIGH_STAIR,5.061))
    deck=deck.intersection(north())
    plinth(w,deck,SHELF,'aaa49a')
    w.v16_shelf=deck
    # The first of the mapped stair connections branches at a landing.
    # A second, wider stair faces the walk along V18.
    for p,q,b,t,width in [(ENTRANCE,TURN,CENTRE,SHELF,4.16),
                          (SECOND,LANDING,SHELF,Z,4.184),
                          (LOW_STAIR,HIGH_STAIR,CENTRE,Z,4.996)]:
        if p==SECOND or p==LOW_STAIR:
            landing_steps(w,p,q,b,t,width)
        else:
            flanked_steps(w,p,q,b,t,width)
        apron=Point(q).buffer(width*.501,quad_segs=8).difference(strip(p,q,width+.012))
        if t>SHELF:plinth(w,apron,Z,'c6bdab',low=CENTRE)
        if p==ENTRANCE or p==LOW_STAIR:
            support=strip(p,q,width).union(Point(p).buffer(width*.51))
            plinth(w,support.intersection(north()),CENTRE,'b0a18c')
    west_planting(w,f,west,upper)
    w.use('V16_retaining_wall')
    # White square panel joints. The upper shelf is level while the lower
    # edge follows Excellence Road down to the activity centre.
    left,right=-10.884,61.67
    pitch=(right-left)/29
    for i in range(29):
        x=left+(i+.5)*pitch
        z=PROFILE.z(at(x,FACE)[0])
        f.box(x,(SHELF+z)/2,FACE+.016,pitch-.012,SHELF-z,.149,'dfded5','frame')
        f.box(x-.5*pitch,(SHELF+z)/2,FACE+.11,.171,SHELF-z+.041,.24,'e9e6dc','frame')
        f.box(x,z+.154,FACE+.112,pitch,.298,.166,'8e8679','stone')
        for j in range(5):
            cap=SHELF-.244-j*1.249
            if cap<z+.247:break
            f.box(x,cap,FACE+.109,pitch+.012,.133,.213,'f2f1e9','frame')
            f.box(x,cap-.087,FACE+.141,pitch,.052,.081,'bcbbb5','stone',1)
            if j==1 and i%3==1:
                f.box(x,cap+.311,FACE+.169,.165,.234,.128,'9d9587','metal',1)
    # A narrow inspection path beyond the foot of the grass.
    f.box((right+left)*.5,SHELF+.021,FACE-.531,right-left,.095,1.09,'989288','paving')
    f.box((right+left)*.5,SHELF+.147,FACE-.048,right-left,.294,.232,'dedfd8','frame')
    f.box((right+left)*.5,SHELF+.317,FACE-.048,right-left,.071,.289,'f2f1e9','frame')
    slope_rail(w,at(-11.091,FACE-.029),at(61.465,FACE-.029),SHELF+.128,SHELF+.128,False,True,'90978e',.875)
    # Sloping planted wall with 29 divisions in the two rows.
    a,b=-6.317,57.845
    coefficients=plane(at(0,FOOT),at(0,LIP),SHELF,Z)
    slope=rect(f,a,b,FOOT,LIP)
    ramp(w,slope,coefficients,'728140','meadow')
    for k in range(30):
        x=a+(b-a)*k/29
        p,q=at(x,LIP),at(x,FOOT)
        w.bar((*p,Z+.041),(*q,SHELF+.043),.164,.146,'d9c6a4','stone')
        if k==29:continue
        for j in (0,1):
            # Variations in coverage on the embankment are clear even in
            # the wide view. Avoid planting a row of trees on its face.
            for m in range(3):
                t=.219+j*.5+.033*(m%2)
                d=LIP+(FOOT-LIP)*t
                c=('667332','82934b','748439','68843c','838641')[(7*k+j*2+m)%5]
                p=at(x+.346+.689*m,d)
                shrub(w,p,.281,Z-(Z-SHELF)*t-.139,c,'tuft',.603,1)
    rail(w,at(a,LIP-.093),f.a,b-a,Z+.071,.988)
    for u in (0,.5,1):
        f.box((a+b)/2,Z-(Z-SHELF)*u+.052,LIP+(FOOT-LIP)*u,b-a,.133,.168,'d5bf9e','stone')
    # The paired white cheek walls turn onto a landing. Between them
    # the stairs run down to the shelf, not through to the road.
    for x in (WEST,EAST_STAIR):
        p,q=at(x,4.962),at(x,.306)
        flanked_steps(w,p,q,SHELF,Z,2.246)
        for s in (-1,1):
            lo,hi=at(x+s*1.151,5.03),at(x+s*1.151,.246)
            ramp(w,strip(lo,hi,.18),plane(lo,hi,SHELF+.501,Z+.485),'e3e1d9','frame',walk=False)
            w.bar((*lo,SHELF+.511),(*hi,Z+.479),.245,.115,'eeece1','frame')
    for lo,hi in [(WEST+1.15,a),(b,EAST_STAIR-1.15)]:
        base=rect(f,lo,hi,LIP,FOOT)
        ramp(w,base,coefficients,'8c9558','meadow')
        for j in range(3):
            z=Z+.093-(Z-SHELF)*j*.5
            if lo<0 and j==1:
                f.box((lo+hi)*.5+1,z,(LIP+FOOT)*.5,.981,.091,.298,'807969','stone')
        slope_rail(w,at(lo,LIP-.094),at(hi,LIP-.094),Z,Z,False,True)
    # Twin pale drain channels with one green pipe visible at the west edge.
    for x,col in ((-8.665,'f0f1e4'),(-8.339,'37998c'),(-7.994,'f7f4e7')):
        w.bar((*at(x,LIP),Z+.114),(*at(x,FOOT+.138),SHELF+.097),.276,.18,col,'metal')


def west_planting(w,f,west,upper):
    # The corner has two planted terraces with a pink retaining wall,
    # finishing at a tall tree by the lower crossing.
    at=f.at
    p=Polygon([at(x,d) for x,d in [(-30.,1.889),(-23.,2.638),(-18.51,3.958),(-16.451,5.4),(-19.87,5.3),(-28.42,4.337)]])
    low=p.buffer(.228).intersection(north()).difference(strip(ENTRANCE,TURN,4.429))
    w.slab(low,CENTRE-.122,SHELF-.765,'bb8261','stone')
    w.slab(low,SHELF-.777,SHELF-.623,'957354','frame')
    w.slab(low.buffer(-.142),SHELF-.627,SHELF-.549,'557235','meadow')
    for i in range(23):
        x=-28.711+i*.466
        d=3.215+.111*i*.467
        if not low.contains(Point(at(x,d))):continue
        shrub(w,at(x,d),.537,SHELF-.614,'557634',width=.672,lod=1)
    # Keep the upper footway through to the road stairs.
    bed=Polygon([at(*p) for p in [(-24.032,-5.748),(-18.071,-.522),(-15.919,2.14),(-23.85,-.131)]])
    bed=bed.intersection(west).difference(upper)
    w.slab(bed,SHELF+.011,SHELF+.297,'b47953','stone')
    w.slab(bed.buffer(-.1),SHELF+.295,SHELF+.336,'718949','meadow')
    for q,h in ((at(-21.127,-1.205),7.617),(at(-23.328,-3.356),6.424),
                (at(-25.601,.293),6.977),(at(-19.735,.752),5.342)):
        w.streetProps.append(('tree',q,SHELF+.107,h))
    for i in range(21):
        q=at(-23.09+i*.271,-3.806+i*.294)
        if bed.contains(Point(q)):
            shrub(w,q,.651,SHELF+.294,'5d813f',width=.672,lod=1)
