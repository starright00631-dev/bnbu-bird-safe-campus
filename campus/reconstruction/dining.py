"""Two floors of the activity centre, 琢乐汇 and commercial street.

The architect's view across the forecourt constrains the outside corner,
fascia, tables and sunshades. Inside, only passage centrelines, tenant
points and some floor numbers are mapped. Counters and furniture are
indicative, not a surveyed interior or a current directory.
"""
from math import atan2,dist,ceil
import shapely
from shapely.geometry import Polygon,LineString,Point
from .bo_ya_access import (BASE,CROWN,SHOPS,DINING,STREET,NORTH,WEST,RETURN,COURT,
                          CUTS,V26_CUT,passages,path,lane,wall,floor,walks)
from .model import edges,parts,shift
from .facade import Elevation,WHITE
from .land import rail
from .levels import strip,plinth
from .square import surface
from .circulation import add_walls

WOOD='ab774f'
STONE='b7afa2'
TILE='e1d9c9'
SLATE='444746'
TINT='345464'


def rect(f,x,y,a,b):
    return Polygon([f.at(*v) for v in [(x,a),(y,a),(y,b),(x,b)]])


def section(f,x,y,depth=0):
    return Elevation(f.w,f.at(x,depth),f.a,y-x,clip=False)


def panel(f,b,t,d,n,entrance=()):
    """Storefront bays with kick plates, glazing beads and opening lights."""
    pitch=f.l/n
    for i in range(n):
        x=(i+.5)*pitch
        if i in entrance:
            f.glass(x,b+1.374,d,pitch-.068,2.604,4,'36515b',.047,True)
            for s in (-1,1):
                f.box(x+s*.116,b+1.15,d+.092,.038,.612,.073,'c5c7be','metal',1)
            f.box(x,b+.032,d+.217,pitch-.033,.064,.46,'807f79','stone')
            f.box(x,b+2.74,d+.227,pitch+.094,.144,.522,'252f35','metal')
        else:
            h=t-b-.421
            f.glass(x,b+.208+h*.5,d,pitch-.051,h,3,TINT,.051,True)
            f.box(x,b+.105,d+.008,pitch,.21,.172,'64605b','stone')
            f.box(x,t-.117,d+.011,pitch,.229,.142,'4a4847','slate')
        for s in (-1,1):
            f.box(x+s*(pitch/2-.024),b+(t-b)/2,d+.051,.053,t-b,.129,'252d32','metal')
        f.box(x,t-.264,d+.177,pitch-.396,.043,.059,'f4deae','lamp',2)


def grilles(f,b,t,d,count):
    for j in range(count):
        x=(j+.5)*f.l/count
        f.box(x,(b+t)*.5,d,f.l/count-.079,t-b,.079,'343838','screen')
        for s in (-1,1):
            f.box(x+s*f.l/count*.49,(b+t)*.5,d+.076,.059,t-b,.192,STONE,'stone')
    n=max(2,ceil((t-b)/.123))
    for i in range(n):f.band(b+(i+.5)*(t-b)/n,d+.073,.038,.094,'797d77','metal',1)


def seats(w,pt,a,z,col):
    """One square café table with a pair of slatted chairs."""
    w.pole(pt,z+.014,z+.726,.041,'48433d','metal')
    w.pole(pt,z,z+.038,.213,'59534a','metal',1)
    w.box(pt,z+.734,.726,.712,.052,'b68c5d',a,'timber')
    for s in (-1,1):
        w.box(shift(pt,a,s*.677),z+.441,.391,.435,.051,col,a,'timber')
        for k in (-1,1):
            for x in (.523,.834):
                h=.916 if x==.834 else .43
                w.box(shift(pt,a,x*s,k*.18),z+.5*h,.027,.025,h,'343639',a,'metal',1)
        for k in range(4):
            w.box(shift(pt,a,.822*s),z+.624+k*.084,.039,.438,.061,col,a,'timber',1)
    add_walls(w,[(strip(shift(pt,a,-.783),shift(pt,a,.783),.638),z,z+.776)])


