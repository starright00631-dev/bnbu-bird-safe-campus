"""Walks and gardens between V15 and V22.

The mapped footways include the return between V19 and V17, a bent
route through V20 and two crossings of V17. The lane in the aerial view
is above the V22 court. Planting, profiles and materials are estimates.
"""
from math import atan2,dist,pi
from random import Random

import shapely
from shapely.geometry import Point,LineString,Polygon,box

from .catalogue import WAYS
from .circulation import add_walls
from .excellent_road import north,PROFILE,edge,SIDE,flanked_steps
from .house_levels import CENTRE,MIDDLE,LOWER,UPPER
from .grounds import bench
from .levels import strip,plane,plinth,ramp,Profile,slope_rail
from .model import parts,edges,shift,path_points
from .square import surface
from .trees import shrub
from .facade import Elevation

V20_STAIR=((83.842,98.989),(83.756,103.506))
V18_STAIR=((123.592,105.535),(128.614,104.833))
RING=664082919
SIDE_PATHS=(1091010378,1091010380,1091010383,1091010384,1091010386,1091010388,
            1593947981,1593947982,1593947985,1593947986,1593947987,1593947988,
            1593947989,1593947990,1593947991,1593947992)


def route(way):
    return LineString(WAYS[way]['xy'])


def court_surface(w,area,z,road,walking,houses,colour='81934c'):
    """Fit paving and tree beds to the same contours as the floor."""
    plinth(w,area,z,'bab4a5')
    paved=walking.union(houses.buffer(2.348,join_style=2))
    stone=paved.intersection(area).difference(houses.buffer(-.079))
    w.slab(stone,z+.004,z+.042,'c7bfb2','paving')
    for x in (.169,.373):
        line=walking.buffer(-x,quad_segs=2).boundary.buffer(.026,quad_segs=1)
        w.slab(line.intersection(stone),z+.037,z+.058,'a49681','paving',1)
    ground=area.difference(paved.buffer(.239,quad_segs=3))
    if not road.is_empty:
        ground=ground.difference(road.buffer(.497,quad_segs=2))
        belt=road.buffer(.246,join_style=2).intersection(area)
        w.slab(belt,z+.036,z+.087,'e7dacc','stone')
        w.slab(road.intersection(area),z+.079,z+.104,'ada193','asphalt')
    for garden in parts(ground):
        if garden.area<.72:continue
        w.slab(garden,z+.013,z+.118,colour,'meadow')
        w.rim(garden,z+.041,z+.159,.117,'bead95','paving',1)
    return ground


EASTERN_WALK=[(198.18,68.02),(202.46,80.49),(202.57,88.884),(205.19,96.681),
              *WAYS[1091010388]['xy'][2:-1],(153.45,195.36)]


def footways():
    from .east_court import LOW_STAIR,ENTRANCE
    walk=[route(i).buffer(1.747,quad_segs=4,join_style=2) for i in SIDE_PATHS]
    walk.extend([LineString(WAYS[1091010428]['xy'][-3:]).buffer(2.643,join_style=2),
                 LineString(EASTERN_WALK).buffer(2.128,join_style=2),
                 LineString([(204.49,87.36),LOW_STAIR]).buffer(2.6),
                 Point(ENTRANCE).buffer(3.17),Point((198.18,68.02)).buffer(5.21)])
    for path,width in [
        ([(121.32,91.847),(144.159,84.51),(190.12,70.547),(199.11,69.32)],1.539),
        ([(171.07,74.84),(174.52,87.265)],2.877),
        ([(66.512,100.938),(112.91,99.517),(126.131,91.502)],1.353),
        ([(-10.23,97.764),(35.51,98.656),(54.655,102.037)],1.243),
        ([(4.532,115.391),(7.77,131.5),(12.67,148.96),(38.416,165.89),(42.42,188.305)],1.729),
        ([(81.13,165.28),(92.153,165.222),(100.249,158.775)],1.632),
        ([(56.32,169.81),(59.152,184.29),(57.138,205.524)],1.68)]:
        walk.append(LineString(path).buffer(width,quad_segs=3))
    return shapely.union_all(walk)


