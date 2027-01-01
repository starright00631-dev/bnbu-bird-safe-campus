"""Site-specific street details and landmarks. Positions from map nodes where available."""
import math
import shapely
from shapely.geometry import Point, Polygon,LineString
from .model import shift, sin, cos, TAU, path_points, shade
from .catalogue import OSM, WAYS
from .facade import WHITE, METAL, Elevation
from .grounds import bed, bench
from .landmarks import drum
from .trees import shrub

NODES={p['name']:tuple(p['xy']) for p in OSM['places']}
BLUE='164891'
GOLD='d69e44'
DARK='26353d'

def sculpture(w):
    from .plaza import zhonghe,flagcourt
    from .teaching_level import raised
    from .square import SQUARE,DATUM
    with raised(w,SQUARE-1.041,.85):
        zhonghe(w,NODES['中和'])
    with raised(w,DATUM,.835):
        flagcourt(w,NODES['旗杆'])
    # Rough sandstone stele on the island. The front is a separate flatter
    # plane to carry the two red characters seen from the boardwalk.
    w.use('Datong')
    from .island import stone
    stone(w,NODES['大同'])
class Landmark:
    """Keep the proportions of a small sculpture when fitting its size."""
    def __init__(self,w,origin,ratio):
        self.w=w
        self.origin=origin
        self.r=ratio

    def pt(self,p):
        return tuple(a+self.r*(b-a) for a,b in zip(self.origin,p))

    def item(self,form,p,z,x,y,h,*args):
        self.w.item(form,self.pt(p),z*self.r,x*self.r,y*self.r,h*self.r,*args)

    def box(self,p,z,x,y,h,*args):
        self.item('box',p,z,x,y,h,*args)

    def pole(self,p,b,t,r,*args):
        self.w.pole(self.pt(p),b*self.r,t*self.r,r*self.r,*args)

    def sign(self,p,z,a,text,width,height,*args):
        self.w.sign(self.pt(p),z*self.r,a,text,width*self.r,height*self.r,*args)

    def face(self,points,*args):
        self.w.face([(*self.pt(p),p[2]*self.r) for p in points],*args)


def fruit(w):
    # Twin lychees commemorate the orchard at the teaching green.
    w.use('Lychee')
    q=NODES['妃子笑']
    w.exclusion.append(Point(q).buffer(4.67))
    drum(w,q,1.22,.01,.336,'575852')
    drum(w,q,1.319,.336,.412,'484e4c')
    form=Landmark(w,q,.469)
    for s in (-1,1):
        center=shift(q,.26,s*.91)
        form.item('cluster',center,1.85,2.18,2.18,2.39,'b94e31',s,'stone')
        for j in range(647):
            z=1-(j+.5)/647*2
            d=math.sqrt(1-z*z)
            angle=j*2.39996
            form.item('rock',shift(center,angle,d*.96),1.85+z*1.08,.137,.148,.185,
                   w.rng.choice(('c45a34','db7943','ae4125','d88c51','b63d25')),angle,'stone',1)
        w.bar((*form.pt(center),1.266),(*form.pt(shift(q,.26,-s*.37)),1.77),.064,.072,'845335','timber')
        form.item('bush',shift(q,.26,s*.44),3.96,.66,.17,1.52,'33754c',s,'foliage',0,s*.51)

def entry(w):
    from .entrance import entrance
    from .teaching_level import raised
    from .south_court import district,plaza_garden
    from .square import DATUM
    district(w)
    with raised(w,DATUM):
        entrance(w,NODES['校名石'])
    plaza_garden(w)


