"""Excellence Road (至善路), from the T29 junction to T4.

The photos show a sloping grey approach at V22, a lighter crossing
at V18 and continuous paving at the foot of the V16 retaining wall.
Use way 664082920 for plan alignment only. The terraces meet T4 on its
lower storey and T5 on its upper gallery. Grades remain estimates.
"""
from math import atan2,dist,pi,ceil,sin,cos
from random import Random
import shapely
from shapely.geometry import Point,LineString,Polygon,box

from .catalogue import WAYS
from .model import parts,shift,path_points,shade
from .facade import Elevation,WHITE
from .levels import Profile,plane,strip,plinth,slope_rail,ramp
from .circulation import add_walls
from .landmarks import stairs
from .teaching_level import HIGH,BANK
from .trees import shrub

LOW=.136
EAST=round(BANK+.133,5)
CEFC=1.418
ROAD=LineString(WAYS[664082920]['xy'])
V16_START=235.168
PROFILE=Profile([(-25.,LOW),(20.943,LOW),(82.903,HIGH),(201.042,HIGH),
                 (V16_START,EAST),(313.039,EAST),(321.6,.128),(342.,.128)])
HALF=2.901
SIDE=4.366


def axis(x):
    return ROAD.intersection(LineString([(x,-10),(x,137)])).y


def edge(x,d):
    """Signed distance from the mapped centreline, positive to the houses."""
    return ROAD.offset_curve(d,join_style=2).intersection(LineString([(x,-10),(x,140)])).y


def lane(a,b,d=SIDE):
    return ROAD.buffer(d,cap_style=2,join_style=2).intersection(box(a,15,b,120))


def north(d=SIDE):
    # One continuous outline to clip out the road from the residence grounds.
    points=list(ROAD.offset_curve(d,join_style=2).coords)
    return Polygon([*points,(336.,points[-1][1]),(336.,243.),(-18.,243.),(-18.,points[0][1])])


def teaching_cut():
    # Leave a walk below the T8 street ribbon and room to turn at the
    # corner. The upper slab ends at the building and the head of the steps.
    t8=Polygon([(-11.,56.012),(15.774,56.012),(15.896,61.18),(85.407,62.089),
                (86.054,86.321),(87.436,91.56),(-10.,93.528)])
    # Narrow to a planted point beside the change in level. On the low
    # side leave one uninterrupted pavement from V16 to the doors of T4.
    opening=Polygon([(202.03,edge(202.03,-4.34)),(231.14,edge(231.14,-7.323)),
                   (241.836,43.674),(249.986,32.623),(263.,34.51),(263.,73.),(202.03,73.)])
    return t8.union(lane(201.042,262.435)).union(opening)


def closed_edge(x,y):
    # The circulation plaza is flush with the street. Generic rooftop
    # vents and handrails would close the three at-grade crossings.
    return (-6<x<87.69 and y>55.97) or (79.<x<246.2 and y>46.0)


def verge_rail(w,lo,hi,d,glass):
    line=ROAD.offset_curve(d,join_style=2)
    for p in shapely.get_parts(line.intersection(box(lo,17,hi,140))):
        if p.geom_type!='LineString':continue
        for a,b in zip(p.coords,list(p.coords)[1:]):
            slope_rail(w,a,b,PROFILE.z(a[0])+.046,PROFILE.z(b[0])+.046,glass,True)