def balcony(f,west=False):
    """Burnt orange brow, open seating strip and glazed shop apron below."""
    w=f.w
    n=6 if west else 7
    f.band(6.536,-.15,1.383,.316,WOOD,'brick')
    f.band(7.244,-.121,.123,.328,'bab8ad','frame')
    f.band(5.84,-.233,.133,.5,'745442','metal')
    f.band(3.492,-.106,.646,.269,'ac7551','brick')
    f.band(3.838,-.041,.088,.211,'d5c9b5','stone')
    for j in range(1,ceil(f.l/.637)):
        x=f.l*j/ceil(f.l/.637)
        for z,h in [(6.533,1.343),(3.484,.607)]:
            f.box(x,z,.019,.013,h,.037,'855a3f','stone',1)
    rail(w,f.at(.08,-.135),f.a,f.l-.16,DINING,1.019,True)
    # Keep a broad circulation strip between the chairs and the rear wall.
    for j in range(n):
        x=(j+.5)*f.l/n
        if west and j==0:continue
        seats(w,f.at(x,-.999),f.a,DINING,'78523c' if j%2 else '936447')
        if not west and j in (0,3):seats(w,f.at(x+1.79,-.999),f.a,DINING,'684934')
        f.box(x,CROWN-.164,-2.36,1.747,.078,.154,'ece3c8','frame')
        f.box(x,CROWN-.211,-2.36,1.69,.043,.127,'f3d897','lamp',2)
    g=section(f,1.316,f.l-.328) if west else section(f,.082,f.l-1.46)
    panel(g,STREET,3.14,-1.174,n,(2,4)if west else(1,))
    if west:
        g.sign('师生活动中心',2.876,-1.011,3.201,.426,'efe6ca',g.l*.392,'4d453e')
    # Segmented grey canopy with folded arms and outer drip rail.
    a,b=(1.32,f.l-.67) if west else (1.172,f.l-1.7)
    x=a
    for j in range(ceil((b-a)/1.647)):
        t=min(x+1.647,b)
        f.box((x+t)/2,2.733,-.224,t-x-.019,.071,1.962,'414e5a','metal')
        f.box((x+t)/2,2.773,-.224,t-x-.104,.023,1.868,'536372','glass')
        f.box(x,2.682,-.224,.055,.092,1.981,'303a3b','metal')
        w.bar((*f.at(x,-1.112),3.092),(*f.at(x,.552),2.787),.031,.033,'41413f','metal',1)
        x=t
    f.box((a+b)/2,2.713,.778,b-a,.162,.084,'3e4749','metal')
    for i in range(1,4):
        x=f.l*i/4
        f.box(x,1.757,-1.012,.4,3.28,.549,SLATE,'slate')
        f.box(x,5.427,-3.586,.362,CROWN-DINING,.477,TILE,'stone')


def counter(f,b,name,tone='75503f',count=3):
    w=f.w
    f.band(b+1.56,-.337,3.158,.496,'443932','slate')
    f.band(b+2.812,.281,.817,.916,'725b49','timber')
    f.band(b+2.591,.721,.546,.113,tone,'brick')
    f.sign(name,b+2.592,.811,min(.344*len(name),f.l-.346),.365,'f8ebcf')
    f.band(b+2.279,.673,.047,.096,'ffda97','lamp')
    f.band(b+.473,.41,.929,.653,tone,'brick')
    f.band(b+.953,.42,.074,.737,TILE,'stone')
    f.band(b+1.213,.645,.467,.037,'52727a','balustrade')
    f.band(b+1.461,.593,.051,.223,'b1b5af','metal')
    for i in range(count):
        pitch=f.l/count
        x=pitch*(i+.5)
        f.box(x,b+1.013,.426,pitch*.741,.076,.481,'aaa898','metal',1)
        f.box(x,b+1.054,.427,pitch*.686,.032,.401,'574535','timber',1)
        f.box(x,b+1.936,.035,pitch-.056,.471,.092,'b8b5a0','frame',1)
        for j in range(5):f.box(x,b+1.756+j*.087,.086,pitch*.716,.012,.028,'796b56','metal',1)
    for s in (-1,1):f.box(f.l*(1+s)*.5,b+1.588,.311,.109,3.176,.878,'d1b89a','stone')
    add_walls(w,[(rect(f,0,f.l,-.592,.771),b,CROWN)])


