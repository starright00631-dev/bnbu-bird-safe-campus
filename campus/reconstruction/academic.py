"""Lake and courtyard elevations seen in the T4 photo and teaching gallery.

Use the site footprint for the length. Bay widths, split positions, floor
heights and structure underneath the galleries are estimated from the views.
"""
from math import cos, sin
from .facade import WHITE, Elevation
from .model import shift, edges
from .land import rail, outline
from . import lake_wing,lecture_fronts

FAN = ('T4', 'T5', 'T6', 'T7')


def academic_face(f, bottom, top, role):
    key = f.w.key
    if key not in FAN or role != 'main_wing' or top < 20:
        return False
    if 11 < f.l < 15.5:
        if sin(f.a)<0:
            if key=='T4':
                lake_wing.end_wall(f,top)
            else:
                lecture_fronts.west_wall(f,top)
        else:
            lecture_fronts.east_wall(f,top)
        return True
    if key=='T4' and cos(f.a)<-.44 and f.l>19:
        lecture_fronts.galleries(f,rear=True)
        return True
    if f.l < 58 or cos(f.a) < .44 or sin(f.a) < .11:
        return False
    if key=='T4':
        split=lecture_fronts.SPLIT[key]
        stone=Elevation(f.w,f.start,f.a,split)
        lake_wing.base(stone)
        lake_wing.bands(stone,top)
        lecture_fronts.galleries(Elevation(f.w,f.at(split),f.a,f.l-split))
    else:
        lecture_fronts.main_wall(f,top)
    return True


def stepped_links(w, poly, b, t):
    """Floor slabs over the shaded public route between two classroom bars.

    Lower parts share an edge with the longer deck. Joining the outlines
    before placing the rail avoids closing the crossing at either end.
    """
    from shapely.geometry import LineString,Point
    from .circulation import add_walls
    from .model import parts
    from .lecture import FLOORS
    pieces=w.sites[w.key][0]
    next_building=w.sites['T'+str(int(w.key[1])+1)][0]
    opposite=next(r[0] for r in next_building if r[-1]=='main_wing' and r[2]>18)
    own=next(r[0] for r in pieces if r[-1]=='main_wing' and r[2]>18)
    side=next(r[0] for r in pieces if r[-1]=='bridge_link')
    low=w.key=='T7'
    floors=FLOORS[1:4] if low else FLOORS[2:]
    if w.key=='T4':
        from .teaching_level import DELTA
        floors=tuple(z+DELTA for z in FLOORS[1:-1])
    margin=own.buffer(4.685 if w.key=='T4' else 3.158).union(opposite.buffer(3.123))
    for k,z in enumerate(floors):
        secondary=w.key!='T4' and k<=(1 if w.key=='T7' else 2)
        geom=poly.union(side) if secondary else poly
        slab=geom.buffer(.158,join_style=2)
        cap=z==floors[-1]
        w.slab(slab,z-.36,z,'beb8a8' if cap else 'dcd9cf','roof' if cap else 'stone')
        for part in parts(slab):
            if z<floors[-1]:
                w.access.setdefault('high',[]).append([outline(part),z])
            for q,a,l in edges(part):
                if l<1:continue
                edge=LineString([q,shift(q,a,l)])
                guard=edge.difference(margin)
                for span in (guard.geoms if guard.geom_type=='MultiLineString' else [guard]):
                    if span.length<.21:continue
                    f=Elevation(w,span.coords[0],a,span.length)
                    f.band(z-.029,.012,.468,.174,WHITE,'frame')
                    f.band(z-.116,.109,.015,.021,'c6c7bc','metal',1)
                    if z<floors[-1]:
                        rail(w,f.at(0,-.06),a,span.length,z+.163,1.015,True)
                    if k:
                        f.band(z-.398,-1.011,.087,.119,'ffdf93','lamp',2)
        if k:
            # Dark egg-crate soffit behind a two-step white return.
            for origin,a,l in edges(next(parts(poly.simplify(.339)))):
                if l<16:continue
                span=Elevation(w,origin,a,l,clip=False)
                span.band(z-.363,-2.523,.078,5.014,'7b7a70','metal')
                for m in range(17):
                    span.band(z-.428,-.353-.266*m,.111,.065,'cfcdc4','metal',1)
                for m in range(1,round(l/.558)):
                    span.box(m*.558,z-.424,-2.53,.028,.078,4.944,'bdbdb5','metal',1)
                span.band(z-.238,.087,.187,.221,'dfdfdb','frame')
        if k==0:
            for origin,a,length in edges(next(parts(poly.simplify(.328)))):
                if length<15:continue
                for i in range(3):
                    center=shift(origin,a,(i+.5)*length/3,1.372)
                    w.pole(center,.096,z-.305,.231,'d6d4c9','stone')
                    w.pole(center,z-.352,floors[-1]-.303,.234,WHITE,'frame')
                    add_walls(w,[(Point(center).buffer(.233,quad_segs=3),.066,floors[-1])])
                    for deck in floors[:-1]:
                        w.pole(center,deck,deck+.164,.244,'b3b3ad','stone',1)
                        for dx in (-1,1):
                            q=shift(center,a,dx*.259)
                            w.pole(q,deck+.277,deck+2.866,.018,'dadcd2','metal',1)
            for q,a,l in edges(next(parts(side))):
                if w.key=='T4' or l<15 or poly.distance(LineString([q,shift(q,a,l)]))<1.28:continue
                for u in (1.29,l-1.27):
                    w.pole(shift(q,a,u,.673),.068,floors[1]-.33,.219,WHITE,'frame')
    z=floors[-1]
    # The short western extension stops below the main roof. The green
    # canopy and the raised grey fabric finish are visible from the LRC.
    top=1 if w.key in ('T4','T7') else 2
    level=floors[top]
    roof=side.difference(poly.buffer(.18)) if w.key!='T4' else poly.difference(poly)
    w.slab(roof,level,level+.114,'406632' if w.key=='T4' else '8b8170','turf' if w.key=='T4' else 'roof')
    w.rim(roof,level+.019,level+.217,.118,'d4d1c7','frame')
    w.slab(poly.buffer(-.139,join_style=2),z,z+.077,'8f887c','roof')
    w.rim(poly.buffer(.044,join_style=2),z,z+.231,.176,'dad7ce','frame')
    for q,a,l in edges(next(parts(poly.simplify(.31)))):
        if l>17 and cos(a)>0:
            w.box(shift(q,a,4.365,5.46),z+.194,.391,11.02,.332,'cecdc3',a,'frame')
            break