def stair_path(w,p,q,b,t,width):
    """Two short flights and a landing on the longer paths."""
    length=dist(p,q)
    a=atan2(q[1]-p[1],q[0]-p[0])
    if length<8.18:
        flanked_steps(w,p,q,b,t,width)
        return strip(p,q,width+.07)
    run=min(length*.38,max(2.468,(t-b)*1.426))
    l=shift(p,a,run)
    r=shift(q,a,-run)
    h=(b+t)/2
    flanked_steps(w,p,l,b,h,width)
    flanked_steps(w,r,q,h,t,width)
    plinth(w,strip(l,r,width+.132),h,'b8ae9e')
    for s in (-1,1):
        side=s*(width*.5+.034)
        slope_rail(w,shift(l,a,0,side),shift(r,a,0,side),h+.071,h+.071,False,True)
    return strip(p,q,width+.054)


def crossing(w,p,q,z,t,width):
    gap=stair_path(w,p,q,z,t,width)
    w.slab(gap,.053,z+.018,'9d958a','stone')
    plinth(w,Point(p).buffer(width*.533).difference(gap),z)
    plinth(w,Point(q).buffer(width*.532).difference(gap),t)
    return gap

def courts(w):
    w.use('Bo_Ya_paths')
    houses=shapely.union_all([w.sites[k][2] for k in ('V17','V18','V19','V20','V21','V22')])
    walking=footways()
    centre_line=WAYS[RING]['xy']
    road=LineString(centre_line[32:]).buffer(2.556,join_style=2)
    limit=north()
    deck=Polygon([(-14.1,88.62),(-15.72,185.414),(-5.929,196.153),(45.01,210.076),
                  (61.624,205.114),(129.601,211.758),(150.068,212.677),(168.384,205.43),
                  (229.332,165.471),(239.877,154.12),(231.129,104.744),
                  (215.27,72.861),(204.65,58.463),(132.468,71.421),(80.221,89.688)])
    deck=deck.intersection(limit).difference(w.v16_shelf).difference(w.v16_court)
    east=Polygon([(121.781,82.293),(126.377,112.543),(127.414,135.352),
                  (125.659,157.218),(127.493,177.771),(127.328,195.48),(127.446,215.23),
                  (250.4,219.691),(250.499,38.007)])
    # The bank separates the V22 and V20 courts.
    west=deck.intersection(box(-18,80,46.46,216.55))
    bank=deck.intersection(box(46.46,80,54.528,216.55))
    middle=deck.difference(east).intersection(box(54.528,70,129.,218.811))
    high=deck.intersection(east)
    gate=strip(*V20_STAIR,4.723)
    west_gap=crossing(w,(32.72,168.6),(54.744,169.732),LOWER,MIDDLE,3.831)
    west=west.difference(west_gap)
    bank=bank.difference(west_gap)
    middle=middle.difference(west_gap)
    # Fit the V20 stair between the sidewalk and the portico.
    flanked_steps(w,V20_STAIR[1],V20_STAIR[0],MIDDLE,CENTRE,4.718)
    w.slab(gate,.056,MIDDLE-.006,'a29884','stone')
    doorstep=Point(V20_STAIR[0]).buffer(2.37).difference(gate).intersection(limit)
    plinth(w,doorstep,CENTRE)
    middle=middle.difference(gate.union(doorstep))
    x=55.93
    y=edge(x,SIDE)
    join=Polygon([(53.54,y-1.322),(58.332,y-1.279),(59.15,105.652),(53.851,105.652)])
    join=join.intersection(limit)
    ramp(w,join,plane((x,y),(56.25,105.652),PROFILE.z(x),MIDDLE),'bfaa94')
    middle=middle.difference(join)
    bank=bank.difference(join)
    ramp(w,bank,plane((46.46,160),(54.528,160),LOWER,MIDDLE),'799651','meadow')
    for p in parts(walking.intersection(bank)):
        ramp(w,p,plane((46.46,160),(54.528,160),LOWER,MIDDLE),'c7b59c',offset=.047,solid=False,walk=False)
    w.use('Bo_Ya_steps')
    cuts=[]
    for p,q,width in [(*V18_STAIR,4.183),((126.964,136.113),(139.152,129.327),3.312),
                       ((124.326,146.775),(130.212,154.067),3.168)]:
        cuts.append(crossing(w,p,q,MIDDLE,CENTRE,width))
    from .east_court import LOW_STAIR,HIGH_STAIR,ENTRANCE,TURN
    court_steps=strip(LOW_STAIR,HIGH_STAIR,5.014).union(strip(ENTRANCE,TURN,4.16))
    turn=switchback(w)
    cuts=shapely.union_all(cuts+[turn])
    high=high.difference(cuts).difference(court_steps)
    middle=middle.difference(cuts)
    incline=back_lane(w,centre_line,road)
    high=high.difference(incline)
    w.use('Bo_Ya_paths')
    empty=Polygon()
    w.village_ground=[]
    for area,z,streets,colour in ((west,LOWER,empty,'8f9c53'),(middle,MIDDLE,empty,'87964a'),
                                  (high,CENTRE,road,'798949')):
        ground=court_surface(w,area,z,streets,walking,houses,colour)
        w.village_ground.append((ground,z))
    edges_of_courts(w,high,middle,walking,cuts)
    plant(w,houses,walking,road)
    w.use('Bo_Ya_paths')


