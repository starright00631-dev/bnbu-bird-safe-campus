"""Detail the Learning Resource Centre from roof, stair and waterfront views.

The three facade orientations are distinct. The west-facing braces look
onto the roof garden. The east face looks straight across the water. The
service wall, with small windows, returns on the north side.
"""
from math import cos, sin, pi, atan2, hypot, sqrt
from random import Random
from shapely.geometry import Point,Polygon,LineString
from .model import shift, shade, edges, parts
from .land import outline, rail
from .facade import WHITE, METAL, Elevation

def funnel_lamp(w,p,b):
    w.pole(p,b,b+.278,.073,'565d5d','metal')
    w.pole(p,b,b+2.538,.047,'7a7871','metal')
    w.pole(p,b+2.842,b+2.897,.326,'aaada6','metal')
    for i in range(16):
        def edge(j,h):return *shift(p,j*pi/8,.064+.243*h),b+2.47+.375*h
        w.face([edge(i,0),edge(i+1,0),edge(i+1,1),edge(i,1)],'ffdc95','lamp',1)
        if i%4==0:w.bar(edge(i,0),edge(i,1),.033,.037,'807c72','metal')

def canopy_lights(w,p,t):
    """Exposed tapering steel brackets and soffit lighting along the canopy."""
    for q,a,l in edges(p):
        if not (.55<a<1.13 or 2.34<a<2.65 or 2.66<a<2.94):continue
        f=Elevation(w,q,a,l)
        count=max(2,round(l/3.56))
        for i in range(count+1):
            u=l*i/count
            depth=4.23 if l>30 else 3.09
            mid=f.at(u,-depth*.5+.15)
            w.box(mid,t-.388,.145,depth,.164,'dfdfd6',a,'frame')
            w.bar((*f.at(u,-depth),t-1.011),(*f.at(u,.118),t-.453),.118,.101,'dedfdc','frame')
            w.face([(*f.at(u,-depth),t-.399),(*f.at(u,-depth),t-1.013),(*f.at(u,.12),t-.443)],'dadbd5','frame')
            if i<count:
                w.box(f.at(u+l/count*.5,-2.24),t-.376,.79,.157,.071,'ffedc7',a,'lamp',1)
            f.box(u,t-.145,.028,.017,.334,.043,'888984','metal',1)
        f.band(t-.186,.146,.342,.267,'f7f6f2','frame')

def basin(w,p,b):
    """Glazed lower floor with its white inset return, under the planted edge."""
    # The triangular insert with its timber seat is part of the upper
    # waterfront. Leave the end of this walk clear for the classroom steps.
    # The folded glass elevation and low landing share the lake boundary
    # in library_terrace. Continue the solid return only behind this face.
    inner=p.buffer(-1.07,join_style=2)
    w.slab(inner,-.15,b-.22,'475155','stone')
    for g in parts(inner):
        w.solids.append(['LRC',0,b-.18,outline(g),[]])
    for q,a,l in edges(p):
        if a>2.67:
            side=Elevation(w,shift(q,a,.468,1.17),a,l-.961)
            side.glass(side.l/2,2.659,.019,side.l,4.24,max(1,round(side.l/1.49)),'496c76',.092,True)
            side.band(.352,.191,.543,.58,'aca698','stone')


def canopy_skin(w,p,t):
    """The upper face is weathered grey behind narrow white flashings."""
    inset=p.buffer(-.205,join_style=2)
    w.slab(inset,t-.005,t+.038,'88847d','roof')
    w.rim(p,t-.011,t+.127,.204,'e3e1d9','frame')
    w.rim(inset,t+.038,t+.054,.193,'6d6b66','roof')
    for q,a,l in edges(p):
        if not (.66<a<1.14 and l>35):continue
        f=Elevation(w,q,a,l)
        for u in (16.22,23.065,30.132,37.011):
            f.box(u,t+.084,-1.157,.538,.123,.431,'b8b4ac','metal',1)
            f.box(u,t+.149,-1.157,.317,.033,.216,'565758','metal',1)