def clock(w):
    # Views across the raised garden place the clock between the teaching
    # green and the bridge. Four identical static faces show the photo time.
    from .west_garden import CLOCK
    from .green import hedge
    from random import Random
    p=CLOCK
    rng=Random(2162)
    w.use('BoYaClock')
    w.exclusion.append(Point(p).buffer(5.26))
    # The tree belt screens the service street. The pale path around
    # the near lawn is built with the teaching terrace.
    lawn=Polygon([(-6.71,47.64),(-5.58,32.481),(-1.98,5.09),(12.02,3.44),
                  (15.19,42.92),(11.16,47.051)])
    w.slab(lawn,.067,.148,'80954b','meadow')
    w.exclusion.append(lawn)
    from .groundcover import border, DEEP, LIME, sward
    # Low continuous foliage on the raised side of the crossing. Let
    # the planting fade out before the rail returns at the tiled bend.
    fringe=LineString([(-5.126,46.206),(-.235,45.64),(6.93,45.36),(10.28,44.218)])
    bed=fringe.buffer(.859).intersection(lawn.buffer(-.312))
    border(w,bed,.148,651,DEEP,.649)
    border(w,bed.intersection(Point(6.944,45.12).buffer(2.204)),.148,654,LIME,.786)
    sward(w,lawn.difference(bed),.148,652,.892)
    for pt,h in [((3.02,45.68),7.15),((4.61,42.838),7.56),((5.51,31.24),8.71),
                 ((7.11,23.41),8.48),((8.36,14.34),6.26),((10.77,3.47),7.03),
                 ((1.246,27.041),8.44),((-3.14,33.159),9.74),((1.22,14.76),6.234),
                 ((-.51,42.22),10.318),((6.91,44.84),9.16),((8.11,31.87),8.086),
                 ((-4.762,45.93),9.274),((10.99,35.88),7.69),((9.576,41.364),8.68)]:
        w.streetProps.append(('tree',pt,.132,h))
        for j in range(3):
            w.bar((*shift(pt,2.094*j,.886),.142),(*pt,2.217),.062,.069,'82684b','timber',1)
    for offset,dy in ((.82,1.42),(-2.24,2.56),(6.34,-1.84),(-3.41,-4.56)):
        shrub(w,shift(p,.04,offset,dy),.513,.16,'859c49','tuft',1.164,1)
    # The clock stands on the near lawn, on the lychee side of the
    # path. Calibrate width from the dial in addition to the height.
    w=Landmark(w,p,.694)
    w.box(p,.274,3.17,3.17,.37,'85847d',0,'stone')
    w.box(p,.552,2.72,2.72,.22,'b7b5a3',0,'stone')
    w.box(p,.684,2.61,2.61,.082,'4c5150',0,'metal')
    for i in range(4):
        a=TAU*i/4
        f=Elevation(w,shift(p,a,-.95,-.96),a,1.9,clip=False)
        f.box(.071,5.39,0,.178,9.73,.166,'202832','metal')
        f.box(.071,.963,0,.317,.61,.25,'252d36','metal')
        for x in (.212,1.684):f.box(x,5.43,0,.044,9.28,.052,DARK,'metal')
        # Openwork iron fans. Four half rosettes ascend each side.
        for j in range(4):
            h=.77+2.28*j
            f.band(h,0,.079,.114,DARK,'metal')
            for ring in (.69,.83):
                for k in range(14):
                    u=math.pi*k/14
                    v=math.pi*(k+1)/14
                    f.brace(.95+ring*cos(u),h+.11+ring*sin(u),
                            .95+ring*cos(v),h+.11+ring*sin(v),-.012,.046,.051,DARK)
            for k in range(7):
                az=math.pi*(k+.5)/7
                f.brace(.95,h+.08,.95+.82*cos(az),h+.12+.82*sin(az),0,.029,.032,DARK)
            for side in (-1,1):
                f.brace(.95+.81*side,h+.093,.95,h+1.44,.024,.042,.052,DARK)
                f.brace(.95,h+.96,.95+.72*side,h+2.24,.024,.039,.042,DARK)
                for k in range(10):
                    u=TAU*k/10
                    v=TAU*(k+1)/10
                    f.brace(.95+.286*side+.19*cos(u),h+1.42+.19*sin(u),
                            .95+.286*side+.19*cos(v),h+1.42+.19*sin(v),.032,.037,.046,DARK)
            f.box(.95,h+1.564,0,.048,1.36,.061,DARK,'metal')
        f.band(11.18,.033,2.21,.17,'243039','metal')
        f.sign('@clock',11.16,.17,1.806,1.806,'e7e2cf')
        # Raised rims, twelve hour marks and separate hands. The hour
        # hand carries an open ring, visible against the cream enamel.
        for k in range(12):
            u=TAU*k/12
            f.brace(.95+.544*sin(u),11.16+.544*cos(u),
                    .95+.871*sin(u),11.16+.871*cos(u),.195,.033,.038,'242729')
        for theta,r,d,width in ((2.069,.793,.259,.051),(2.787,.543,.221,.059)):
            dx,dz=sin(theta),cos(theta)
            f.brace(.95-.195*dx,11.16-.195*dz,.95+dx*(r if d>.24 else .204),
                    11.16+dz*(r if d>.24 else .204),d,width,.034,'161b1f')
            if d<.24:
                cx,cz=.95+dx*.313,11.16+dz*.313
                for j in range(16):
                    u,v=j*TAU/16,(j+1)*TAU/16
                    f.brace(cx+.104*cos(u),cz+.104*sin(u),cx+.104*cos(v),cz+.104*sin(v),
                            d,.018,.031,'181919')
                f.brace(.95+dx*.417,11.16+dz*.417,.95+dx*r,11.16+dz*r,d,.033,.04,'14181b')
        for k in range(48):
            u=k*TAU/48
            v=(k+1)*TAU/48
            f.brace(.95+.912*cos(u),11.16+.912*sin(u),.95+.912*cos(v),11.16+.912*sin(v),
                    .17,.072,.085,'151c24')
        for k in range(32):
            u,v=k*TAU/32,(k+1)*TAU/32
            f.brace(.95+.55*cos(u),11.16+.55*sin(u),.95+.55*cos(v),11.16+.55*sin(v),
                    .193,.032,.031,'191e23')
        w.face([(*shift(p,a,-1.28,-1.28),12.43),(*shift(p,a,1.28,-1.28),12.43),
                (*p,12.85)],'26333d','roof')
    for h in (10.01,12.33):
        w.box(p,h,2.56,2.56,.26,'26333c',0,'metal')
    for j in range(3):
        r=.959-j*.204
        h=12.7+.368*j
        for i in range(5):
            w.pole(p,h+i*.058,h+(i+1)*.058,r*(1-.35*(i/5)**2),DARK,'metal')
    for i in range(9):
        w.pole(p,13.61+i*.155,13.785+i*.155,.314*(1-i/9)**1.66+.023,DARK,'metal')
    w.pole(p,14.96,15.37,.029,DARK,'metal')

