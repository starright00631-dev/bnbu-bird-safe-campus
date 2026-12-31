"""Zhonghe Square, the covered service lane and the lake terraces.

The outdoor theatre roof (OSM way 1201625876) defines the
axes. Positive u points to the Performance Theatre, positive v to the gate.
The old vertical panorama distinguishes two banks, their continuous
landing, three lower flights, two upper flights, and the passages at
both ends. The lower path behind the seats is the one drawn at layer -1
on way 1202694748. Elevations are visual estimates, in local metres.
"""
from math import atan2,ceil,cos,dist,pi,sin
from random import Random

import shapely
from shapely.geometry import LineString,Point,Polygon

from .model import parts,shift,edges,shade
from .land import rail,outline
from .circulation import add_walls
from .facade import WHITE,Elevation
from .landmarks import stairs

ORIGIN=(168.25270937895405,-148.73709966162906)
AXIS=-.747
# The canopy terrace of the LRC continues onto this square. The fan of
# classroom galleries on the other side of the library is one metre lower.
SQUARE=5.14
LOW=.823
HALF=3.049
DATUM=SQUARE-.125
DOCK=.925
WEST=-17.472
EAST=22.463
HEAD=-7.157
FRONT=-23.924
PLINTH='d9d2c1'
PAVING='c9c5bb'
WARM='e3d9c5'
GREY='9e9f9c'


def at(u,v):
    return shift(ORIGIN,AXIS,u,-v)


def uv(point):
    x,y=point[0]-ORIGIN[0],point[1]-ORIGIN[1]
    return (cos(AXIS)*x+sin(AXIS)*y,sin(AXIS)*x-cos(AXIS)*y)


def shape(*uvs):
    return Polygon([at(*p)for p in uvs])


def pad(x,X,y,Y):
    return shape((x,y),(X,y),(X,Y),(x,Y))


def panel(w,x,y,z,length,depth,height,col,finish='stone',lod=0):
    w.box(at(x,y),z,length,depth,height,col,AXIS,finish,lod)


def surface(w,g,h,upper=False):
    """A balcony must never snap a visitor walking below onto its roof."""
    for part in parts(g):
        holes=[[[round(x,3),round(y,3)] for x,y in loop.coords] for loop in part.interiors]
        row=[outline(part),h]
        if holes:row.extend([None,holes] if upper else [holes])
        w.access.setdefault('high' if upper else 'decks',[]).append(row)


def guard(w,p,q,b,h=1.047):
    start,end=at(*p),at(*q)
    a=atan2(end[1]-start[1],end[0]-start[0])
    length=dist(start,end)
    rail(w,start,a,length,b,h,True)
    w.bar((*start,b+.081),(*end,b+.081),.083,.156,'9b9c99','metal')
    for j in range(ceil(length/1.57)+1):
        r=shift(start,a,length*j/ceil(length/1.57))
        w.box(r,b+.08,.094,.173,.145,'a3a59f',a,'metal',1)
    add_walls(w,[(LineString([start,end]).buffer(.043,cap_style=2),b,b+h)])


def steps(w,u,U,d,D,z,t,n,outer=()):
    """Flush risers, end lights and the glass cheeks seen from the island."""
    stairs(w,at((u+U)*.5,d),at((u+U)*.5,D),z,t,U-u,False,'bcb9b1',(t-z)/n)
    for side in outer:
        x=u+.089 if side<0 else U-.089
        p=at(x,d)
        q=at(x,D)
        w.bar((*p,z+.523),(*q,t+.523),.032,1.106,'91a5a2','balustrade')
        w.bar((*p,z+1.058),(*q,t+1.058),.061,.069,'898982','metal')
        w.bar((*p,z+.099),(*q,t+.099),.163,.272,'dedbd1','frame')
        for i in range(6):
            v=d+(D-d)*i/5
            h=z+(t-z)*i/5
            w.pole(at(x,v),h+.095,h+1.061,.022,'828481','metal')
    for i in range(n):
        v=d+(D-d)*i/n
        h=z+(t-z)*(i+1)/n
        panel(w,(u+U)/2,v+.057,h+.002,U-u-.068,.017,.009,'837f75','metal',1)
        if i%3==1:
            for x in (u+.395,U-.395) if U-u>3.245 else ((u+U)*.5,):
                panel(w,x,v-.018,h-.069,.238,.043,.078,'565556','metal',1)
                panel(w,x,v-.041,h-.067,.185,.018,.045,'f6db78','lamp')