def street(w):
    w.use('Excellent_Road')
    road=lane(-15,320)
    w.exclusion.append(road.buffer(2.016,join_style=2))
    # A centreline on a map does not imply a full-width asphalt road.
    # Use one walking profile and break only the paving at the visible joints.
    PROFILE.cover(w,road,'bdb5a7','stone',offset=-.07)
    def finish(g,col,bump=0,mat='paving'):
        PROFILE.cover(w,g,col,mat,solid=False,walk=False,depth=.121,offset=bump)
    finish(lane(-15,86.84),'bcb8b0',mat='surface')
    finish(lane(86.84,122.597),'bbb4a6')
    finish(lane(122.597,207.624),'d6c4ab',.018)
    finish(lane(207.624,V16_START),'d3c6b2',.027)
    # The grid of the east court continues across this former seam.
    finish(lane(V16_START,320.),'c2bfb8',.024)
    for side in (-1,1):
        limit=202.441 if side>0 else 92.851
        clip=box(-18.,43.,limit,120)
        pavement=ROAD.offset_curve(side*(HALF+SIDE)*.5,join_style=2).buffer(
            (SIDE-HALF)*.5,cap_style=2,join_style=2).intersection(clip)
        finish(pavement,'b77963',.043)
        curb=ROAD.offset_curve(side*(HALF+.063),join_style=2).buffer(.11,cap_style=2,join_style=2)
        finish(curb.intersection(clip),'e2d9c6',.05,'stone')
        for pos,a in path_points(ROAD.offset_curve(side*3.67),3.219,.741):
            if pos[0]>=limit:continue
            w.box(pos,PROFILE.z(pos[0])+.057,.064,1.254,.012,'c69987',a,'stone',1)
        for pos,a in path_points(ROAD.offset_curve(side*2.692),11.73,3.435):
            if pos[0]>210:continue
            z=PROFILE.z(pos[0])
            w.box(pos,z+.026,.428,.221,.026,'535758',a,'metal')
            for j in range(8):
                q=shift(pos,a,-.182+j*.052)
                w.box(q,PROFILE.z(q[0])+.044,.019,.22,.021,'77736d',a,'metal',1)
    for q,a in path_points(ROAD,21.423,8.18):
        if q[0]>211:continue
        p=shift(q,a,0,.661)
        z=PROFILE.z(p[0])
        w.pole(p,z-.043,z+.038,.278,'79756d','metal',1)
        w.pole(p,z+.038,z+.047,.246,'64635f','metal',1)
    # One crossing just beyond V20. The angular bands at T5 continue
    # onto the cream pavers without any kerb, guard or crosswalk there.
    for x in (111.27,129.46):
        p=x,axis(x)
        a=atan2(axis(x+1)-axis(x-1),2)
        for j in range(-5,6):
            q=shift(p,a,0,j*.519)
            w.box(q,HIGH+.031,3.319,.282,.019,'efe7d4',a,'mark')
        for s in (-1,1):
            w.box(shift(p,a,0,s*3.621),HIGH+.055,3.378,1.209,.031,'c7bfb3',a,'paving')
    # The broad pavement meets the teaching hall forecourt directly.
    apron=Polygon([(84.51,84.304),(84.851,92.9),(127.4,85.83),(199.48,63.5),
                   (201.042,62.93),(201.04,51.78),(88.393,80.42)]).difference(road)
    south=Polygon([*ROAD.offset_curve(-SIDE,join_style=2).coords,(321.,0),(-20.,0)])
    apron=apron.intersection(south.union(road.buffer(.025)))
    strip_front=lane(83,201.04,10.34).intersection(south)
    apron=apron.union(strip_front).difference(w.base.buffer(-.033))
    plinth(w,apron,HIGH,'c9c5b9')
    for x in (97.37,111.702,128.32,156.79,171.15,193.89):
        px,py=x,axis(x)
        a=atan2(axis(x+1)-axis(x-1),2)
        pt=shift((px,py),a,0,-7.39)
        for j in (-2,2):
            w.box(shift(pt,a,j,0),HIGH+.018,.166,5.875,.035,'a0998e',a,'paving',1)
    # Guard the exposed sides only. Keep the cross routes and the east
    # stairs clear. At T8 the ramp overtakes the sunken entrance path.
    verge_rail(w,11.683,52.84,4.273,True)
    verge_rail(w,60.297,79.973,4.273,True)
    verge_rail(w,88.234,111.761,4.273,True)
    verge_rail(w,43.716,74.311,-4.222,False)
    lighting(w)
    west_stair(w)
    east_stair(w)
    join_teaching(w)