def lobby(w,f,b,t):
    """A single return of glass from the stair to the entrance.

    The opaque jambs sit behind the glass. The canopy's left-hand edge
    steps back above the rising flight, so the two can meet at the top.
    Coordinates measured along the braced elevation, starting at the lawn.
    """
    from .circulation import add_walls
    from .court_wings import rect
    from .square import SQUARE
    start,end=10.693,f.l-1.811
    curtain=rect(f,start,end,-1.986,-.044)
    w.slab(curtain,SQUARE-.121,b-.181,'273d41','stone')
    add_walls(w,[(curtain,SQUARE,b-.18)])
    pitch=(end-start)/18
    # At the return, two closely spaced glazed doors flank the metal fin.
    for j in range(18):
        u=start+(j+.5)*pitch
        color=('334956','274553','384f58','2b4952','263d49')[j%5]
        bars=[(8.377,None)] if j in (10,11,13,16,17) else []
        if j in (11,16):bars.append((7.135,None))
        f.glass(u,(SQUARE+b)/2-.149,.005,pitch-.012,b-SQUARE-.314,1,color,.04,transoms=bars)
        f.box(u-pitch*.5,7.764,.062,.066,5.204,.131,'898d8b','metal')
        if j in (10,11,13,16,17):
            f.box(u,8.377,.072,pitch,.078,.103,'24303a','metal')
        if j in (11,16):
            f.box(u,7.135,.09,pitch,.074,.092,'35474b','metal')
    # The white band above the curtain wall follows the steps for part of
    # its length. Keep the floor exposed at the highest riser.
    f.box((start+end)*.5,10.146,.043,end-start,.534,.157,'575c60','metal')
    f.box((start+end)*.5,5.187,.039,end-start,.094,.18,'818685','metal')
    for j in (0,1):
        x=start+pitch*(13.992+2*j)
        width=pitch*1.981
        f.glass(x,6.672,.136,width,3.046,4,'2e484f',.059)
        f.box(x,8.213,.216,width,.201,.202,'7b8182','metal')
        f.box(x,6.814,.219,width-.157,.052,.026,'a9b3b0','frame',1)
        for s in (-1,1):
            f.box(x+s*.138,6.459,.247,.032,.603,.034,'c2c8c3','metal',1)
        f.box(x,8.06,.329,.421,.119,.189,'1c2225','metal',1)
        f.box(x,8.08,.434,.103,.028,.018,'629568','lamp',1)
        f.sign('学习资源中心' if not j else 'LRC',8.215,.334,2.01 if not j else .574,.139,'e7ece2',x)
        f.box(x,5.168,.913,width,.045,1.433,'666862','stone')
    x=start+pitch*17.364
    f.box(x,5.901,.806,.635,1.521,.179,'345350','metal',1)
    f.box(x,5.192,.846,.669,.132,.611,'434a4b','metal',1)
    f.sign('LRC',6.263,.912,.427,.113,WHITE,x)
    # A soffit folds out towards the entrance. Narrow tapered ribs are
    # visible below the fascia, ending clear of the top of the stairs.
    profile=[(17.8,.188,10.532),(22.99,1.354,10.381),(25.441,2.137,9.915),
             (32.41,2.347,9.804),(40.548,2.411,9.93)]
    def corners(u,d,z):
        return (*f.at(u,d),z)
    for (u,d,z),(U,D,Z) in zip(profile,profile[1:]):
        def panel(v,V,delta):
            return [corners(u,v,z+delta),corners(U,V,Z+delta)]
        w.face([*panel(d,D,0),*panel(-2.171,-2.171,0)[::-1]],'eceae0','frame')
        w.face([*panel(-2.171,-2.171,-.262),*panel(d,D,-.262)[::-1]],'e1dfd9','frame')
        w.face([*panel(d,D,-.262),*panel(d,D,0)[::-1]],'f1f0e9','frame')
        w.bar(corners(u,d,z-.183),corners(U,D,Z-.183),.177,.381,'f2f2ea','frame')
        count=max(1,round((U-u)/2.617))
        for i in range(count):
            h=(i+.038)/count
            x=u+(U-u)*h
            if x<22.9:continue
            y=d+(D-d)*h
            v=z+(Z-z)*h
            f.box(x,v-.341,(y+.04)/2,.148,.251,y+.151,'d7d6d0','frame')
            w.bar(corners(x,y,v-.335),corners(x,-.013,v-.661),.154,.156,'d7d6d0','frame')
            w.face([corners(x+.074,y,v-.329),corners(x+.074,.049,v-.371),corners(x+.074,.049,v-.717)],'d7d6d0','frame')
            if x>26:
                f.box(x+.68,v-.287,1.226,.158,.063,.461,'eee4ce','lamp',1)


def sill(w,p,b):
    # Trim the outer lip against the high stair. It turns towards the
    # glass on the first flight instead of running over the upper flight.
    q,a,l=next(row for row in edges(p)if cos(row[1])>.7)
    f=Elevation(w,q,a,l)
    clear=Polygon([f.at(u,d)for u,d in [(-2.01,.174),(16.54,.174),
             (22.93,.746),(25.471,1.16),(26.134,2.3),(-2.01,2.3)]])
    w.slab(p.buffer(.94,join_style=2).difference(clear),b-.22,b+.28,'eeece1','frame')
    for j in range(1,16):
        u=f.l*j/16
        if u>24.611:
            f.box(u,b+.03,.943,.023,.506,.022,'888987','metal',1)
    lobby(w,f,b,23.42)