def seating(w,x,X,y,Y,b,t,intervals):
    """Five narrow rows per bank with staggered timber seating pads."""
    rng=Random(371+len(intervals)+round(x))
    depth=(Y-y)/5
    rise=(t-b)/5
    for j,pads in enumerate(intervals):
        front=y+j*depth
        top=b+(j+1)*rise
        mid=(x+X)/2
        width=X-x
        panel(w,mid,front+depth/2,(top+LOW-.17)/2,width,depth+.009,top-LOW+.17,'bbb3a2')
        panel(w,mid,front+.229,top-.061,width,.523,.122,PLINTH)
        # From across the lake it is the green lip and timber edge
        # over the pale stone riser that remain visible.
        panel(w,mid,front-.013,top-.134,width+.024,.062,.132,'758739','turf')
        panel(w,mid,front-.047,top-.051,width+.009,.041,.091,'d9d5bf','stone')
        panel(w,mid,front+.481,top-.112,width,.039,.165,'827c6d','metal')
        for k in range(1,round(width/1.18)):
            panel(w,x+k*width/round(width/1.18),front+.235,top+.002,.009,.541,.01,'928a7c','metal',1)
        panel(w,mid,front+depth*.5+.252,top-.008,width-.092,depth-.546,.102,'667337','turf')
        for i in range(round(width*4.76)):
            u=x+rng.uniform(.032,width-.032)
            v=front+rng.uniform(.51,depth-.119)
            if i%3==0:
                w.item('tuft',at(u,v),top+.041,.42,.379,.14,rng.choice(('708943','819746','668336')),rng.random()*pi,'foliage',1)
        for l,r in pads:
            for k in range(5):
                panel(w,(l+r)*.5,front+.022+.096*k,top+.044,r-l,.092,.114,shade('a7684d',1+(k-2)*.036),'timber')
            for i in range(ceil((r-l)/1.04)):
                u=l+(i+.5)*(r-l)/ceil((r-l)/1.04)
                panel(w,u,front+.196,top+.008,.047,.441,.023,'695244','metal',1)
                for v in (.07,.353):
                    w.pole(at(u,front+v),top+.066,top+.078,.009,'624739','metal',1)
        for s in (x+.056,X-.056):
            panel(w,s,front+depth/2,top-.047,.109,depth,.127,PLINTH)
    add_walls(w,[(pad(x,X,y,Y),b-.01,t+.47)])


def orchestra(w):
    """Asymmetric grass tiers, side aisles and one glazed overlook."""
    w.use('Lake_steps')
    bottom=-17.376
    upper=-13.437
    # At the lake edge the long flight on the theatre side is opposite
    # the narrow stair by the library. Both have a landing at the break.
    for u,U,sides in ((WEST,-15.782,(-1,)),(16.853,EAST,(1,))):
        steps(w,u,U,FRONT,bottom,DOCK,HALF,18,sides)
        steps(w,u,U,upper,HEAD,HALF,SQUARE,15,sides)
        for side in sides:
            pos=u+.089 if side<0 else U-.089
            guard(w,(pos,bottom),(pos,upper),HALF)
    steps(w,6.294,7.926,FRONT,bottom,DOCK,HALF,18,(1,))
    landing=pad(WEST,EAST,bottom-.034,upper+.011)
    w.slab(landing,HALF-.324,HALF,'dcd6c6','paving')
    surface(w,landing,HALF,True)
    for i in range(3):
        panel(w,2.441,bottom+.643+i*1.28,HALF+.002,EAST-WEST,.018,.011,'b3aa99')
    # The open bay below this landing is visible from the lake. A metal
    # grille and the ceiling stop short of the glazed edge.
    guard(w,(7.989,bottom+.064),(16.819,bottom+.064),HALF)
    panel(w,12.412,bottom+.21,HALF-.271,8.937,.416,.369,'e6e4dc','frame')
    panel(w,12.411,upper-.095,1.733,8.828,.141,1.997,'454749','screen')
    add_walls(w,[(pad(7.925,16.876,upper-.257,upper+.05),LOW,HALF)])
    for x in (7.996,16.738):
        panel(w,x,bottom+.498,(HALF+LOW)*.5,.264,1.041,HALF-LOW,'bdbbae')
    for x in (8.86,11.951,15.042):
        panel(w,x,bottom+1.437,HALF-.372,.422,.211,.067,'fff1db','lamp')
    for x,X in ((WEST,7.959),(16.816,EAST)):
        w.slab(pad(x,X,bottom,upper),.149,HALF-.312,'a09b91','stone')
    seating(w,-15.782,6.294,FRONT,bottom,DOCK,HALF,[
        [(-14.776,-7.883)],[(-11.682,-5.198),(1.678,6.096)],
        [(-8.62,-2.43),(.892,5.992)],[(-14.672,-8.873),(-6.285,.567)],
        [(-15.41,-10.717),(-4.272,2.381)]])
    seating(w,-15.782,16.853,upper,HEAD,HALF,SQUARE,[
        [(-11.579,-5.071)],[(-10.347,-4.29),(2.993,9.51)],
        [(-14.187,-6.844),(-3.819,2.588),(6.482,12.971)],
        [(-11.653,-5.035),(-.941,5.972)],[(-5.896,.965),(6.396,13.479)]])
    # Flush border of the upper walk, repeated individual edging stones.
    panel(w,2.48,HEAD+.067,SQUARE-.092,39.938,.194,.184,'eee7d9','stone')
    for j in range(5):
        for v in [FRONT+(bottom-FRONT)*(j+.53)/5,upper+(HEAD-upper)*(j+.53)/5]:
            hi=(HALF+(SQUARE-HALF)*(j+1)/5 if v>upper else DOCK+(HALF-DOCK)*(j+1)/5)
            for x in (WEST-.062,EAST+.057):
                panel(w,x,v,(hi+.39)*.5,.132,1.338,hi-.28,'cac5b8','stone')


