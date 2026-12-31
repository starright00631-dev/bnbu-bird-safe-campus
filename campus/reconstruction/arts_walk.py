"""Woodland walk from the V16 corner to the Arts Hill forecourt.

The wide views of the south campus show the ochre wall along V16, a
pale strip below the fence, the small shelter at the corner and low
planting over a grass bank. The tour shows the pale apron on either
side of the pool. Use OSM 664082919 continuously around the bend.
The grade, path width and hidden turn beside the studio are inferred.
"""
from math import atan2,cos,dist,pi,sin
from random import Random
import shapely
from shapely.geometry import LineString, Point, Polygon
from .arts_hill import DECK
from .catalogue import WAYS,way
from .model import parts,path_points,shift,shade
from .circulation import add_walls
from .house_levels import UPPER
from .levels import Profile,strip,slope_rail
from .facade import Elevation
from .land import outline
from .trees import tree,shrub
from .stonework import flags

ROAD=WAYS[664082919]['xy']
# Fit the paving to the existing levels at both ends, including the
# mapped steps up to the studio. Intermediate stations are approximate.
PROFILE=Profile([(275.,UPPER),(324.62,UPPER),(329.42,9.107),
                 (338.2,6.886),(349.98,3.438),(355.411,2.42),
                 (360.074,DECK),(388.,DECK)])


def centreline():
    # Round each corner close to its mapped node. Preserve a short tangent
    # on each side to keep the line inside the visible planted borders.
    points=ROAD[22:35][::-1]
    path=[points[0]]
    for p,r,q in zip(points,points[1:],points[2:]):
        offset=min(2.72,dist(p,r)*.366,dist(r,q)*.366)
        a=shift(r,atan2(p[1]-r[1],p[0]-r[0]),offset)
        b=shift(r,atan2(q[1]-r[1],q[0]-r[0]),offset)
        for i in range(7):
            t=i/6
            path.append(tuple((1-t)**2*A+2*(1-t)*t*R+t*t*B for A,R,B in zip(a,r,b)))
    path.append(points[-1])
    return LineString(path)


def plaza(w,studio,road):
    """Pale paving, a darker lane and a brick line below the eaves."""
    from .square import surface
    from .grounds import bench
    p=way(1378319853)
    body=Polygon([(335.203,55.214),(342.37,43.56),(345.621,39.8),
        (358.42,38.42),(388.,99.02),(380.07,108.966),(365.992,113.64),
        (355.746,111.181),(345.297,85.519),(343.305,80.381)])
    body=body.difference(studio.buffer(-.031)).difference(p)
    w.slab(body,.051,DECK-.059,'b7ac99','stone')
    w.slab(body,DECK-.061,DECK-.012,'a5a39b','surface')
    surface(w,body,DECK)
    w.exclusion.append(body.buffer(.326))
    curb=LineString([(348.26,44.69),(373.37,105.85)])
    margin=curb.buffer(2.042,cap_style=2).intersection(body)
    track=road.buffer(2.627,cap_style=2).intersection(body)
    forecourt=body.difference(track).difference(margin)
    axis=atan2(61.16,25.11)
    flags(w,forecourt,DECK+.002,(345.299,85.499),axis,.619,.431,seed=319,joint=.006,
          palette=lambda i,j: 'd8d0bc' if j%11 else 'ccbfad')
    w.slab(track,DECK-.037,DECK+.008,'98968f','paving')
    w.slab(margin,DECK-.023,DECK+.019,'9b6655','paving')
    w.slab(body.intersection(p.buffer(.228,join_style=2)),DECK+.009,DECK+.034,'dcd9cd','surface')
    # Low stone seats, square tree grates and newly planted trees, clear
    # of the continuous walk beside the Guqin hall.
    for q in ((337.347,59.481),(341.71,68.757),(350.06,89.573),(356.409,102.021)):
        pit=Point(q).buffer(.796,quad_segs=7)
        w.slab(pit,DECK,DECK+.047,'89a355','meadow')
        w.rim(pit,DECK+.027,DECK+.092,.103,'79766b','stone')
        tree(w,q,4.928,DECK+.074,'slim','Arts_grove')
        w.use('Arts_walk')
        for angle in (0,2*pi/3,4*pi/3):
            w.bar((*shift(q,angle,.698),DECK+.067),(*q,DECK+1.947),.048,.052,'817050','timber')
    for q in ((343.102,73.613),(354.673,98.306)):
        bench(w,q,axis,DECK+.046)
    # Two long seats follow the pool arms.
    for center in ((341.726,76.222),(348.39,92.123)):
        w.box(center,DECK+.155,4.398,.714,.287,'aaa696',axis,'stone')
        for i in range(7):
            w.box(shift(center,axis,0,.081*(i-3)),DECK+.338,4.368,.077,.111,'b1785d',axis,'timber')
    return body


