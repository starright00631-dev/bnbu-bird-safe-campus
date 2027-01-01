"""Graded connections, pedestrian approaches and gardens on both campuses."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, Point
from .catalogue import WAYS, BASE, shape, parts
from .land import rail, outline
from .landmarks import stairs, drum
from .model import shift, TAU, sin, cos, edges, path_points
from .facade import WHITE

PIER_STEPS=(((315.99,-125.43),(318,-128)),((290.85,-8.7),(288.7,-6)),((350.61,-4.94),(352.4,-2)))

def bridge_opening():
    # Keep the circular paving, abutment and stair aperture coincident.
    return LineString([PIER_STEPS[1][1],*WAYS[1255487972]['xy']]).buffer(2.262,cap_style=2)


def grade(w,p,level,depth,col,finish,solid=False):
    """Triangulate both the sloping top and its visible edge."""
    for part in parts(p):
        triangles=shapely.constrained_delaunay_triangles(part)
        pts=shapely.get_coordinates(shapely.orient_polygons(triangles)).reshape(-1,4,2)[:,:3].reshape(-1,2)
        w.face([(x,y,level(x,y)) for x,y in pts],col,finish)
        if not solid:
            w.face([(x,y,level(x,y)-depth) for x,y in pts[::-1]],'c3c0b8','stone')
        for q,a,l in edges(part):
            r=shift(q,a,l)
            z,h=level(*q),level(*r)
            w.face([(*q,0 if solid else z-depth),(*r,0 if solid else h-depth),
                    (*r,h),(*q,z)],'c6c2b8' if solid else 'e4e1d5','stone')

def span(w,points,width,level,balustrade=True,paved=True,pillars=True,openings=None):
    line=LineString(points)
    walk=line.buffer(width/2,cap_style=2,join_style=2).buffer(.012,join_style=2)
    grade(w,walk,level,.36,'cbc7bf' if paved else 'b37757','paving' if paved else 'timber')
    w.exclusion.append(walk)
    for p,q in zip(points,points[1:]):
        w.access.setdefault('ramps',[]).append([list(p),list(q),level(*p),level(*q),width])
        l=math.dist(p,q)
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        for s in (-1,1):
            def pt(u,h):
                z=shift(p,a,u,s*(width/2-.08))
                return (*z,level(*z)+h)
            edge=LineString([pt(0,0)[:2],pt(l,0)[:2]])
            guard=edge if openings is None else edge.difference(openings)
            for piece in shapely.get_parts(guard):
                if piece.length<.08:continue
                u=edge.project(Point(piece.coords[0]))
                v=edge.project(Point(piece.coords[-1]))
                if balustrade:
                    w.bar(pt(u,1.08),pt(v,1.08),.082,.067,'82888b','metal')
                    count=max(1,math.ceil(piece.length/1.85))
                    pitch=(v-u)/count
                    for j in range(count):
                        w.bar(pt(u+j*pitch+.024,.53),pt(u+(j+1)*pitch-.024,.53),
                              .037,.94,'6c929b','balustrade')
                    for j in range(count+1):
                        r=pt(u+j*(v-u)/count,0)
                        w.pole(r,r[2],r[2]+1.08,.033,'6d7e86','metal',1)
                w.bar(pt(u,-.21),pt(v,-.21),.24,.47,'ebebe5','frame')
    if pillars:
        for q,a in path_points(line,6,.73):
            for s in (-1,1):
                r=shift(q,a,0,s*width*.31)
                if openings is not None and openings.contains(Point(r)):continue
                if level(*r)>.64:w.pole(r,-.06,level(*r)-.27,.16,'c5c1b9')
    return walk

def bench(w,p,a,b=.1,back=True):
    for s in (-1,1):
        q=shift(p,a,s*.84)
        w.box(q,b+.213,.115,.57,.398,'566362',a,'metal')
        if back:w.box(shift(q,a,0,.226),b+.47,.064,.068,.84,'495453',a,'metal',1)
    for j in range(5):
        w.box(shift(p,a,0,(j-2)*.111),b+.436,2.26,.098,.066,'ab7451',a,'timber')
    if back:
        for h in (.68,.832):
            w.box(shift(p,a,0,.23),b+h,2.27,.055,.128,'ac734a',a,'timber')

def bed(w,p,a,l,d,b=.11,high=.39,color='69883c',flowers=False):
    coords=[shift(p,a,s*l/2,t*d/2) for s,t in ((1,1),(-1,1),(-1,-1),(1,-1))]
    w.exclusion.append(Polygon(coords))
    w.box(p,b+high/2,l,d,high,'b9b5a8',a,'stone')
    w.box(p,b+high+.034,l+.12,d+.12,.071,'e6dfd0',a,'stone')
    # The cap is the planting surface. Embedding the roots 17 cm lower
    # buried most of the smaller clumps and the lower half of each flower.
    soil=b+high+.35
    w.box(p,soil-.16,l-.23,d-.23,.32,color,a,'turf')
    w.beds.append((p,a,l,d,soil,color,flowers))

def academy(w):
    from .green import roof,top,precinct
    from .square import DATUM,LOW,SQUARE
    from .teaching_level import raised
    roof(w)
    from .connections import library_links
    library_links(w,top)
    from .west_garden import planted_roof
    planted_roof(w)
    w.use('Academic_walk')
    from .teaching_level import HIGH,BANK,CROSSING,platform
    # Campus footbridges and lecture-room flights.
    from .circulation import APPROACH, NORTH_STEPS, flight
    for way,start,end,b,t,d in APPROACH:
        if way==1202694749 or way is None and start[0]>250:continue
        if way in (1256778266,1204106345,1204106344) or (way is None and start[0]<25):
            b+=DATUM
            t+=DATUM
        if way==1091010373:t+=DATUM
        if way==1255487969:b,t=BANK+.124,CROSSING
        if way==1091010414:b+=BANK
        stairs(w,start,end,b,t,d, floating=way is None and start[0]<25)
        w.exclusion.append(LineString([start,end]).buffer(d*.55))
        axis=math.atan2(end[1]-start[1],end[0]-start[0])
        landing=LineString([end,shift(end,axis,2.08)]).buffer(d*.5,cap_style=2)
        w.slab(landing,t-.28,t,'d3ccc2','paving')
        w.access.setdefault('high',[]).append([outline(landing),t])
    # The second way crosses the walk beside T3. It meets a sheltered
    # landing, with no raised retaining wall across the open gallery.
    span(w,[(1.266,-18.97),(13.103,-26.206)],4.25,lambda x,y:3.675+DATUM)
    with raised(w,DATUM):
        precinct(w)
    platform(w)
    from .excellent_road import street
    street(w)
    from .north import court
    court(w)
    from .east_court import court as east_square
    east_square(w)
    from .village_walks import courts
    courts(w)

def lakeside(w):
    from .square import square
    square(w)
    w.use("Waterfront")
    # Stepped lot with shallow tidal ledges, alternate planted strips and
    # a small timber dock below the glazed reading room.
    from .society_court import paving,quay
    from .teaching_level import BANK,raised
    apron=quay(w)
    with raised(w,BANK):
        paving(w,apron)
    p,a,l,d=(298.62,-43.09),.19,9.16,7.18
    w.box(p,.37,l,d,.46,'a56f50',a,'timber')
    for j in range(round(l/.23)):
        w.box(shift(p,a,j*.23-l*.5),.601,.014,d,.011,'634e44',a,'timber',1)
    w.exclusion.append(Point(p).buffer(d/2))
    from .promenade import promenade
    promenade(w)
    east=(326.935,-133.992)
    stairs(w,(321.55,-125.67),east,.18,4.11,5.25)
    from .connections import landing
    landing(w,east,(326.084,-136.468),5.25,4.11)
    w.use('CC')
    gallery=[(307,-145.3),(316.16,-135.02),(328.296,-136.904),(332.14,-144.62)]
    cut=shapely.union_all([Point(east).buffer(3.441),Point(*gallery[0]).buffer(2.898),
           Point(*gallery[2]).buffer(2.51)])
    span(w,gallery,5.47,lambda x,y:4.11,True,openings=cut)
    for p,q in zip(gallery,gallery[1:]):
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        l=math.dist(p,q)
        n=max(2,round(l/3.724))
        for j in range(n):
            u=l*(j+.5)/n
            for side in (-1,1):
                loc=shift(p,a,u,side*2.358)
                if cut.contains(Point(loc)) or min(u,l-u)<2.046:continue
                w.pole(loc,4.11,8.11,.157,WHITE,'frame')
                w.pole(loc,4.11,4.289,.173,'a59f9b','stone')
                w.pole(loc,7.903,8.161,.231,'d3cfc4','frame')
            w.box(shift(p,a,u),8.064,.219,5.76,.165,'bebdb6',a,'frame')
            w.box(shift(p,a,u),7.955,.093,1.211,.071,'fff1d3',a,'lamp',2)
    roof=LineString(gallery).buffer(2.884,cap_style=2,join_style=2)
    w.slab(roof,8.106,8.34,'eeede8','frame')
    w.slab(roof.buffer(-.193,join_style=2),8.34,8.38,'a49e96','roof')
    w.rim(roof,8.321,8.509,.154,'dcdad6','frame')
    landing(w,(332.14,-144.62),(330.15,-146.88),5.31,4.11)
    from .cultural import theatre_square
    theatre_square(w)
    w.use('Lake_walk')
    for start,end in PIER_STEPS:
        if (start,end)==PIER_STEPS[1]:
            stairs(w,start,end,.715,BANK+.133,4.54,False,'ad7b61')
        else:
            stairs(w,end,start,.15,.72,4.54,False,'ae7757')
    for p,a in [((302,-46),.52),((331,-37),1.11)]:
        bench(w,p,a,.18,False)
    # North-west pond path under the institute and upper residence forecourts.
    w.use('Pond_path')
    p=shape(BASE['waters'][-1]['rings'])
    path=p.buffer(5.5).difference(p.buffer(.57)).difference(w.base)
    w.slab(path,.085,.27,'c8c5b7','paving')
    w.exclusion.append(path)
    for j in range(4):
        ring=p.buffer(1.18+j*1.18).difference(p.buffer(.61+j*1.18)).difference(w.base)
        ring=ring.intersection(Polygon([(-353,1030),(-321,1134),(-252,1122),(-256,1040)]))
        w.slab(ring,.27,.28+j*.064,'e4ddd2','stone')

def grounds(w):
    academy(w)
    lakeside(w)
    from .arts_hill import courtyard
    courtyard(w)
    from .residences import courtyard
    courtyard(w)
