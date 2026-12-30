"""Teaching court above the lake.

The photographs align the rail under T5 with T4's first upper slab.
OSM way 1091010428 gives the raised route and 1091010418 the descent.
Other edges of the terrace and the transitions onto the green are estimated.
The datum is a local rendering choice. These are not surveyed heights.
"""
from contextlib import contextmanager
from math import atan2,dist,pi
from random import Random

import shapely
from shapely.geometry import LineString, Point, Polygon

from .model import shift,parts,edges
from .catalogue import WAYS
from .land import outline,rail
from .facade import Elevation,WHITE
from .court_wings import rect
from .lecture_fronts import axis,panel_windows

# Fits of the east and south teaching photographs put the podium at
# 3.97 and 3.99 m and the next gallery at 7.59 and 7.57 m. A shared
# factor preserves the relationships between the inclined beams,
# panels, stepped link floors and routes in the local classroom parts.
SCALE=1.09
DELTA=3.55
# The quay wall is visible between paving and water in both pictures.
# Its crest is the datum for the entire lower court. This also brings
# the broad T5 walk flush with the LRC canopy at the stair head.
from .square import SQUARE
COURT_RISE=DELTA*SCALE
COURT_HIGH=round((DELTA+.13)*SCALE,5)
BANK=round(SQUARE-COURT_HIGH,5)
RISE=round(BANK+COURT_RISE,5)
HIGH=SQUARE
COURT_CROSSING=round((DELTA+3.39)*SCALE,5)
CROSSING=round(BANK+COURT_CROSSING,5)
ELEVATED=('T5','T6','T7')

@contextmanager
def raised(w,rise=RISE,scale=1.):
    """Shift a self-contained assembly including labels, obstacles and treads."""
    if not rise and scale==1:
        yield
        return
    if w.datum or w.storey_scale!=1:
        raise ValueError('Cannot nest local ground levels')
    start=len(w.solids)
    seen={key:len(w.access.get(key,[])) for key in ('decks','high','stairs','ramps')}
    beds=len(w.beds)
    props=len(w.streetProps)
    trees=len(w.trees)
    w.datum=rise
    w.storey_scale=scale
    try:
        yield
    finally:
        w.datum=0.
        w.storey_scale=1.
    for wall in w.solids[start:]:
        wall[1]=round(wall[1]*scale+rise,4)
        wall[2]=round(wall[2]*scale+rise,4)
    for key,start in seen.items():
        for item in w.access.get(key,[])[start:]:
            for index in ((2,3) if key in ('stairs','ramps') else (1,)):
                item[index]=round(item[index]*scale+rise,5)
    for i in range(beds,len(w.beds)):
        p,a,l,d,b,c,flowers=w.beds[i]
        w.beds[i]=(p,a,l,d,b*scale+rise,c,flowers)
    for i in range(props,len(w.streetProps)):
        a,p,b,h=w.streetProps[i]
        w.streetProps[i]=a,p,b*scale+rise,h
    for tree in w.trees[trees:]:
        tree[2]=tree[2]*scale+rise
        tree[3]*=scale


def terrace():
    # Follow Excellent Road, cutting back at T4 to retain the lower plaza,
    # the SSAC stair and the service walk. The surface is slightly below
    # the paving pieces, which have their own finish and edging.
    return Polygon([
        (-6.94,.3),(13.21,-1.21),(48.91,-2.62),(71.92,-4.01),
        (98.28,-3.81),(126.17,-14.163),(128.83,-15.062),
        (151.18,-23.786),(194.567,-40.805),(195.54,-42.564),
        (201.595,-38.829),(203.048,-32.785),(221.277,-17.365),
        (225.682,-13.171),(230.466,-17.087),(226.257,-22.126),
        (235.711,-30.024),(247.592,-15.785),(240.484,-9.851),
        (241.054,-3.565),(248.211,1.369),(248.685,20.494),
        (249.551,34.44),(241.716,46.583),(229.16,53.137),
        (190.71,63.017),(151.13,73.681),(115.19,85.123),
        (86.067,88.375),(13.393,87.184),(10.647,68.749),
        (7.053,53.526),(-8.413,49.773)
    ])