def platform(w):
    w.use('Waterside_stage')
    # The outer segments are bound to the existing lake footprint. The
    # deck also crosses the indentation on the sheltered library side.
    edge=[(185.93,-100.53),(209.77,-119.24),(199.71,-132.86)]
    # A single apron extends to the bottom nosing, including beneath the landing.
    dock=Polygon(edge+[at(12.241,-32.757),at(EAST+.306,-32.757),
                       at(EAST+.306,FRONT+.097),at(16.713,FRONT+.097),
                       at(16.713,-13.494),at(7.898,-13.494),at(7.898,FRONT+.097),
                       at(-18.221,FRONT+.097)])
    w.slab(dock.buffer(-.097,join_style=2),-.278,DOCK-.196,'6c685f','stone')
    w.slab(dock,DOCK-.214,DOCK-.058,'cecabf','stone')
    w.slab(dock,DOCK-.059,DOCK,PAVING,'paving')
    surface(w,dock,DOCK)
    w.exclusion.append(dock)
    for u,v in zip(edge,edge[1:]):
        length=dist(u,v)
        a=atan2(v[1]-u[1],v[0]-u[0])
        for k in range(ceil(length/1.57)):
            step=length/ceil(length/1.57)
            r=shift(u,a,step*(k+.52))
            w.box(r,.677,step-.02,.133,.453,'b4b0a2',a,'stone')
            w.box(r,.907,step-.012,.196,.099,'e4dfd0',a,'stone')
            if k%5==1:w.box(r,.261,step*.662,.054,.236,'454139',a,'screen')
    for x in (-16.422,-11.292,-8.279,-3.127,1.789,6.881,9.529):
        panel(w,x,-36.304,DOCK+.006,.041,22.203,.012,'979589')
    for v in (-26.817,-32.51,-34.971,-40.791,-45.739):
        panel(w,-3.527,v,DOCK+.005,27.131,.038,.011,'9e9b93')
    for x in (-16.123,-8.34,.041,7.393):
        panel(w,x,-25.607,DOCK+.004,.43,.416,.018,'626769','screen',1)


def column(w,u,v,b,t,size=.472):
    panel(w,u,v,(t+b)*.5,size,size,t-b,'d7d6d0','frame')
    panel(w,u,v,b+.192,size+.04,size+.04,.384,'868680')
    s=size/2
    add_walls(w,[(pad(u-s,u+s,v-s,v+s),b,t)])