def lighting(w):
    # Slim curved white poles with a second, lower head over the red walk.
    for s,xs in ((1,(2.,34.873,49.21,63.,77.,97.9,116.45,147.83,168.18,187.43,215.2)),
                 (-1,(9.672,31.071,49.621,66.97,86.61,102.673,122.96,140.,164.12,181.91,208.61))):
        for x in xs:
            p=(x,edge(x,s*4.031))
            a=atan2(axis(x+1)-axis(x-1),2)
            z=PROFILE.z(x)+.031
            w.pole(p,z-.041,z+6.672,.068,'eeeee9','metal')
            w.pole(p,z-.025,z+.238,.136,'b6b2a9','metal',1)
            for d,h in ((-s,6.24),(s,3.571)):
                start=(*p,z+h-.31)
                for u,v in ((.344,-.044),(.735,.16),(1.24,.277),(1.762,.303)):
                    tip=(*shift(p,a,0,d*u),z+h+v)
                    w.bar(start,tip,.055,.069,'f2f3ed','metal',1)
                    start=tip
                q=shift(p,a,0,1.921*d)
                w.box(q,z+h+.291,.211,.468,.092,'d4d6d0',a,'metal')
                w.box(q,z+h+.233,.175,.382,.036,'fff6d8',a,'lamp',1)
    # A low red hydrant sits among the teaching-side shrubs, beyond the sign.
    p=(25.721,edge(25.721,-4.832))
    z=PROFILE.z(p[0])
    for lo,hi,r,col in ((-.107,.16,.169,'8d3630'),(.15,.756,.115,'ad3428'),(.734,.903,.153,'b03529'),(.883,.941,.087,'b7412e')):
        w.pole(p,z+lo,z+hi,r,col,'metal',1)
    w.bar((p[0]-.19,p[1],z+.548),(p[0]+.19,p[1],z+.548),.141,.137,'ac3226','metal',1)
    # Living Area 17 and the elevated T8 photo show the same board on
    # the teaching verge. Its long side follows the kerb, on two legs.
    # The angle of the short return and all sizes are estimates.
    for x,s in ((13.781,-1),(184.374,-1)):
        y=edge(x,s*(4.739 if x<20 else 5.13))
        a=atan2(axis(x+1)-axis(x-1),2) + (pi if s<0 else 0)
        road_board(w,(x,y),a,PROFILE.z(x))


def road_board(w,mid,a,z):
    width=1.414
    height=.562
    centre=2.697 if mid[0]<20 else 2.225
    ink='f6f5ea'
    f=Elevation(w,shift(mid,a,-width/2),a,width,z)
    for off in (-.397,.397):
        p=shift(mid,a,off)
        w.pole(p,z-.136,z+centre-.18,.046,'e9e5d9','metal')
        w.pole(p,z-.019,z+.174,.068,'d7d4ca','metal',1)
    f.band(centre,0,height,.104,'293d8f','surface')
    # Incurved corners on both painted faces.
    for side in (f,Elevation(w,f.at(width),a+pi,width,z)):
        for u in (.157,width-.157):
            for h in (centre-height/2+.139,centre+height/2-.139):
                sx=1 if u<.3 else -1
                sy=1 if h<centre else -1
                prev=None
                for m in range(8):
                    t=pi*m/14
                    pt=(*side.at(u-sx*.111*(1-cos(t)),.065),z+h-sy*.11*(1-sin(t)))
                    if prev:w.bar(prev,pt,.011,.012,ink,'frame',1)
                    prev=pt
        for d in (-1,1):
            side.box(width/2,centre+d*(height/2-.029),.065,width-.311,.011,.008,ink,'frame')
            side.box(width/2+d*(width/2-.046),centre,.065,.011,height-.276,.008,ink,'frame')
        side.sign('至 善 路',centre+.081,.071,.891,.244,ink)
        side.sign('Excellence Road',centre-.126,.071,.974,.131,ink)


def flanked_steps(w,p,q,b,t,width,*,hand=True):
    """Set a short granite coping alongside both flights."""
    a=atan2(q[1]-p[1],q[0]-p[0])
    stairs(w,p,q,b,t,width,False,'aaa599',riser=.155)
    for s in (-1,1):
        r=shift(p,a,0,s*(width/2+.036))
        v=shift(q,a,0,s*(width/2+.036))
        w.bar((*r,b+.085),(*v,t+.085),.19,.261,'e1dccf','stone')
        if hand:slope_rail(w,r,v,b+.09,t+.09,False,True)