def slope(w,p,q,width,stone=False):
    from .grounds import grade
    line=LineString([p,q])
    path=line.buffer(width/2,cap_style=2)
    def level(x,y):
        return .101+(HIGH-.101)*line.project(Point(x,y),normalized=True)
    grade(w,path,level,.304,'b7b2a9' if stone else '729449','paving' if stone else 'meadow',True)
    w.access.setdefault('ramps',[]).append([list(p),list(q),.101,HIGH,width])
    w.exclusion.append(path)
    if stone:
        a=atan2(q[1]-p[1],q[0]-p[0])
        for s in (-1,1):
            left=shift(p,a,0,s*width/2)
            right=shift(q,a,0,s*width/2)
            w.bar((*left,.116),(*right,HIGH),.238,.125,'dedacc','stone')
            w.bar((*left,.226),(*right,HIGH+.106),.179,.189,'c8c4b8','stone')
            w.bar((*left,1.157),(*right,HIGH+1.037),.066,.072,'888a89','metal')
            for j in range(9):
                r=shift(left,a,j*dist(p,q)/8)
                z=level(*r)
                w.pole(r,z+.138,z+1.044,.033,'7a7b76','metal',1)


def rim(w,surface):
    """Handrails at the upper walk, slit openings along the lower passage."""
    from .society_court import trim_solid,STAIR,datum,rings,library_steps
    f=datum(w)
    from .excellent_road import teaching_cut,closed_edge
    surface=surface.difference(teaching_cut())
    # The stair from the V16 side is way 1255487970. A second stair
    # perpendicular to it used to block the tiled ground floor between
    # T5 and the student activities centre. The lower walk runs through.
    opening=LineString([f.at(*v) for v in STAIR[:2]]).buffer(STAIR[2]*.5,cap_style=2)
    with raised(w,BANK):
        lrc=library_steps(w,f)
    ground=surface.difference(opening.union(lrc))
    inner=trim_solid(w,ground)
    canopy=ground.difference(inner)
    for part in parts(canopy):
        if part.area<.023:continue
        w.slab(part,HIGH-.342,HIGH-.141,'dbd9d2','frame')
        w.access.setdefault('high',[]).append([outline(part),HIGH,None,rings(part)])
    w.slab(inner,.036,RISE+.022,'a19b91','stone')
    w.slab(inner,RISE+.012,RISE+.051,'c1bbaf','paving')
    for g in parts(inner):
        w.access.setdefault('decks',[]).append([outline(g),HIGH,rings(g)])
    w.exclusion.append(surface)
    gaps=shapely.union_all([Point(x,y).buffer(r) for x,y,r in [
        (196,-41,6.228),(240,-16,5.289),(8.14,49.32,6.74),
        (244.31,-8.16,4.96),(225.47,-20.512,4.026),(146.76,-22.51,5.116),(249.101,33.343,3.298)]])
    from .bo_ya_access import crossing
    # The red bridge crosses the north edge obliquely. Omit the full
    # width of the crossing from the rail, not just its centre line.
    gaps=gaps.union(LineString(crossing()).buffer(2.414))
    for q,a,l in edges(next(parts(surface))):
        edge=LineString([q,shift(q,a,l)])
        if closed_edge(*shift(q,a,l/2)):continue
        if q[0]<130 and q[1]<1 or 201.57<q[0]<245 and q[1]<-5:continue
        for line in shapely.get_parts(edge.difference(gaps)):
            if line.length<.75:continue
            span=Elevation(w,line.coords[0],a,line.length)
            span.band(RISE-.124,.032,.451,.168,'dddbd1','frame')
            rail(w,span.at(0),a,span.l,HIGH,1.104,True)
            if line.length<6.2 or 190<q[0]<249 and q[1]<-9:continue
            count=max(1,round(line.length/4.7))
            pitch=span.l/count
            for j in range(count):
                u=(j+.5)*pitch
                span.box(u,1.924,.057,pitch-.496,1.739,.171,'6c6963','screen')
                span.box(u,2.81,.164,pitch-.39,.123,.274,'dad5ca','stone')
    # Mapped incline 1202694751 runs beside the library, descending
    # towards T6. The elevated path to T5 remains above its north rail.
    slope(w,(129.94,-17.22),(194.586,-42.124),2.36,True)
    landing=Polygon([(192.98,-42.972),(195.99,-44.317),(199.072,-40.618),(195.148,-39.075)])
    w.slab(landing,HIGH-.32,HIGH,'bdb6a7','paving')
    w.access.setdefault('high',[]).append([outline(landing),HIGH])
    return ground