def dining_room(w,f,room):
    """L-shaped gallery and two access aisles to the open tables."""
    # The service island aligns with the string of mapped counters along
    # the north side. Space remains at each end to get to the outside tables.
    island=rect(f,-.463,18.151,-5.039,-8.914)
    wall(w,island,DINING,CROWN,'a98a69','brick')
    for offset,name,width,tone in [
       (0,'黄大厨麻辣烫',4.081,'894c31'),(4.081,'东北人家',4.503,'764e34'),
       (8.584,'阿姨烧腊 · 猪脚',4.342,'913e2a'),(12.926,'三津汤包',4.135,'84673d')]:
        counter(Elevation(w,f.at(18.055-offset,-8.904),f.a-3.14159265,width,clip=False),DINING,name,tone)
    panel(section(f,1.741,17.88),DINING,6.904,-4.943,5,(1,3))
    # Follow the southeast walls. Frontage widths and furniture are illustrative.
    def row(p,q,labels):
        a=atan2(q[1]-p[1],q[0]-p[0])
        pitch=dist(p,q)/len(labels)
        for i,name in enumerate(labels):
            g=Elevation(w,shift(p,a,i*pitch+.052,-.583),a,pitch-.104,clip=False)
            counter(g,DINING,name,('73422f','755443','7a5634','803421')[i%4])
    row((-68.128,84.23),(-61.749,69.55),('味正香 · 自选套餐','海南鸡饭','港式小厨'))
    for u in (1.047,7.587,14.835):
        g=section(f,u,u+4.082,-19.923)
        for j in range(13):
            g.box(.16+j*.304,6.882,.681,.089,.192,6.43,'9d7b58','timber',1)
    # Warm ceiling baffles, flush light strips and columns above the aisles.
    for y in [62.8,68.146,74.271,80.582]:
        for x in [-92.64,-85.77,-76.61,-69.83]:
            if not room.contains(Point(x,y).buffer(1.041)) or island.contains(Point(x,y)):continue
            w.box((x,y),6.884,1.863,.197,.134,'e8e1d2',f.a,'frame')
            w.box((x,y),6.799,1.731,.113,.043,'ffe4b0',f.a,'lamp')
    for x,y in [(-91.391,70.283),(-91.223,76.5),(-82.54,68.447),(-82.11,77.62),(-72.76,77.001)]:
        w.box((x,y),5.424,.488,.542,3.192,'c8b39b',f.a,'stone')
        add_walls(w,[(Point(x,y).buffer(.34),DINING,CROWN)])
    for u in [4.1,6.697,9.389,15.45,18.172]:
        for v in (-12.428,-15.465,-18.283):
            p=f.at(u,v)
            if room.contains(Point(p).buffer(1.11)) and dist(p,(-71.71,62.11))>3:
                seats(w,p,f.a,DINING,'876649')
    # Entry opposite the mapped right turn into the restaurant.
    p=(-72.82,60.202)
    a=-.5108
    front=Elevation(w,shift(p,a,-1.546),a,3.092,clip=False)
    front.band(6.581,0,.561,.481,'61453c','timber')
    front.sign('琢 乐 汇',6.584,.264,1.833,.415,'f6e8cc')
    for s in (-1,1):front.box(1.546+s*1.54,5.117,0,.176,2.619,.489,'594a44','metal')


def commercial(w,space,p):
    """Shops on both sides of the covered walk, with openings at turns."""
    from .fixtures import NODES
    occupied=set()
    # Faces are selected on the inset wall itself. Frames cannot close
    # the openings at either end as they would on the uncut plan.
    for shape in parts(space):
        for q,a,l in edges(shape):
            if l<2.579:continue
            mid=shift(q,a,l*.5)
            if not p.buffer(-.226).contains(Point(mid)) or mid[1]>42.39 or mid[1]<-6:continue
            f=Elevation(w,q,a,l,clip=False)
            n=max(1,round(l/4.072))
            for i in range(n):
                g=section(f,l*i/n+.077,l*(i+1)/n-.068)
                x=g.l/2
                v=g.at(x,-1.36)
                pos,name=min((dist(v,r),s)for s,r in NODES.items() if s not in occupied
                    and -102<r[0]<-55 and -12<r[1]<50 and s!='鑫梦园')
                paint=('894f39','605146','88704a','474d4f','914735')[i%5]
                if pos<4.819:
                    occupied.add(name)
                    counter(g,SHOPS,name,paint)
                else:
                    panel(g,SHOPS,6.281,.075,2,(1,)if i%3==0 else())
                    g.band(6.611,.267,.76,.579,paint,'timber')
                    g.band(6.213,.491,.081,.103,'efce97','lamp',2)
                for s in (-1,1):
                    g.box(x+s*(x-.04),5.188,.166,.124,3.658,.38,'dbd1bd','frame')
    for way in (1551518115,1551518116,1204385169):
        for q,r in zip(path(way),path(way)[1:]):
            a=atan2(r[1]-q[1],r[0]-q[0])
            g=strip(q,r,2.192)
            l=dist(q,r)
            for i in range(ceil(l/3.435)):
                x=l*(i+.5)/ceil(l/3.435)
                loc=shift(q,a,x)
                if not p.buffer(-1.18).contains(Point(loc)) or CUTS.distance(Point(loc))<1.04:continue
                w.box(loc,6.94,1.399,.501,.168,'d4d2c8',a,'frame')
                w.box(loc,6.841,1.287,.399,.044,'fce6b6',a,'lamp')
            for s in (-1,1):
                z=(DINING if way==1551518116 else SHOPS)+.023
                for line in shapely.get_parts(strip(shift(q,a,0,s*.851),shift(r,a,0,s*.851),.119)
                                                .intersection(p).difference(CUTS)):
                    w.slab(line,z-.025,z,'887867','paving')