def cycle(w,p,a,col):
    dark='3b4342'
    def at(x,h,y=0):return (*shift(p,a,x,y),h)
    def tube(x,h,r,z,d=.037,c=col):
        w.bar(at(x,h),at(r,z),d,d,c,'metal',1)
    for x in [-.53,.53]:
        for k in range(16):
            u=k*TAU/16
            v=(k+1)*TAU/16
            tube(x+.31*cos(u),.43+.31*sin(u),x+.31*cos(v),.43+.31*sin(v),.044,dark)
            if k%2:tube(x,.43,x+.31*cos(u),.43+.31*sin(u),.012,'b9c0bc')
    for x,h,r,z in [(-.53,.43,-.21,.85),(-.53,.43,.02,.38),(-.22,.87,.02,.38),
                    (.02,.38,.32,.93),(-.2,.72,.32,.93),(.53,.43,.29,1.12)]:
        tube(x,h,r,z)
    w.box(shift(p,a,-.24),.91,.25,.16,.069,dark,a,'metal',1)
    w.box(shift(p,a,.28),1.13,.051,.47,.046,dark,a,'metal',1)
    w.box(shift(p,a,.55),.93,.28,.31,.23,dark,a,'screen',1)

def street_lamp(w,p,a,t=6.39,road=False):
    steel='838c8d' if road else '4d5a5e'
    w.pole(p,.01,.34,.192,'90908b','stone',2)
    w.pole(p,.23,t,.083,steel,'metal',2)
    w.pole(p,.14,.87,.132,steel,'metal',1)
    for s in ((1,-1) if road else (1,)):
        tip=shift(p,a,0,s*(2.25 if road else .76))
        w.bar((*p,t-.52),(*tip,t),.103,.11,steel,'metal',2)
        w.box(tip,t,.33,1.04,.143,steel,a,'metal',2)
        w.box(tip,t-.083,.26,.89,.051,'fff2c7',a,'lamp',2)