def underpass(w):
    """Open bays on the sides of the two banks and a lower cross route."""
    from .society_court import pipe
    w.use('Lower_concourse')
    # The shore-side lane follows the two flanks of the seating. The
    # central cross route passes behind the stair retaining wall.
    left=shape((WEST+.026,-23.92),(-18.381,-24.006),(-22.46,-23.59),(-24.548,2.1),(WEST+.026,2.016))
    right=shape((EAST-.04,-32.747),(25.439,-33.93),(30.449,-38.381),(34.711,-38.156),
                 (34.314,-28.291),(29.493,-15.86),(29.08,.654),(EAST-.04,1.387))
    through=shape((-30.733,-5.661),(-30.741,2.031),(43.081,.746),(43.32,-6.829))
    lanes=shapely.union_all([left,right,through])
    w.lower_concourse=lanes
    w.slab(lanes,.106,LOW,'c3beb5','paving')
    surface(w,lanes,LOW)
    w.exclusion.append(lanes.buffer(.327))
    for u,v,y,x,X in [(WEST-.169,-20.574,-5.231,-22.372,-17.92),(EAST+.065,-29.31,-3.157,22.784,27.025)]:
        panel(w,(x+X)*.5,(v+y)/2,LOW+.006,1.238,y-v,.016,'9d9c95','paving')
        for k in range(3):
            panel(w,x+.539+k*1.51,(v+y)/2,LOW+.004,.026,y-v,.01,'858583','metal',1)
        for i in range(ceil((y-v)/4.072)):
            pos=v+1.056+4.072*i
            panel(w,x+.411,pos,LOW+.011,.41,.397,.023,'646868','screen')
    # The dark centre panel below the stage is flanked by glazed bays.
    # Stop it short of the side aisles.
    wall=pad(WEST+.149,EAST-.184,-7.246,-5.307)
    w.slab(wall,LOW,SQUARE-.355,'73706b','slate')
    add_walls(w,[(wall,LOW,SQUARE-.346)])
    face=Elevation(w,at(WEST+.19,-5.285),AXIS,EAST-WEST-.411,clip=False)
    for j in range(8):
        x=2.438+j*4.939
        if j in (1,2,4,5):
            face.glass(x,2.721,.091,4.259,3.564,4,'344b55',.074,True)
            face.box(x,1.011,.134,4.285,.247,.14,'75797b','metal')
            for side in (-1,1):
                face.box(x+side*.146,1.881,.264,.031,.575,.047,'a8aba8','metal',1)
        elif j in (0,6):
            face.box(x,2.147,.037,2.164,2.663,.058,'676560','metal')
            for side in (-1,1):
                face.box(x+side*.523,2.131,.104,1.017,2.583,.075,'898985','metal')
                face.box(x+side*.112,1.926,.16,.027,.428,.049,'cbc7bc','metal',1)
        else:
            for i in range(17):face.box(x,1.341+i*.138,.097,3.412,.086,.127,'716d66','metal',1)
    # A longitudinal beam runs above each row of piers. The service pipes
    # turn above the cross aisle, with joint collars and thin hangers.
    for v in (-4.77,.418):
        panel(w,2.635,v,4.638,51.64,.586,.413,'dfdcd4','frame')
        for x in (-22.475,-17.884,-12.043,-6.21,-.358,5.489,11.332,17.161,22.946,27.852):
            column(w,x,v,LOW,4.543)
        pipe(w,at(-23.969,v+.653),at(35.549,v+.653),4.164,0,.106)
        pipe(w,at(-23.969,v+.43),at(35.549,v+.43),4.164,0,.071)
    for j in range(10):
        u=-22.479+j*5.823
        panel(w,u,-1.616,4.636,.451,9.472,.367,'d6d2cb','frame')
        for v in (-1.645,-3.289):
            panel(w,u+2.691,v,4.672,1.218,.261,.114,'96938b','metal')
            panel(w,u+2.691,v,4.609,1.132,.171,.03,'ffe8ba','lamp')
    for u in (-19.712,25.37):
        panel(w,u,-6.835,4.511,5.876,.353,.639,'dbd9d2','frame')
        panel(w,u,-7.028,4.764,5.88,.101,.176,'efede8','frame')
        panel(w,u,-7.041,4.392,2.162,.132,.106,'565651','metal')
    # A partially enclosed ticket room under the step, clear of the
    # walkway at the inner return.
    inner=pad(-23.477,44.97,1.527,3.066)
    w.slab(inner,LOW,SQUARE-.377,'b1afa8','stone')
    add_walls(w,[(inner,LOW,SQUARE-.379)])
    for k in range(14):
        x=-21.12+4.846*k
        panel(w,x,1.489,1.074,4.844,.102,.538,'898782')
        if k%4!=1:
            panel(w,x,1.441,2.824,3.931,.124,1.456,'536567','glass')
            for j in (-1,0,1):
                panel(w,x+1.298*j,1.363,2.833,.073,.091,1.561,'45484b','metal')
        else:
            panel(w,x,1.448,2.209,2.266,.162,2.837,'717271','metal')
            panel(w,x,1.353,2.209,.04,.067,2.836,'4b4b48','metal')
    # Structural side walls behind the grass risers.
    for u in (WEST+.054,EAST-.044):
        skin=pad(u-.046,u+.045,-13.21,-6.739)
        w.slab(skin,LOW,HALF-.08,'c0bdb6','stone')