def path(w,road,apron):
    line=LineString(ROAD[27:35][::-1])
    limit=Polygon([(301,139),(300,105),(357.514,100.613),(364.891,107.301),
       (372.179,107.386),(380.,135.),(317.,149.)])
    # Carry pale paving past the last vertex of the previous embankment,
    # all the way onto the apron. No isolated pad at the foot of the slope.
    stone=road.buffer(1.964,cap_style=2).intersection(limit)
    corner=Point(*ROAD[32]).buffer(3.034)
    stone=stone.union(corner)
    PROFILE.cover(w,stone,'cac7bc','paving',offset=.099,depth=.168,solid=False)
    # A low coping, white guide edge and occasional cross joints.
    for side in (-1,1):
        edge=road.offset_curve(1.813*side).intersection(limit)
        for r in shapely.get_parts(shapely.segmentize(edge,.862)):
            if r.geom_type!='LineString':continue
            for p,q in zip(r.coords,list(r.coords)[1:]):
                if dist(p,q)<.006:continue
                w.bar((*p,PROFILE.z(p[0])+.105),(*q,PROFILE.z(q[0])+.105),
                      .137,.069,'e5e1d6','surface')
    for i,(p,a) in enumerate(path_points(line,.704,.372)):
        pos=road.interpolate(road.project(Point(p))).coords[0]
        d=road.project(Point(pos))
        r=road.interpolate(d+.091).coords[0]
        t=atan2(r[1]-pos[1],r[0]-pos[0])
        l=shift(pos,t,0,-1.752)
        h=shift(pos,t,0,1.752)
        w.bar((*l,PROFILE.z(l[0])+.102),(*h,PROFILE.z(h[0])+.102),.014,.014,'aaa598','paving',1)
    return stone


def bank(w,road,stone,apron):
    """Let the slope die into the grass and rise into the wooded edge."""
    rng=Random(7615)
    # The wooded edge follows the outside of the bend. It meets the
    # ochre wall at one end, and disappears under the trees at the other.
    crest=LineString([(301.4,139.42),(312.12,130.238),(324.83,122.824),
         (336.328,128.846),(352.614,122.45),(368.661,116.781),(377.228,110.029)])
    # Start within the V16 footprint and finish below the foot of the
    # bank. Ending this polygon diagonally beside the path used to expose
    # a white triangular side wall between the lawn and the upper path.
    rim=Polygon([(301.57,127.743),(312.04,99.1),(321.6,98.07),
                 (342.12,98.24),(366.,93.56),(379.785,102.03),*list(crest.coords)[::-1]])
    rim=rim.difference(w.v16_court).difference(apron)
    outer=Polygon([*crest.coords,(402.17,152.),(327.,168.15),(298.,155.68)])
    outer=outer.difference(w.v16_court)
    def surface(x,y):
        h=PROFILE.z(x)
        d=road.distance(Point(x,y))
        # Narrow grass shoulder beside the pavement. The planting strip
        # expands lower down where the aerial shows the change of angle.
        t=max(0.,min(1.,(d-2.019)/10.566))
        if y>road.interpolate(road.project(Point(x,y))).y:return h-.021+min(.73,t*.722)
        # Roll the grass down gently at both ends of the transition.
        t=t*t*(3.-2.*t)
        return h+(DECK-h)*t-.017
    # Follow the rounded slope between the top and toe, instead of a
    # single chord. Reuse each triangle for the view and the walker.
    soil=rim.difference(stone.buffer(-.219))
    w.exclusion.append(rim.buffer(.078))
    for y in range(93,141,2):
        band=soil.intersection(shapely.box(298.,y,381.,y+2))
        for poly in parts(shapely.segmentize(band,2.)):
            for g in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
                if g.area<.002:continue
                tri=shapely.orient_polygons(g)
                vertices=[(*v,surface(*v)) for v in tri.exterior.coords[:3]]
                w.face(vertices,'779052','meadow')
                register_bank(w,tri,vertices,stone)
    bank_details(w,road,stone,rim,crest,outer,surface,rng)