def clock_portico(w,f):
    # Looking from the clock, the open bays below the garden occupy
    # only the middle length of the wall. A pale solid beam runs across.
    left,right=8.43,40.32
    port=section(f,left,right)
    f.band(6.682,-.112,1.266,.367,'d9d5cb','stone')
    f.band(7.218,-.121,.164,.413,'b3b6af','frame')
    for part in (section(f,0,left),section(f,right,f.l)):
        part.band(4.76,-.072,2.784,.236,'d8d1c3','stone')
        if part.l>10:grilles(section(part,1.128,5.505),4,5.731,.049,4)
    for i in range(5):
        x=left+(right-left)*i/4
        f.box(x,4.938,-.341,.529,3.327,.836,'d3cfc6','stone')
        f.box(x,3.483,-.285,.617,.348,.89,'948f85','stone')
        add_walls(w,[(rect(f,x-.263,x+.263,.072,-.75),SHOPS,6.45)])
        if i<4:
            f.box(x+3.92,6.832,-1.077,1.459,.221,.404,'fbe3ae','lamp',2)
            f.box(x+3.92,6.721,-1.077,1.271,.061,.28,'ece1d5','frame')
    panel(port,SHOPS,6.741,-3.771,10,(2,6,9))
    f.band(3.185,-.118,.446,.506,STONE,'stone')
    f.band(3.419,.019,.131,.081,WHITE,'frame')
    rail(w,port.at(0,-.142),port.a,port.l,SHOPS,1.011,True)
    a=section(f,.161,18.889)
    grilles(a,.282,2.863,.026,12)
    panel(section(f,19,f.l-.176),STREET,2.933,.073,10,(1,8))


def street_faces(w,faces):
    from .gateway import health_office,south_base
    for index,f in enumerate(faces):
        if index==11:health_office(f);continue
        if index in (9,10):south_base(f);continue
        if index==12:f=section(f,5.28,f.l)
        if index in (23,24):balcony(f,index==24);continue
        if index==15:clock_portico(w,f);continue
        if index==17:
            # Avoid both jambs of the high entrance below T29.
            center=LineString([f.start,f.at(f.l)]).intersection(LineString([NORTH.start,NORTH.end]))
            x=dist(f.start,center.coords[0])
            for side in (-1,1):
                f.box(x+side*3.362,3.56,.072,.916,6.982,.565,'5a5957','slate')
                f.box(x+side*3.672,3.572,.41,.126,6.999,.167,'ccc3b2','stone')
            f.box(x,6.719,.095,6.558,1.123,.653,'5a5650','slate')
            f.box(x,6.172,.971,6.804,.12,1.971,'d4d0c4','frame')
            f.sign('T29',6.724,.457,1.528,.638,WHITE,x)
            sections=(section(f,.025,x-3.816),section(f,x+3.816,f.l-.025))
        else:sections=(f,)
        for g in sections:
            if g.l<1.14 or index in (7,9):continue
            g.band(.262,.037,.321,.123,'736e66','stone')
            g.band(3.193,.067,.499,.321,TILE,'stone')
            g.band(6.814,.022,.833,.244,'c9bdae','stone')
            g.band(7.265,.08,.094,.348,WHITE,'frame')
            if index in (1,3,8,13,16,17,18):
                n=max(1,round(g.l/3.557))
                if index==1:
                    # The guide confirms the floor, the map only a point.
                    # Align an indicative fascia here and keep the wall closed.
                    line=section(g,9.681,g.l)
                    panel(line,STREET,2.976,.102,5)
                    from .fixtures import NODES
                    x=LineString([line.start,line.at(line.l)]).project(Point(NODES['鑫梦园']))
                    line.box(x,2.748,.284,4.741,.563,.393,'75604c','timber')
                    line.box(x,2.459,.388,4.675,.023,.121,'ffd59d','lamp',1)
                    line.sign('鑫 梦 园',2.75,.527,1.823,.375,WHITE,x)
                else:panel(g,STREET,2.977,.087,n,(2,n-2))
                if index==1:g=section(g,14.592,g.l)
                panel(g,SHOPS,6.344,.084,max(1,round(g.l/3.691)))
                for i in range(round(g.l/6.78)+1):
                    x=i*g.l/max(1,round(g.l/6.78))
                    g.box(x,3.529,.14,.424,6.871,.468,TILE,'stone')
            elif index in (0,2,12,19,20,21):
                grilles(g,.633,2.751,.078,ceil(g.l/1.88))
                g.band(4.947,.043,3.078,.215,'be9870','brick')
                panel(section(g,g.l*.116,g.l*.874),3.812,6.089,.206,max(1,round(g.l/4.55)))