def fixtures(w):
    entry(w)
    sculpture(w)
    from .teaching_level import raised,RISE
    from .south_court import local_grade
    with raised(w):
        fruit(w)
        clock(w)
    w.use('Cycle_parking')
    for center,a in [((-316,895),.46),((-302,816),-.63),
                     ((-93,90),.74),((119,-172),.83),((30,-109),.71)]:
        for j in range(7):
            p=shift(center,a,.14*(j%3),(j-3)*.78)
            if w.base.distance(Point(p))<2.25:continue
            with raised(w,local_grade(w,p)):
                cycle(w,p,a+(j%2-.5)*.22,'e3992b' if j%3 else '36879c')
            w.exclusion.append(Point(p).buffer(.78))
    # Wayfinding, public seating and rest points. Wordmarks are rendered
    # as text on the original modelled sign plates, never from a photo.
    w.use('Signs')
    for pt,a,title in [((126.1,-175.12),-.76,'厚德楼  T1'),((145.2,-123.9),-.76,'学习资源中心  LRC'),
                       ((246,-160),-.82,'文化创意群落  CC'),
                       ((76.3,15.8),-.74,'教学楼  T7'),((241,78.8),-.35,'大同邨  V15–22'),
                       ((-125,85),1.18,'会贤邨  V23–29'),
                       ((-369,785),.11,'宿舍  D1–D6'),((-211,737),1.02,'体育公园  SPORTS PARK'),
                       ((-319,1024),-.5,'高等研究院   IAS'),((77,-218),-.74,'体育馆   SPORTS COMPLEX')]:
        if w.base.distance(Point(pt))<.52:continue
        z=RISE if w.teaching.contains(Point(pt)) else local_grade(w,pt)
        w.pole(pt,.07+z,2.67+z,.069,'596965','metal',2)
        for h,label,length in [(2.46,title,2.45),(2.03,'北师香港浸会大学    BNBU',2.07)]:
            w.box(pt,h+z,length,.125,.37,'224880',a,'surface',2)
            w.sign(shift(pt,a,0,-.072),h+z,a,label,length-.13,.234,WHITE)
        w.exclusion.append(Point(pt).buffer(1.42))
    for k,(q,a) in enumerate([((244.8,-44.4),.71),((77,-214),.81),
                              ((205,-146),-1.03),((290,6),.2),((-407,867),1.51),((-380,900),2.04),
                              ((-341,822),.19),((-254,1021),.4),((70,142),1.3),
                              ((14,-6),.42),((177,-167),-.76),((320,-113),2.64)]):
        if w.base.distance(Point(q))<1.4:continue
        z=local_grade(w,q)
        bench(w,q,a,z+.12)
        w.exclusion.append(Point(q).buffer(1.72))
        pt=shift(q,a,2.4)
        for i in (-1,1):
            w.box(shift(pt,a,i*.238),z+.62,.428,.49,1.03,'566863',a,'metal',2)
            w.box(shift(pt,a,i*.238,-.26),z+.951,.354,.051,.198,'212d2f',a,'screen',2)
            w.box(shift(pt,a,i*.238,-.26),z+.61,.304,.051,.26,'357993' if i<0 else '637944',a,'surface',2)
        w.box(pt,z+1.19,1.11,.63,.12,'4a5457',a,'metal',2)
    for line,a,l,d in [((45,16),.78,10.4,1.52),((147.35,-171.87),-.747,7.76,1.377),
                       ((-336,912),1.03,8.85,1.77),((75.48,-13.2),-.61,6.77,1.67)]:
        bed(w,line,a,l,d,local_grade(w,line)+.113,.31,'669043',True)
    # Cream-striped upright leaves and orange flower spikes in Campus
    # View. The position within the Hub forecourt is approximate.
    hub_bed=(-353.45,842.84)
    bed(w,hub_bed,.16,6.27,1.86,local_grade(w,hub_bed)+.113,.31,'465723','canna')
    # Avoid lamps on intersections and under existing paths or shelters.
    avoid=shapely.union_all([w.lakes,w.roads,w.base.buffer(1.5),w.courts,w.canopy,w.villas,Point(224,-142).buffer(10.5),
                             *w.exclusion])
    shapely.prepare(avoid)
    points=set()
    for lines,road in ((w.streets,True),(w.walks,False)):
        for i,line,d in lines:
            if line.length<16 or line.length>5000:continue
            for p,a in path_points(line,34.13 if road else 27.34,5.6):
                pos=shift(p,a,0,-d/2-.73)
                x,y=pos
                if not (-539<x<431 and -346<y<1687):continue
                if shapely.contains_xy(avoid,x,y) or (round(x/10),round(y/10)) in points:continue
                points.add((round(x/10),round(y/10)))
                w.use(f'Lighting_{math.floor(x/231)}_{math.floor(y/231)}')
                street_lamp(w,pos,a,7.41 if road else 4.22,road)
                w.exclusion.append(Point(pos).buffer(.69))
    for pos,angle in [((16,-47),-1.23),((-179,13),.85),((68.851,-86.622),-.1),
                      ((313,-131),.58),((-230,932),.91),((-357,752),.13)]:
        street_lamp(w,pos,angle)