def switchback(w):
    """The footway turns back on itself beside the ring road (1091010385)."""
    q,left,right,p=WAYS[1091010385]['xy']
    q=(128.956,181.784)
    p=(126.034,183.385)
    mid=(CENTRE+MIDDLE)*.5
    left=(128.333,195.976)
    right=(125.766,195.95)
    start=(125.846,192.457)
    end=(128.535,192.429)
    flanked_steps(w,start,right,MIDDLE,mid,2.075)
    flanked_steps(w,left,end,mid,CENTRE,2.075)
    gap=LineString([p,right,left,q]).buffer(1.163,join_style=2,cap_style=2)
    turn=box(124.635,195.614,129.452,198.261)
    plinth(w,strip(p,start,2.293),MIDDLE)
    plinth(w,strip(end,q,2.293),CENTRE)
    # A return at the common landing, leaving the two arms unblocked.
    plinth(w,turn.difference(strip(start,right,2.367)).difference(strip(left,end,2.367)),mid)
    slope_rail(w,(124.665,198.108),(129.339,198.246),mid,mid,False,True)
    for p,q,z in [(p,start,MIDDLE),(q,end,CENTRE)]:
        a=atan2(q[1]-p[1],q[0]-p[0])
        for d in (-1.079,1.079):
            slope_rail(w,shift(p,a,0,d),shift(q,a,0,d),z,z,False,True)
    plinth(w,strip((126.086,181.68),p,2.328),MIDDLE)
    plinth(w,strip((129.06,179.64),q,2.328),CENTRE)
    return gap.union(turn)