def podium(w,p):
    outline=next(parts(p.simplify(.15)))
    faces=[Elevation(w,q,a,l,clip=False) for q,a,l in edges(outline)]
    north,west=faces[23:25]
    room=Polygon([(-104.36,64),(-91.92,59.71),(-85.249,57.87),(-69.98,56.444),
            (-61.417,69.38),(-68.265,84.879),(-74.68,87.488),(-96.87,91.398)]).intersection(p)
    gallery=rect(faces[15],8.43,40.32,.043,-3.84)
    covered=passages()
    from .gateway import clinic_corner,clinic_base
    clinic=clinic_corner().intersection(p)
    clinic_base(w,clinic)
    top=p.difference(CUTS).difference(clinic)
    # Two very different apertures. The north passage has a full-height
    # opening. The second V26 stair crosses above the 2F canteen corridor.
    north_entry=NORTH.rectangle(0,24.117,.19)
    recess=shapely.union_all([rect(f,-.42,f.l+.402,.028,-1.246) for f in (north,west)])
    supports=p.difference(north_entry).difference(COURT.rectangle(0,6.776,.218))
    podium_base=supports.difference(recess)
    restaurant=supports.intersection(room)
    wall(w,podium_base,0,SHOPS-.178,'ae9e8e')
    w.slab(restaurant.intersection(recess),.027,.129,'a3a197','paving')
    floor(w,supports.difference(restaurant),SHOPS,'c2b7a2')
    floor(w,restaurant,DINING,'cebea7',depth=.735)
    # A lower apron that runs under the open tables.
    apron=shapely.union_all([rect(f,0,f.l,.994,-1.139) for f in (north,west)])
    plinth(w,apron,STREET,'bcb4a7',low=.064)
    inner=p.difference(covered.union(room).union(gallery).union(clinic))
    wall(w,inner,SHOPS,CROWN,'c4b9a9')
    commercial(w,inner,p)
    dining_room(w,north,room)
    # Preserve the nose of each stair opening including the overhanging soffit.
    floor(w,top,BASE,'b6afa1',depth=BASE-CROWN)
    street_faces(w,faces)
    walks(w,p)
    # Recessed linear lighting follows the arch, clear of both stair runs.
    for s in (-1,1):
        for i in range(3):
            x=4.486+i*2.481
            q=NORTH.point(x,s*2.111)
            w.box(q,6.929,1.546,.182,.144,'e5dcca',NORTH.a,'frame')
            w.box(q,6.843,1.461,.15,.073,'ffdc97',NORTH.a,'lamp')
        for i in range(1,11):
            t=i/11
            w.box(NORTH.point(3.822+t*19.617,s*2.883),.682+t*6.989,.296,.047,.159,
                  'fad18f',NORTH.a,'lamp',2)
    w.exclusion.append(NORTH.rectangle(-2.25,10.83,extra=.684))