def wall(w,f,b,t):
    l=f.l
    f.band((b+t)/2,.092,t-b,.227,'deded4','stone')
    for k in range(3):
        z=b+1.822+4.071*k
        f.band(z+.998,.224,.041,.028,'a5a29a','metal',1)
        for i in range(11):
            x=(i+.5)*l/11
            if (i+k)%5==0:continue
            width=2.72 if (i+2*k)%4==2 else 1.32
            f.box(x,z,.233,width+.264,1.228,.213,'c7c7bd','frame')
            f.glass(x,z,.391,width,1.01,2 if width>1.34 else 1,'416575',.056)
    for i in range(1,14):
        f.box(i*l/14,(b+t)*.5,.216,.026,t-b,.018,'b6b3a9','metal',1)

def atrium_roof(w,p,t):
    """Roof tiles, circular light, vents, hatches and the three duct runs."""
    from .landmarks import drum
    q,a,l=next(v for v in edges(p) if cos(v[1])>.76)
    c=p.centroid.coords[0]
    def pt(x,y):return shift(c,a,x,y)
    z=t+.494
    w.slab(p,t+.42,z,'acaba2','roof')
    w.rim(p,z,z+.943,.28,'f2f0e6','frame')
    # Square concrete paving, stained edges and narrower bands by the gutters.
    rng=Random(205)
    for j in range(44):
        y=-19.35+j*.9
        for i in range(44):
            x=-19.35+i*.9
            if x*x+y*y<7.34**2:continue
            fade=1.-.124*abs(x/20)**5-.128*abs(y/20)**4+.05*sin(x*.39+y*.31)
            color=shade('b9b6aa',rng.uniform(.858,1.095)*fade*(.733 if rng.random()<.043 else 1.))
            w.box(pt(x,y),z+.015,.882,.882,.032,color,a,'roof',1)
    # White deep returns at the east and west edges and the clipped north
    # corner are separate members rather than repeated air-conditioner boxes.
    for s in (-1,1):
        w.box(pt(s*19.89,.0),z+1.077,1.88,41.83,.224,'eceae3',a,'frame')
        for y in (-18.61,-13.48,-7.65,-1.27,6.04,12.57,18.64):
            w.box(pt(s*18.718,y),z+.594,3.42,.449,1.184,'eeeae3',a,'frame')
    w.box(pt(-.261,19.429),z+.069,38.91,2.17,.116,'727477',a,'roof')
    for x in (-16,-10,-4,2,8,14):
        w.box(pt(x,19.443),z+.433,.295,2.416,.964,WHITE,a,'frame')
    for i in range(3):
        x=-15.661+i*2.62
        w.box(pt(x,17.86),z+.35,2.315,2.91,.72,'c6c6c2',a,'metal')
        for d in (-.529,.529):
            w.pole(pt(x,17.86+d),z+.719,z+.763,.491,'51585c','screen')
    drum(w,c,8.33,z,z+.761,'e0e1da')
    drum(w,c,8.43,z+.761,z+.869,'c0c4bf','metal')
    # Frosted skylight, far less reflective than the vertical curtain wall.
    drum(w,c,8.257,z+.87,z+.923,'82999d','metal')
    for j in range(-5,6):
        y=1.421*j
        length=2*sqrt(8.256**2-y*y)
        w.box(pt(0,y),z+.969,length,.044,.068,'53696e',a,'metal')
        w.box(pt(y,0),z+.965,.044,length,.058,'53696e',a,'metal')
    w.rim(Point(c).buffer(1.09,quad_segs=18),z+.934,z+.991,.055,'adaba3','metal')
    for line in [[(-16,15),(-13,13),(-6.14,5.6)],[(6.24,5.55),(13.68,12.35),(18.35,12.35)],
                 [(-.11,-8.12),(-.11,-15.17),(-13.75,-15.17),(-17.31,-16.6)]]:
        for u,v in zip(line,line[1:]):
            p0,p1=pt(*u),pt(*v)
            w.bar((*p0,z+.371),(*p1,z+.371),1.123,.497,'a0aaac','metal')
            l=hypot(p1[0]-p0[0],p1[1]-p0[1])
            angle=atan2(p1[1]-p0[1],p1[0]-p0[0])
            n=max(1,round(l/1.479))
            for j in range(n):
                w.box(shift(p0,angle,j*l/n),z+.371,.042,1.168,.532,'81898c',angle,'metal',1)
    for q,a,l in edges(p):
        # Fasteners and the gaps between cladding panels in the white fascia.
        f=Elevation(w,q,a,l)
        for j in range(round(l/2.47)+1):
            f.box(j*l/round(l/2.47),t+.144,1.049,.024,.562,.026,'7f8c8d','metal',1)