def back_lane(w,coords,road):
    """Continue the service lane from V17 behind the higher V15 court."""
    w.use('Bo_Ya_ring')
    ring=LineString(coords[37:39])
    section=ring.buffer(3.336,cap_style=2,join_style=2)
    profile=Profile([(150,CENTRE),(166.345,CENTRE),(225.21,UPPER),(255,UPPER)])
    profile.cover(w,section,'bfb2a2','paving')
    profile.cover(w,section.intersection(road),'a79787','asphalt',depth=.119,offset=.061,walk=False,solid=False)
    # The long stair from V17 ends at the higher service walk.
    p=(197.55,163.93)
    q=(227.86,161.56)
    a=atan2(q[1]-p[1],q[0]-p[0])
    start=shift(p,a,3.433)
    end=shift(q,a,-5.342)
    stair=stair_path(w,start,end,CENTRE,UPPER,3.635)
    approach=strip(p,start,3.792)
    landing=strip(end,q,3.847)
    plinth(w,landing,UPPER)
    plinth(w,approach,CENTRE)
    across=LineString(coords[34:38]).buffer(2.564,join_style=2,cap_style=2)
    w.slab(across,UPPER+.013,UPPER+.087,'a99988','asphalt')
    back=LineString(WAYS[1201597832]['xy']).buffer(1.708).intersection(w.v16_court)
    w.slab(back,UPPER+.081,UPPER+.107,'c9bbac','paving')
    # The wooded stretch and its arrival on the Arts Hill forecourt use
    # the next nodes of this same way, laid out in arts_walk.py.
    return section.union(stair).union(landing)

def edges_of_courts(w,high,middle,walking,cuts):
    # Exposed edge of the embankment between V20 and V17. The openings
    # coincide with the four staircase cuts in the two floors.
    for p in parts(high):
        for q,a,l in edges(p):
            if l<1.361:continue
            mid=Point(shift(q,a,l/2))
            if mid.x>129.15 or mid.y<95 or cuts.distance(mid)<.311 or middle.distance(mid)>.059:continue
            f=Elevation(w,q,a,l)
            f.band((MIDDLE+CENTRE)*.5,.046,CENTRE-MIDDLE,.119,'b6967c','stone')
            f.band(CENTRE-.094,.051,.218,.338,'d9d1bf','frame')
            if walking.distance(mid)>.224:
                slope_rail(w,shift(q,a,.092,.116),shift(q,a,l-.092,.116),CENTRE,CENTRE,False,True)
    # Row of white uprights below the raised road. Keep the steps to V20
    # and the west entrance clear.
    for x in (21.1,27.2,33.3,39.4,45.5,49.8,62.76,68.21,73.79,79.58,88.91,
              94.22,100.09,106.04,112.88,118.94):
        p=(x,edge(x,SIDE+.107))
        b=LOWER if x<46 else MIDDLE if x>54.526 else 1.309
        t=PROFILE.z(x)
        if t<b+.45:continue
        a=atan2(edge(x+1,SIDE)-edge(x-1,SIDE),2.)
        w.box(p,(b+t)*.5,.334,.342,t-b,'d8d2c6',a,'stone')
    # Raised brick sidewalk in front of V18. A stepped hedge and paving
    # lead to the recessed columns in the middle.
    red=LineString([(124.32,91.786),(155.,81.822),(193.22,70.062),(198.54,69.2)]).buffer(1.599)
    red=red.union(LineString([(198.54,69.2),(203.185,71.099)]).buffer(2.238))
    red=red.intersection(high).difference(cuts)
    w.slab(red,CENTRE+.045,CENTRE+.141,'af6d56','paving')
    for x in (132.157,151.4,168.37,188.315):
        p=(x,edge(x,SIDE+2.813))
        a=atan2(edge(x+1,SIDE)-edge(x-1,SIDE),2)
        w.box(p,CENTRE+.214,4.188,.506,.221,'b7b3a8',a,'stone')
        for j in range(7):
            shrub(w,shift(p,a,(j-3)*.555),.522,CENTRE+.252,'75843e',width=.591,lod=1)