def west_stair(w):
    """The T8 road door and the red clock walk are two separate levels."""
    w.use('T8_approach')
    # The photograph from the T29 bridge shows a wide, short flight at
    # the bottom, then a tree-lined intermediate walk beside the classroom.
    p=(8.614,88.004)
    q=(8.614,84.914)
    lo=(10.753,71.436)
    hi=(10.753,60.368)
    jog=box(3.732,56.01,15.823,60.394)
    plinth(w,jog,HIGH)
    low_floor=box(3.731,60.361,15.832,85.734).union(box(13.174,83.493,86.654,90.121))
    low_floor=low_floor.difference(lane(-15,95)).difference(strip(lo,hi,6.914))
    low_floor=low_floor.difference(strip(p,q,9.097))
    # At the street end the stair and the lower path run side by side.
    # The latter continues below the pale roof beyond the last riser.
    low_floor=low_floor.difference(box(48.108,86.547,89.11,91))
    low_floor=low_floor.difference(box(82.351,82.,89.11,91))
    plinth(w,low_floor,CEFC,'bebcb1')
    flanked_steps(w,p,q,LOW,CEFC,9.095,hand=False)
    flanked_steps(w,lo,hi,CEFC,HIGH,6.941)
    slope_rail(w,(3.762,56.116),(3.762,60.299),HIGH,HIGH,True,True)
    slope_rail(w,(3.769,60.43),(3.769,84.791),CEFC,CEFC,True,True)
    for s in (-1,1):
        a=10.753+s*3.59
        wall=strip((a,60.382),(a,71.475),.266)
        ramp(w,wall,plane((a,60.382),(a,71.475),HIGH,CEFC),'817c74','slate',walk=False)
        add_walls(w,[(wall,CEFC,HIGH-.409)])
        w.bar((a,60.371,HIGH+.09),(a,71.458,CEFC+.081),.299,.186,'c6c3b9','stone')
    # Keep a through path beside the ribbon. The short shrubs and a
    # separate curb meet the bottom of the road's safety rail.
    rng=Random(82920)
    hedge=box(14.727,87.052,39.676,90.425).difference(lane(13,45,SIDE+.073))
    w.slab(hedge,CEFC-.018,CEFC+.173,'596e3c','turf')
    for i in range(55):
        x=15.179+i*.439
        for j in range(2):
            y=87.352+.023*(x-14.778)+j*.536
            shrub(w,(x,y),rng.uniform(.32,.49),CEFC+.128,
                  rng.choice(('779134','719436','708038')),width=.715,lod=1)
    for x in (16.517,22.568,28.366,34.241):
        pos=(x,87.584+.014*(x-17))
        w.streetProps.append(('tree',pos,CEFC+.133,rng.uniform(6.361,8.953)))
        for a in (.12,2.21,4.31):
            foot=shift(pos,a,.791)
            w.bar((*foot,CEFC+.19),(*pos,CEFC+2.193),.064,.069,'957053','timber',1)
    sunken_walk(w)
    # The road-facing pair of kerb hydrants in the Living Area picture.
    for x in (19.7,27.818):
        y=edge(x,-4.69)
        b=CEFC+.168
        w.pole((x,y),b,b+.678,.1,'a93532','metal')
        w.pole((x,y),b+.623,b+.694,.152,'9c2e23','metal')
        w.pole((x,y),b+.694,b+.758,.096,'ba3635','metal')
        w.box((x,y),b+.434,.386,.127,.149,'bd392f',0,'metal',1)
    # Low cream control boxes and twin hydrants on the lower path.
    for x in (35.161,51.681):
        q=(x,84.685)
        w.pole(q,CEFC,CEFC+.69,.111,'9e3226','metal',1)
        w.pole(q,CEFC+.627,CEFC+.829,.167,'b03427','metal',1)
        w.box(q,CEFC+.41,.422,.193,.177,'a5392d',0,'metal',1)