def register_bank(w,g,vertices,stone):
    """Use the same sloped surface where there is no paved path."""
    (px,py,z),(qx,qy,z1),(rx,ry,z2)=vertices
    x,y=qx-px,qy-py
    u,v=rx-px,ry-py
    a=((z1-z)*v-(z2-z)*y)/(x*v-y*u)
    b=(x*(z2-z)-u*(z1-z))/(x*v-y*u)
    for s in parts(g.difference(stone)):
        if s.area>.002:
            w.access.setdefault('inclines',[]).append([outline(s),a,b,z-a*px-b*py])


def bank_details(w,road,stone,rim,crest,outer,surface,rng):
    w.exclusion.append(outer)
    # Grey retaining panels with the blue-green perimeter fence above.
    for start,end in zip(crest.coords,list(crest.coords)[1:]):
        ang=atan2(end[1]-start[1],end[0]-start[0])
        n=max(2,round(dist(start,end)/1.623))
        for i in range(n):
            p=shift(start,ang,i*dist(start,end)/n)
            q=shift(start,ang,(i+1)*dist(start,end)/n)
            z=surface(*p);h=surface(*q)
            w.face([(*p,.087),(*q,.087),(*q,h+1.261),(*p,z+1.261)],shade('9b9a90',rng.uniform(.943,1.078)),'stone')
            w.bar((*p,z+1.242),(*q,h+1.242),.336,.124,'b0ae9d','stone')
            w.bar((*p,z+2.138),(*q,h+2.138),.061,1.617,'37565a','screen')
            w.bar((*p,z+2.984),(*q,h+2.984),.092,.089,'355559','metal')
            w.pole(p,z+1.253,z+3.04,.056,'314856','metal')
    add_walls(w,[(crest.buffer(.16),.153,UPPER+3.246)])
    # Keep this woodland independent of changes to the roof garden. The
    # low branches appear at walking height where the path climbs the bank.
    foliage=Random(16832)
    # Plant up to the fence. Keep trunks and shrubs away from the road.
    for p,a in path_points(crest,2.729,.25):
        for k in (1.7,5.9,12.5,18.6):
            q=shift(p,a,rng.uniform(-1.68,1.68),k+rng.uniform(-.878,1.098))
            gap=road.distance(Point(q))
            if not outer.contains(Point(q)) or gap<4.229:continue
            tree(w,q,PROFILE.z(q[0])+rng.uniform(6.786,13.39),.095,'broad','Arts_grove',
                 rng=foliage,max_radius=gap-2.06)
    for side in (-1,1):
        line=LineString(ROAD[28:33][::-1]).offset_curve(3.238*side)
        for p,a in path_points(line,.438,.428):
            q=shift(p,a,.136,rng.uniform(-.367,.269))
            if stone.distance(Point(q))<.633 or not rim.contains(Point(q)):continue
            shrub(w,q,rng.uniform(.683,1.328),surface(*q)-.14,
                  rng.choice(('40592e','57743a','47673c','688238')),width=1.613,lod=0,rng=foliage)
    # The angled edge under the woodland walk reads as continuous low
    # planting in the aerial, merging into the side lawn.
    for off in (4.18,5.27,6.224):
        for q,a in path_points(road.offset_curve(-off),.693,.215):
            if q[0]<320 or q[0]>354 or not rim.contains(Point(q)) or road.distance(Point(q))<3.51:continue
            pos=shift(q,a,0,rng.uniform(-.361,.274))
            shrub(w,pos,rng.uniform(.516,1.015),surface(*pos)-.17,rng.choice(('475f30','5a713a','6d8243','657b37')),width=1.281,lod=0,rng=foliage)
    # The lower hillside continues behind the studio and archery pitch.
    # Keep the verge clear of the covered passage.
    woodland=Polygon([(376.399,110.17),(389.438,102.361),(403.802,81.92),
        (399.461,65.978),(423.321,49.515),(422.28,125.167),(384.132,126.214)])
    for _ in range(113):
        q=rng.uniform(377,423),rng.uniform(50,126)
        if woodland.contains(Point(q)) and not w.base.intersects(Point(q)):
            tree(w,q,rng.uniform(7.73,16.45),.095,'broad','Arts_grove',rng=foliage)
    for p in ((324.359,118.42),(335.919,124.617),(348.285,119.928),(358.609,115.291)):
        b=surface(*p)
        w.pole(p,b-.276,b+3.894,.052,'b5b4aa','metal')
        w.pole(p,b+3.622,b+3.838,.188,'ffebbd','lamp')