def court(w):
    """High pedestrian deck, continuing the library approach across the square."""
    w.use('Zhonghe_square')
    apron=shape((WEST,-7.218),(-30.076,-7.218),(-30.038,5.453),
                (-31.16,8.344),(-28.188,14.474),(-24.576,29.618),(-20.85,35.114),
                (48.582,35.114),(49.96,28.064),(67.617,25.33),(67.604,7.118),
                (49.296,4.016),(48.541,-7.211),(EAST,-7.219))
    w.square_apron=apron
    # Stop at the front of T1 and the other three enclosing walls.
    pad_top=apron.difference(w.base.difference(w.sites['PLAZA'][2]))
    w.slab(pad_top,SQUARE-.47,SQUARE-.075,'c2bfb7','stone')
    w.slab(pad_top,SQUARE-.084,SQUARE,'cfccbf','paving')
    surface(w,pad_top,SQUARE,True)
    # The back half rests on grade. Only the lane along the steps
    # has room below. A solid ledge seals the gap along the upper road.
    land=pad_top.intersection(pad(-28.41,72.,2.841,39.743))
    w.slab(land,.003,SQUARE-.457,'aaa79e','stone')
    surface(w,land,SQUARE)
    w.exclusion.append(apron.buffer(.047))
    stripe=pad_top.intersection(pad(-29.06,52.17,-7.092,22.23))
    # Dark runs turn at T1. At the theatre end they are interrupted by
    # the lighter cross-bands leading to the hall entrance.
    for i in range(5):
        d=-5.847+i*5.892
        warm=pad(-29.788,52.862,d-1.298,d+1.62).intersection(stripe)
        grey=pad(-29.812,52.869,d+1.621,d+4.601).intersection(stripe)
        w.slab(warm,SQUARE,SQUARE+.015,WARM,'paving')
        w.slab(grey,SQUARE,SQUARE+.017,'a4a4a2','paving')
        for j in range(12):
            x=25.32+j*2.243
            shape_=pad(x,x+.932,d-1.284,d+1.643).intersection(stripe)
            w.slab(shape_,SQUARE+.017,SQUARE+.023,'b2b1ac','paving')
    for v in (-4.024,6.494,17.087):
        for x in (-24.183,-19.576,15.046,28.145):
            panel(w,x,v,SQUARE+.028,.457,.464,.021,'757675','screen',1)
    for x,X in [(-23.188,WEST),(EAST,27.979)]:
        guard(w,(x,-7.029),(X,-7.029),SQUARE)
        panel(w,(x+X)*.5,-7.082,SQUARE-.274,X-x,.157,.517,'ebe7de','frame')
    # A freestanding information screen on each projecting balcony.
    for x in ((EAST+28.74)*.5,-20.481):
        for offset in (-2.174,2.174):
            panel(w,x+offset,-6.427,SQUARE+1.394,.109,.118,2.747,'636464','metal')
        panel(w,x,-6.413,SQUARE+1.718,4.432,.181,2.181,'9f9f98','metal')
        panel(w,x,-6.297,SQUARE+1.724,4.339,.063,2.063,'2b3035','screen')
        add_walls(w,[(pad(x-2.272,x+2.272,-6.538,-6.264),SQUARE,SQUARE+2.85)])
    # A recessed channel and narrow planted beds flank the timber stage.
    for left,right in [(-14.259,-10.395),(10.395,14.12)]:
        garden=pad(left,right,-4.161,4.045)
        w.slab(garden,SQUARE+.022,SQUARE+.151,'b7b398','stone')
        w.slab(garden.buffer(-.104),SQUARE+.151,SQUARE+.187,'798842','meadow')
        for s in (-1,1):
            w.bar((*at(left,3.945*s),SQUARE+.195),(*at(right,-3.945*s),SQUARE+.195),.059,.027,'b0ad9c','metal',1)


def square(w):
    w.exclusion.append(pad(-49.,53.,-39.,12.))
    court(w)
    orchestra(w)
    platform(w)
    underpass(w)