def sunken_walk(w):
    """The lower north walk goes past the stair. A separate opening
    beneath the planter is visible at the far end of the street photo."""
    y=87.686
    width=2.196
    x0,x1=48.092,60.414
    flanked_steps(w,(x0,y),(x1,y),CEFC,HIGH,width,hand=False)
    plinth(w,strip((x0,y),(x1,y),width+.034),CEFC)
    for s in (-1,1):
        a=(x0,y+s*1.097)
        b=(x1,y+s*1.097)
        slope_rail(w,a,b,CEFC,HIGH,True,True)
    upper=box(x1-.019,86.551,87.371,91.566).difference(lane(57,88))
    upper=upper.union(box(70.117,83.981,87.054,86.691))
    # Stone support for the narrow upper path and a floor slab over
    # the last few metres of the lower walk.
    w.slab(upper.intersection(box(60.39,86.547,90,91)),.046,HIGH-.349,'ac9472','stone')
    plinth(w,upper,HIGH,'c5bdae',low=HIGH-.35,upper=True)
    # Let the visitor turn the corner and rejoin the level crosswalk.
    from .square import surface
    surface(w,upper.intersection(box(78.151,86.54,88,92)),HIGH)
    w.slab(box(70.054,84.211,70.693,86.57),HIGH-.744,HIGH+.268,'bb9657','brick')
    w.slab(box(70.602,84.134,82.923,86.598),HIGH-.491,HIGH-.336,'a6a599','stone')
    for x in (71.759,75.873,79.993):
        w.box((x,85.389),HIGH-.508,.215,1.126,.043,'fff0cc',0,'lamp',1)
    w.slab(box(82.226,84.062,86.894,86.742),CEFC-.069,HIGH-.282,'726f69','slate')
    rear=Elevation(w,(82.134,86.621),-1.570796327,2.485,CEFC)
    rear.glass(1.287,1.473,.079,2.173,2.756,3,'34454b',.049,True)
    rear.box(1.248,1.508,0,2.53,3.19,.212,'494848','slate')
    rear.box(1.234,2.869,.256,2.21,.187,.426,'dad7d2','frame')
    # Slender posts and a horizontal top rail where the two paths differ
    # in height. The bench and the notice panel stay clear of both widths.
    slope_rail(w,(60.444,86.579),(70.389,86.579),HIGH,HIGH,True,True)
    x0,x1=67.966,79.014
    for x in (61.316,65.955,70.546):
        y=edge(x,-SIDE)-.165
        w.box((x,y),HIGH+.196,.381,.323,.448,'dad4c3',0,'stone')
    for u in range(5):
        x=60.599+u*3.87
        a=(x,edge(x,-SIDE)-.081)
        b=(x+3.87,edge(x+3.87,-SIDE)-.081)
        slope_rail(w,a,b,HIGH,HIGH,True,True)
    # Short hedge on the lip of the covered entrance, with a light curb.
    planter=box(70.122,84.355,73.635,88.064)
    w.slab(planter,HIGH,HIGH+.343,'c39b5d','brick')
    w.rim(planter,HIGH+.348,HIGH+.408,.086,'dad1be','frame')
    w.slab(planter.buffer(-.176),HIGH+.355,HIGH+.618,'798e36','meadow')
    for j in range(12):
        shrub(w,(70.376+.278*j,87.753),.384,HIGH+.47,'9baf39',width=.51,lod=1)
    # Bright steel horizontal rails on the street side above the hedge.
    for a,b in ((39.321,44.211),(44.211,48.338),(48.338,53.245),(53.245,59.209)):
        for d in (.119,.333,.567,.811):
            p=(a,edge(a,-4.258))
            q=(b,edge(b,-4.258))
            w.bar((*p,PROFILE.z(a)+d),(*q,PROFILE.z(b)+d),.061,.063,'839596','metal',1)