def residence(w):
    """Paving, ochre wall and planting along the long face of V16."""
    from .residence_fronts import front
    from .court_wings import rect
    f=front(w,w.sites['V16'][2])
    q,r=f.at(68.84,-9.969),f.at(68.84,-66.048)
    edge=Elevation(w,q,atan2(r[1]-q[1],r[0]-q[0]),dist(q,r),clip=False)
    # The stair landing and the pale walk behind the residence meet on
    # the same level. Let the rear curve trim the end of the paving.
    side=rect(f,59.768,64.46,-73.37,.462).intersection(w.v16_court)
    side=side.difference(centreline().buffer(1.914))
    w.slab(side,UPPER+.057,UPPER+.102,'c6ab93','paving')
    flags(w,side,UPPER+.113,q,edge.a,.52,.36,seed=180,joint=.008,
          palette=lambda i,j: ('c9b5a2','c5ac98','c8b09d','cfb5a3')[(3*i+j)%4])
    for p in (59.877,64.284):
        w.slab(rect(f,p-.089,p+.089,-73.37,-2.107).intersection(side),UPPER+.109,UPPER+.128,'d0c4a9','paving')
    top=UPPER-.125
    # Return the ochre wall into the grass behind the last hedge.
    edge.band((DECK+top)*.5,.005,top-DECK+.349,.416,'ae764e','brick')
    edge.band(top,.014,.194,.532,'c4976f','stone')
    edge.band(DECK+.204,.148,.393,.282,'776152','stone')
    for i in range(18):
        edge.box(1.374+i*3.145,5.722,.223,.028,7.521,.072,'996a4e','metal',1)
    slope_rail(w,q,r,UPPER,UPPER,False,True,'616667')
    rng=Random(163)
    for i in range(120):
        p=edge.at((i+.31)*edge.l/120,-.621)
        shrub(w,p,rng.uniform(.578,1.09),UPPER+.049,rng.choice(('466a36','4b682f','577541')),width=1.362,lod=0)
    for u in (7.85,26.87,42.54,53.18):
        tree(w,edge.at(u,-2.183),rng.uniform(3.157,4.253),UPPER+.103,'slim','Arts_grove')


def grounds(w,pad):
    """Build a single continuous surface on the lawn side of Arts Hill."""
    from .square import surface
    w.use('Arts_walk')
    route=centreline()
    apron=plaza(w,pad,route)
    lawn=way(1283537398)
    bank_side=Polygon([(307.84,57.291),(322.05,112.451),(329.4,116.843),(335.33,117.261),
                       (329.06,55.641),(313.041,56.624)])
    lawn=lawn.union(bank_side).difference(apron).difference(w.v16_court).difference(w.lakes)
    w.slab(lawn,.052,DECK-.022,'798749','meadow')
    from .groundcover import sward, border, DEEP
    # The 360° view leaves most of the grass open. The irregular dark
    # edge lies below the long V16 boundary and continues to the bank.
    clear=lawn.intersection(shapely.box(307,50,363,97.7)).difference(route.buffer(2.3))
    sward(w,clear,DECK-.022,407,1.85)
    foot=clear.intersection(w.v16_court.buffer(1.239))
    border(w,foot,DECK-.022,409,DEEP,.472)
    surface(w,lawn,DECK-.022)
    w.exclusion.append(lawn)
    stone=path(w,route,apron)
    bank(w,route,stone,apron)
    w.use('V16_east')
    residence(w)