def grove(w,ground):
    """The clock lawn, lychee plaza and three rows of low stone seats."""
    from .green import hedge
    rng=Random(3241)
    lawn=Polygon([(16.32,-4.31),(53.81,-5.28),(84.81,6.98),(102.374,13.412),
        (99.92,26.3),(59.371,45.271),(17.46,44.36)]).intersection(ground)
    field=Polygon([(61.234,6.12),(70.366,7.98),(77.604,16.12),(71.177,31.968),
                  (57.33,45.92),(48.5,43.3),(49.143,29.62)])
    green=shapely.union_all([lawn,field]).difference(w.base.buffer(1.127)).difference(w.paving)
    w.slab(green,.044,.146,'819a4d','meadow')
    from .clock_green import lychee_garden
    lychee_garden(w,ground,rng)
    # The projecting windows overlook a tree screen, not an orchard on the open green.
    for x,y in [(29.37,20.91),(33.22,22.09),(52.72,36.303),(42.43,18.83),
                (55.12,28.1),(61.84,20.3),(62.946,16.884),(64.069,27.72),
                (60.66,33.018),(75.843,12.867),(79.846,16.76),(84.455,16.631),
                (89.634,18.474),(95.177,18.072),(96.788,21.799)]:
        point=Point(x,y)
        if not w.paving.contains(point) and w.base.distance(point)>1.324:
            w.streetProps.append(('tree',(x,y),.164,rng.uniform(5.2,8.779)))
    walk=LineString(WAYS[1201716523]['xy']).buffer(1.956,join_style=2)
    for x,y,a in [(83.84,11.177,.385),(94.14,17.636,.136),(55.72,41.77,.72)]:
        hedge(w,rect(Elevation(w,(x,y),a,1),-3.91,4.19,.457,-.616).difference(walk),'63782c',.475,rng)


def bridge_bay(w,key):
    """Glazed wing with a planted roof adjoining the raised crossing."""
    support=next(g for g,b,t,n,r in w.sites[key][0] if r=='bridge_link')
    other=next(g for g,b,t,n,r in w.sites[key][0] if r=='overhang_wing')
    candidates=[v for v in edges(next(parts(support))) if v[2]>14]
    q,a,l=max(candidates,key=lambda v:other.distance(Point(shift(v[0],v[1],v[2]/2))))
    f=Elevation(w,q,a,l)
    # At T4 the short side of the return is visible from the island.
    top=6.635
    bottom=3.39
    front=.017
    count=8
    outer=Elevation(w,f.at(0,front),a,l)
    panel_windows(outer,0,l,.074,bottom,top,count)
    band=rect(f,-.111,l+.111,front+.315,front-4.514)
    w.slab(band.buffer(-.362,join_style=2),bottom-.26,top-.241,'b99878','stone')
    w.slab(band,bottom-.417,bottom+.039,'94918b','slate')
    w.slab(band,top-.283,top+.084,'91918c','slate')
    w.slab(band.buffer(-.172,join_style=2),top+.08,top+.196,'34632e','turf')
    w.rim(band,top+.018,top+.236,.111,'dad6cd','metal')
    for h in (bottom,top):
        outer.band(h-.08,.377,.438,.21,'868481','slate')
    for start in (True,False):
        r=Elevation(w,f.at(0 if start else l,front-4.478 if start else front),
                    a+(-1 if start else 1)*pi/2,4.521)
        panel_windows(r,0,r.l,.12,bottom,top,2)
    from .circulation import add_walls
    add_walls(w,[(band,bottom-.247,top+.188)])
    for u in (1.35,l*.49,l-1.349):
        w.pole(f.at(u,-.818),.032,bottom-.278,.231,'dedace','frame')