def east_stair(w):
    """The mapped T4 flight turns at its head and joins the T5 landing."""
    w.use('T4_approach')
    # Allow for the lane continuing between the cheek and the recessed
    # SSAC storefront. Keep the two through paths open below the landing.
    top=(255.361,37.157)
    p=(255.473,44.312)
    flanked_steps(w,p,top,EAST,HIGH,3.639)
    # Turn on a flat landing without putting the bottom riser in the street.
    # Note the distinction between a deck overhead and filled ground.
    path=LineString([top,(255.343,35.604),(244.495,32.13),(241.667,33.726)])
    head=path.buffer(2.521,join_style=2,cap_style=2)
    head=head.intersection(box(237,26,269,37.174))
    plinth(w,head,HIGH,'c3c0b2',low=HIGH-.341,upper=True)
    for s in (-1,1):
        side=path.offset_curve(s*2.453,join_style=2).intersection(box(250.084,27.25,267,37.089))
        for edge in shapely.get_parts(side):
            for a,b in zip(edge.coords,list(edge.coords)[1:]):
                slope_rail(w,a,b,HIGH,HIGH,True,True)
    for x,y in ((250.882,35.928),(255.332,34.957)):
        w.pole((x,y),EAST,HIGH-.288,.26,'dad8d1','stone')
        add_walls(w,[(Point(x,y).buffer(.263),EAST,HIGH-.288)])
    # Continue the covered lane from the level of T4 to the east end.
    zone=Polygon([(243.585,31.092),(258.541,19.938),(263.,23.381),(289.833,14.),
         (316.,16.924),(323.,24.124),(318.6,39.17),(292.7,41.917),(263.,51.272),(249.,51.72)])
    grade=zone.difference(lane(235.,320.)).difference(w.teaching.buffer(-.012))
    grade=grade.difference(strip(p,top,3.63))
    plinth(w,grade,EAST,'bebbb2')
    east_paving(w,grade,p,top)
    # A separate sidewalk runs below the overhang of the activities centre.
    ledge=lane(264.,317.,5.74).difference(lane(264.,317.)).intersection(box(264,22,317,47))
    ledge=ledge.difference(north(SIDE))
    plinth(w,ledge,EAST,'ada89c')


def join_teaching(w):
    # A continuous handrail belongs on the downhill return, ending before
    # the upper crossing. The west and east sides of the elevated terrace
    # have their own flights, so no artificial flight crosses Excellence Road.
    w.use('Excellent_Road')
    # Two rows of hedge follow the triangular verge. The paths
    # continue at both ends of the planted bed.
    join_garden(w)
    # A pair of dark-edged planting islands on the upper stone pavement.
    for x in (137.853,172.304):
        y=axis(x)-7.388
        a=atan2(axis(x+1)-axis(x-1),2)
        c=(x,y)
        rect=Polygon([shift(c,a,u,v) for u,v in [(-6.327,-1.621),(6.327,-1.621),(6.327,1.621),(-6.327,1.621)]])
        if w.base.intersects(rect):continue
        w.slab(rect,HIGH+.022,HIGH+.196,'66493c','stone')
        w.slab(rect.buffer(-.162),HIGH+.191,HIGH+.246,'567441','meadow')
        w.exclusion.append(rect)
        for j in range(3):
            w.streetProps.append(('tree',shift(c,a,(j-1)*3.453),HIGH+.244,5.836+j*.504))
        for j in range(28):
            q=shift(c,a,-5.78+j*.429,1.108)
            shrub(w,q,.378,HIGH+.19,'6a8a3e',width=.619,lod=1)