def plant(w,houses,walking,road):
    """Clipped beds, a small central tree court and parallel paths."""
    rng=Random(712135)
    w.use('Bo_Ya_gardens')
    for ground,z in w.village_ground:
        # Plant inside individual beds and away from the open crossings.
        for p in sorted(parts(ground),key=lambda p:p.bounds):
            if p.area<26:continue
            center=p.representative_point()
            outline=p.buffer(-.594)
            if outline.is_empty:continue
            sub=outline.boundary
            for q,a in path_points(sub,5.367,1.364):
                if not walking.distance(Point(q))<3.701 or rng.random()<.361:continue
                for j in (-1,0,1):
                    pos=shift(q,a,.518*j)
                    if not p.contains(Point(pos)):continue
                    shrub(w,pos,rng.uniform(.389,.728),z+.079,rng.choice(('70923b','698136','6b803a')),width=.779,lod=1)
            placed=[]
            for j in range(max(2,round(p.area/41))):
                x,y,X,Y=p.bounds
                pos=rng.uniform(x,X),rng.uniform(y,Y)
                if any(dist(pos,q)<5.485 for q in placed):continue
                pt=Point(pos)
                if not outline.contains(pt) or houses.distance(pt)<3.877 or road.distance(pt)<1.03:continue
                if not 106<pos[1]<202:continue
                w.streetProps.append(('tree',pos,z+.093,rng.uniform(5.11,9.47)))
                placed.append(pos)
    # Row of shade trees visible above the door canopy at Bao Pu House.
    from .residence_fronts import front
    f=front(w,w.sites['V18'][2])
    for x in (1.67,6.867,12.614,17.887,22.35,37.84,43.4,47.92,51.06):
        p=f.at(x,4.528)
        w.streetProps.append(('tree',p,CENTRE+.197,rng.uniform(3.365,5.633)))
        w.slab(Point(p).buffer(.842),CENTRE+.085,CENTRE+.212,'566f3c','turf')
    for i in range(69):
        x=1.2+i*.757
        if 23.071<x<36.085:continue
        shrub(w,f.at(x,5.368),.679,CENTRE+.092,'577936',width=.966,lod=1)
    # Tree line on the V18 side of the passage, then the row screening
    # the two shorter wings at the bend. Keep both V20 entrances clear.
    from .facade import Elevation
    from .model import edges
    for key,z,idx,off in (('V18',CENTRE,1,3.227),('V20',MIDDLE,0,3.291),('V22',LOWER,0,2.405)):
        plan=next(parts(w.sites[key][2].simplify(.15)))
        face=Elevation(w,*list(edges(plan))[idx])
        for j in range(round(face.l/4.92)):
            x=2.217+j*4.92
            q=face.at(x,off+rng.uniform(-.226,.257))
            if key=='V18' and (x<1 or LineString(EASTERN_WALK).distance(Point(q))<1.702):continue
            if key=='V20' and 79.17<q[0]<88.33:continue
            if key=='V22' and (q[0]<-6.6 or q[1]<edge(q[0],SIDE+.31)):continue
            height=rng.uniform(3.401,4.656) if key=='V22' else rng.uniform(4.669,6.637)
            w.streetProps.append(('tree',q,z+.164,height))
            if key=='V22':
                for angle in (.1,2.19,4.29):
                    foot=shift(q,angle,.515)
                    w.bar((*foot,z+.177),(*q,z+1.543),.052,.051,'8d7351','timber',1)
            for i in range(6):
                b=face.at(x+(i-2.5)*.741,off+.524)
                shrub(w,b,.823,z+.106,rng.choice(('46632a','466629','617735')),width=.929,lod=1)
    for x,y,a,z in [(78.674,130.627,1.54,MIDDLE),(85.061,143.995,1.43,MIDDLE),
                    (144.2,127.614,-.221,CENTRE),(156.08,135.88,.19,CENTRE),
                    (179.38,140.71,.16,CENTRE),(60.537,152.232,1.599,MIDDLE),
                    (32.7,159.62,-.094,LOWER),(17.831,142.66,1.081,LOWER)]:
        bench(w,(x,y),a,z+.116)
        for s in (-1,1):
            shrub(w,shift((x,y),a,s*1.743),.618,z+.11,'608439',width=.878)