def courtyard(w,ground):
    from .green import hedge
    from .grounds import bench
    from .trees import shrub
    w.use('Lecture_courts')
    rng=Random(6914)
    for key in ('T5','T6'):
        main=next(g for g,b,t,n,r in w.sites[key][0] if r=='main_wing' and t>20)
        f=axis(w,main)
        # The upper walk has alternating grey and pale stone bands.
        for a,b,col in ((.411,5.271,'999793'),(5.271,10.674,'c5c1b7'),(10.674,12.559,'b6b0a5')):
            g=rect(f,-.183,60.51,a,b).intersection(ground)
            if key=='T5' or a>5:
                w.slab(g,.079,.124,col,'paving')
        for y in (5.221,10.637):
            w.slab(rect(f,.236,59.29,y-.089,y+.089).intersection(ground),.118,.139,'d5d0bf','stone')
        for i in range(27):
            u=.541+2.021*i
            w.slab(rect(f,u,u+.02,5.19,10.599).intersection(ground),.122,.135,'938d84','stone')
        if key=='T6':
            # Two separate clipped beds. The nearest one has a small
            # bench along its outer edge.
            lawn=Polygon([f.at(*p) for p in ((16.84,.522),(38.715,.532),(40.345,6.829),
                   (34.236,9.776),(19.442,11.933),(14.91,8.452))])
            w.slab(lawn,.152,.254,'6a8732','meadow')
            w.rim(lawn,.111,.284,.187,'b3ae9f','stone')
            for y,c,h in ((.41,'537021',.778),(2.826,'4b6822',.659),(5.24,'718637',.332)):
                strip=rect(f,17.597,43.412,y,y+2.474).intersection(lawn)
                hedge(w,strip,c,h,rng)
            for lo,hi in ((18.84,25.81),(29.143,36.34)):
                strip=rect(f,lo,hi,13.846,16.347).intersection(ground)
                hedge(w,strip,'51692a',.654,rng)
                bench(w,f.at((lo+hi)/2,13.412),f.a,.154,False)
            hedge(w,rect(f,4.689,10.897,.57,2.481),'536f24',.531,rng)
            w.streetProps.append(('tree',f.at(6.469,2.157),.186,5.42))
        else:
            for u in (14.811,30.244):
                w.box(f.at(u,6.197),.14,1.129,.578,.044,'65655e',f.a,'screen')

    for id in ('T5','T6'):
        w.use(id)
        bridge_bay(w,id)
    w.use('Lecture_courts')


def platform(w):
    from .lecture import courts
    surface=terrace()
    w.use('Teaching_terrace')
    grade=rim(w,surface)
    w.teaching=grade
    green_slope(w)
    from .society_court import lower
    with raised(w,BANK):
        lower(w)
    with raised(w,scale=SCALE):
        # Do not cover the cuts made for stairs with paving or lawn.
        w.slab(grade.intersection(w.paving),.049,.096,'bdb7b0','paving')
        w.slab(grade.intersection(w.gardens),.053,.123,'86a24e','meadow')
        path=LineString(WAYS[1091010428]['xy'][5:11]).buffer(2.52,join_style=2)
        w.slab(grade.intersection(path),.089,.112,'d0cdc1','paving')
        courts(w)
        grove(w,grade)
        courtyard(w,grade)

def green_slope(w):
    """Low grassy return between T3, the red path and the lychee lawn."""
    from .square import surface
    g=Polygon([(-6.928,.403),(71.929,-3.872),(71.925,-22.67),(-6.919,-18.4)])
    exit=LineString([(-14.74,-11.39),(1.266,-18.97)]).buffer(2.191,cap_style=2)
    g=g.difference(exit)
    # Both ends land on the same upper campus level. The sloped green
    # rises towards the library beyond the east end of this lawn.
    w.slab(g,.052,HIGH-.127,'a6a296','stone')
    w.slab(g,HIGH-.13,HIGH+.036,'789349','meadow')
    w.exclusion.append(g)
    surface(w,g,HIGH)
    for way in (1091010425,1091010424,1201716522):
        strip=LineString(WAYS[way]['xy']).buffer(1.695,join_style=2).intersection(g)
        w.slab(strip,HIGH+.031,HIGH+.086,'c9c3ba','paving')
    for q,r,d in [((70.285,-22.321),(70.285,-3.681),3.093),((13.51,-18.782),(13.51,-.403),3.427)]:
        path=LineString([q,r]).buffer(d*.5,cap_style=2)
        w.slab(path,HIGH+.033,HIGH+.089,'c6c4bc','paving')
        w.access['ramps'].append([list(q),list(r),HIGH,HIGH,d])