def east_paving(w,grade,p,top):
    """One level tiled court turns in between the two building faces."""
    from .stonework import joints
    w.use('V16_lower_walk')
    # Include the part of the court formerly hidden below the road. The
    # pale centre band from T4 heads directly to the white wall, with a
    # second narrow pair of joints on either side. No barrier at the join.
    angle=1.5481
    fore=lane(V16_START,302.12)
    landing=Polygon([(235.168,47.681),(249.086,32.042),(257.84,22.989),
      (263.041,23.049),(264.168,44.386),(296.98,36.018),(297.07,42.775),(235.168,58.729)])
    landing=landing.difference(w.teaching).difference(strip(p,top,3.65))
    landing=landing.intersection(box(V16_START,21,302,73)).difference(north(SIDE))
    plinth(w,landing,EAST,'c0bbb1')
    court=grade.union(fore).union(landing).difference(w.base.buffer(-.083))
    court=court.difference(strip(p,top,3.751)).difference(w.teaching)
    court=court.intersection(box(V16_START,18,302.12,59.66))
    def field(g,h,c):
        area=g.intersection(court)
        w.slab(area,EAST+.021,EAST+h,c,'paving')
    field(court,.039,'c3c0ba')
    a=(250.245,22.735)
    for offset,width,color in ((-1.67,2.56,'aaa7a2'),(1.47,3.689,'d5d0c3'),
                               (4.377,2.011,'afaca5'),(-5.518,2.273,'d7d3c9')):
        band=strip(shift(a,angle,-5,offset),shift(a,angle,38,offset),width)
        field(band,.048,color)
    for x in (-4.951,-3.977,.337,2.538):
        band=strip(shift(a,angle,-5,x),shift(a,angle,38,x),.093)
        field(band,.055,'e6ded0')
    front=LineString([(235.203,55.531),(294.221,40.174),(303.,40.174)])
    field(front.buffer(.344,join_style=2),.052,'b0aba2')
    joints(w,court,EAST+.061,a,angle,.644,.607,'b0ada7',width=.012)
    for x in (239.861,251.193,265.683,283.461,291.586):
        q=(x,edge(x,2.354))
        w.box(q,EAST+.067,.46,.46,.021,'616463',-.256,'screen')
        for i in range(7):
            w.box(shift(q,-.256,(i-3)*.058),EAST+.081,.018,.422,.018,'8b8b80',-.256,'metal',1)


def join_garden(w):
    # The plan tapers towards the white wall. Stone caps and dense foliage
    # take the place of a long raised concrete edge across the entrance.
    from .stonework import joints
    rng=Random(5862)
    w.use('Teaching_apron')
    p=Polygon([(104.737,85.025),(134.96,69.205),(175.614,52.371),(200.81,50.337),
       (205.23,58.319),(193.376,61.037),(151.168,74.305),(122.25,83.495),(103.87,88.127)])
    apron=p.difference(w.base.buffer(.153)).difference(lane(103,209))
    apron=apron.intersection(w.teaching.union(lane(95.,201.,10.03)))
    w.slab(apron,HIGH-.061,HIGH+.037,'bfbab1','paving')
    a=-.298
    for i in range(15):
        pos=shift((110.863,85.),a,i*6.236)
        g=strip(shift(pos,a,0,-12.034),shift(pos,a,0,2.621),3.052)
        w.slab(g.intersection(apron),HIGH+.018,HIGH+.045,'aeaca7' if i%3 else 'd3cfc5','paving')
    joints(w,apron,HIGH+.052,(193.92,65.28),a,.611,.623,'b0aba2')
    # Soft planted edge rather than dividing the two forecourts by rails.
    v=[(201.419,-4.38),(211.045,-5.319),(231.136,-7.34),(239.741,-9.352)]
    for (x,d),(X,D) in zip(v,v[1:]):
        p=(x,edge(x,d));q=(X,edge(X,D))
        p2=(x,edge(x,-4.117));q2=(X,edge(X,-4.117))
        for u in range(3):
            # Triangulate the small twisted strip between both paths.
            def pt(p,p2,f):
                return (p[0],p[1]*(1-f)+p2[1]*f,
                        HIGH+.136+(PROFILE.z(p[0])-HIGH)*f)
            a1,a2=pt(p,p2,u/3),pt(p,p2,(u+1)/3)
            b1,b2=pt(q,q2,u/3),pt(q,q2,(u+1)/3)
            w.face([a1,b1,b2,a2],('477028','395527','55712b')[u],'meadow')
        for u in (.04,.514,.945):
            w.bar(pt(p,p2,u),pt(q,q2,u),.129,.179,'777b60','stone')
        count=ceil((X-x)/.708)
        for i in range(count):
            f=(i+.5)/count
            for u in (.176,.379,.652,.84):
                x1=x+(X-x)*f
                off=d+(D-d)*f
                y=edge(x1,off*(1-u)-4.117*u)
                z=HIGH+(PROFILE.z(x1)-HIGH)*u
                shrub(w,(x1,y),.451,z+.113,
                      rng.choice(('48651e','557737','5d8132','36521b')),'bush',.948,1)
        if X-x>3:
            w.bar((*p,HIGH+.053),(*q,HIGH+.053),.172,.127,'c3c1b3','stone')
            add_walls(w,[(strip(p,q,.145),HIGH,HIGH+.762)])
