"""The two low wings on either side of the library roof walk.

The view from the lake fixes the split between reading-room glass and
the dark tile. The overhead view fixes the bends of the white edging,
the interruptions in the hedge and the position of the short service door.
Tile colours and individual widths are estimates.
"""
from math import atan2, ceil, dist
from random import Random

import shapely
from shapely.geometry import LineString, Polygon, Point
from .catalogue import WAYS
from .circulation import add_walls
from .facade import WHITE, Elevation
from .land import rail
from .model import edges, parts, shift, shade, path_points
from .square import at, uv, panel, surface, SQUARE, pad, shape, guard
from .library_terrace import TOP, MIDDLE, planted
from .trees import shrub


def slate(f,start,end,low,top,d=.058,seed=0):
    """Stack-bond dark porcelain slips. Large sheets have a different
    distribution of short silver courses in each vertical column."""
    if top-low<.06 or end-start<.06:return
    f.box((start+end)/2,(top+low)/2,d-.091,end-start,top-low,.182,'36363b','slate')
    n=max(1,round((end-start)/.372))
    step=(end-start)/n
    rng=Random(1297+seed)
    colors=('2a2b31','444448','2f3138','3a3940','515156','39383d','28292e','35353b','5c5d63','64666c')
    # Use the dark wall itself for recesses. Selected courses stand
    # several millimetres proud of it, especially the glazed light slips.
    for j in range(n):
        a=start+(j+.5)*step
        value=rng.uniform(.877,1.052)
        count=round((top-low)/.0689)
        pitch=(top-low)/max(1,count)
        for k in range(count):
            if rng.random()>.673:continue
            h=low+(k+.5)*pitch
            color=shade(rng.choice(colors),value)
            f.box(a,h,d+.003,step-.007,pitch-.006,.012,color,'metal',1)
        f.box(a-step/2,(low+top)*.5,d+.003,.007,top-low,.007,'69696a','metal',1)


def low_door(f,x,z,h,w,finish):
    f.box(x,z+h/2,.118,w+.106,h+.054,.127,'282e34','metal')
    f.box(x,z+h/2,.19,w-.019,h,.078,finish,'metal')
    f.box(x+w*.307,z+h*.473,.247,.146,.039,.056,'acafa7','metal',1)
    for k in (0,1):
        f.box(x-w*.498,z+(k*.721+.134)*h,.241,.037,.092,.032,'919090','metal',1)


def east_front(w,f,t):
    # Eleven clear bays and a short, opaque corner. The intermediate
    # horizontal rails stop at the brickwork, as in the twilight view.
    split=14.268
    z=SQUARE
    f.box(split*.5,(z+t)*.5,.038,split,t-z,.242,'365460','metal')
    width=split/11
    for i in range(11):
        x=(i+.5)*width
        f.glass(x,(z+t)*.5-.079,.201,width-.006,t-z-.161,1,'457482',.056)
        if i in (0,1,2,3,7,9):
            f.box(x,8.03,.274,width,.066,.137,'36484f','metal')
        if i in (3,8,9,10):
            f.box(x,6.151,.284,width,.087,.041,'36484f','metal')
        if i in (6,7,8,9):
            f.box(x,8.838,.268,width-.057,2.529,.038,'8c999a','metal',1)
            for j in range(19):
                f.box(x,7.66+j*.129,.293,width-.069,.019,.027,'586f73','metal',1)
    # Two separate service doors in the return. Low recessed jambs.
    slate(f,split,f.l,z,t-.064,.135,31)
    for j,x in enumerate((17.652,20.504)):
        f.box(x,6.504,.218,1.271,2.714,.13,'171a24','metal')
        f.glass(x,6.514,.297,1.172,2.621,2,'262c37' if j==0 else '677675',.071)
        for s in (-1,1):
            f.box(x+s*.083,6.395,.404,.029,.54,.036,'acb1af','metal',1)
        f.box(x+1.046,6.541,.219,.151,.253,.102,'838989','metal')
        f.box(x+1.046,6.601,.278,.045,.037,.022,'83b895','lamp',1)
    f.band(z+.042,.119,.076,.476,'89887d','metal')
    f.band(t-.164,.393,.289,1.246,'edeee6','frame')
    # The entrance end has a deeper grass-topped cantilever that turns
    # back along the road. Narrow shoes hold the guard on the return.
    f.box(4.318,t+.178,.231,16.13,.517,4.065,'eeede9','frame')
    f.box(4.314,t+.455,.227,16.02,.118,3.987,'375729','turf')
    f.box(4.316,t-.132,1.329,16.138,.112,.264,'888c87','metal')
    for j in range(5):
        f.box(.196+j*2.79,t-.267,.977,.15,.563,2.54,'e4e3dd','frame')
    for j in range(3):
        x=j*2.085+4.071
        f.box(x,t-.113,.718,.615,.067,.156,'e0d9a2','lamp',1)
    f.box(split*.5,3.1,.042,split,3.671,.116,'364148','slate')
    for j in range(5):
        f.glass(.988+j*2.848,3.249,.119,1.575,1.106,1,'3d5b69',.052)


def seat_side(w,f,t):
    # Visible left of the broad banks. The stone at the service door
    # steps up once from the first seat on the higher bank.
    for i,(start,end,h) in enumerate([
            (0,6.383,SQUARE),(6.383,13.261,5.628),(13.261,16.374,7.944),
            (16.374,19.279,8.477),(19.279,22.039,9.592),(22.039,25.814,10.028)]):
        slate(f,start,end,h,t+.031,.096,68+i)
    low_door(f,1.153,SQUARE,2.591,1.148,'304049')
    low_door(f,17.014,8.811,1.632,.918,'d9d8d0')
    f.box(17.014,8.665,.363,1.152,.29,.544,'bebdb5','stone')
    f.box(17.014,8.799,.425,1.184,.071,.651,'dedccc','stone')
    f.box(18.814,10.049,.126,.971,.416,.114,'ebe9e2','frame')
    for k in range(6):
        f.box(18.814,9.917+.056*k,.193,.925,.019,.027,'b5b7b3','metal',1)
    f.box(6.498,4.637,.064,12.997,.526,.148,'757575','metal')
    f.box(6.518,10.094,.117,12.996,.032,.069,'36383f','metal')
    f.box(3.392,9.278,.386,.221,.125,.383,'e5e4db','frame')
    f.box(3.392,9.254,.584,.212,.119,.051,'6e7371','metal')
    f.box(3.392,9.242,.618,.154,.081,.032,'171a1a','metal',1)
    f.box(12.89,t-.064,.226,25.816,.254,.593,'e4e2de','frame')
    for j in range(12):
        x=25.746+(j+.5)*1.226
        f.glass(x,9.286,.123,1.222,2.416,1,'394e59',.081)
        f.box(x,9.978,.228,1.223,.056,.102,'303f47','metal')
    # The upper edge makes a short inset at the end of the hedge.
    for a,b,d in ((-.043,20.845,.468),(20.845,24.526,.277),(24.526,38.72,.185)):
        f.box((a+b)*.5,t+.051,d*.5,b-a,.328,d+.13,'ebeae4','frame')


def frontage(w,f,t,west):
    # The outer walkway faces T1 on the east wing and T5 on the west.
    # The short return below the grass is a full curtain wall.
    if f.l<2:return
    z=SQUARE
    for low,high in ((.935,z),(z,t)):
        n=round(f.l/1.683)
        bars=(high-1.536,low+.7) if low<1 else (high-1.412,)
        f.glass(f.l*.5,(low+high)*.5,.058,f.l,high-low-.082,n,'416273',.065,
                transoms=tuple((h,None) for h in bars))
        for h in bars:
            f.band(h,.139,.063,.124,'2e4650','metal')
        f.band(high-.158,.269,.323,.808,'edeae1','frame')
    # Square pillars occur only behind the projecting wing at the
    # service road. No row of large piers across the lakeside glass.
    if not west and f.l>40:
        for i in range(9):
            x=3.126+i*7.539
            f.box(x,z*.5,.12,.482,z,.511,'b7b4ac','stone')
        f.door(14.722,SQUARE,.21,3.204)
        f.glass(38.186,6.664,.254,2.487,3.021,4,'2b4956',.071,True)
        f.box(38.186,8.284,.384,2.638,.256,.395,'caced1','frame')


def edge(w,pts,z,h=.327,deep=.349,glass=True):
    route=LineString([at(*p) for p in pts])
    lip=route.buffer(deep*.5,cap_style=2,join_style=2)
    w.slab(lip,z-.057,z+h,WHITE,'frame')
    for p,q in zip(route.coords,list(route.coords)[1:]):
        if glass:rail(w,p,atan2(q[1]-p[1],q[0]-p[0]),dist(p,q),z+h,1.032,True)


def east_roof(w,p,z):
    # Continuous hedge cut back at two angular openings in the parapet.
    # These white returns had been mistaken for a row of blue skylights.
    for ring in [
       [(-32.031,-5.378),(-33.637,-27.461),(-39.38,-27.13),(-37.609,-5.038)],
       [(-37.481,-26.959),(-69.988,-26.918),(-72.346,-25.439),(-72.301,-20.794),
         (-68.017,-20.845),(-58.928,-22.191),(-37.388,-22.319)],
       [(-73.557,-26.72),(-95.277,-26.498),(-95.419,-22.392),(-89.52,-22.234),
         (-86.119,-20.641),(-75.601,-22.911)],
       [(-39.921,-4.901),(-97.62,-1.27),(-97.653,-3.516),(-54.971,-5.663)],
    ]:
        g=shape(*ring).intersection(p.buffer(-.194,join_style=2))
        planted(w,g,z+.008,'3e5721',117+round(g.area),.229)
    for pts in [
       [(-37.937,-26.593),(-58.478,-27.051),(-63.611,-26.871),(-70.481,-26.763),
        (-70.478,-16.541),(-62.113,-16.592)],
       [(-70.022,-16.578),(-74.786,-16.541)],
       [(-38.145,-8.451),(-41.052,-8.458),(-49.487,-6.175),(-68.263,-7.169)],
       [(-81.877,-7.132),(-91.831,-6.937),(-92.299,-15.923),(-82.761,-16.008)],
    ]:
        edge(w,pts,z,.466,.432,pts[0][0]>-38 and pts[0][1]<-12)
    edge(w,[(-40.089,-4.627),(-97.711,-1.207)],z,.136,.167)
    # Gravel border and a narrow translucent hood behind the far white U.
    cover=shape((-92.448,-6.735),(-94.286,-6.536),(-94.847,-15.977),(-92.449,-15.914))
    w.slab(cover,z+.002,z+.327,'596f7b','glass')
    w.rim(cover,z+.311,z+.407,.094,'636f72','metal')
    for j in range(4):
        panel(w,-93.582,-7.931-j*2.241,z+.364,2.178,.071,.066,'556569','metal',1)
    for q in [(-42.4,-10.53),(-51.371,-6.411),(-69.817,-12.041),(-85.041,-21.04)]:
        panel(w,*q,z+.046,.265,.212,.119,'dbdad1','metal',1)
    # The straight seams visible from the tour are narrow pale stone
    # drainage strips. Avoid a rail across the raised approach.
    for x in (-36.939,-39.145,-79.268,-96.774):
        segment=pad(x,x+.118,-26.78,-1.462).intersection(p.buffer(-.459))
        w.slab(segment,z+.003,z+.032,'d7d6c1','stone')
    extension=shape((-53.424,-3.043),(-99.851,.952),(-99.382,-.795),(-49.129,-4.99))
    w.slab(extension,z-.362,z-.157,'dedbd3','frame')
    w.slab(extension,z-.167,z-.081,'36571e','turf')


def west_roof(w,p,z):
    """In the aerial view this is a triangular timber seating deck.
    Its broad end faces the angular library roof light."""
    for ring in [
        [(-101.30,-49.986),(-106.16,-65.151),(-82.725,-75.8),(-81.206,-72.57),(-101.695,-62.76)],
        [(-68.631,-40.067),(-75.436,-36.362),(-89.611,-34.604),(-91.585,-41.851),
           (-81.392,-43.907),(-76.338,-46.441)],
    ]:
        g=shape(*ring).buffer(0).intersection(p.buffer(-.326))
        planted(w,g,z+.001,'456326',953+round(g.area),.212)
    # The walk is continuous under the stepped benches and leads onto
    # the timber path traced on OSM way 1202694752.
    route=LineString(WAYS[1202694752]['xy']).buffer(2.016,join_style=2,mitre_limit=3)
    broad=shape((-75.912,-45.435),(-92.83,-38.898),(-96.104,-69.729),(-94.651,-72.02),
                (-89.961,-46.987),(-77.012,-51.967))
    floor=route.union(broad).intersection(p)
    w.slab(floor,z-.012,z+.111,'b57557','timber')
    # Outside the clear width of the mapped path, each timber riser
    # recedes, with mitred edges and interrupted gaps in the long side.
    for j in range(4):
        for start,end in [((-92.733+j*.763,-47.487),(-94.412+j*.957,-66.646+j*3.06)),
                          ((-91.118+j*.635,-42.341-j*.785),(-86.791+j*.296,-43.825-j*.677))]:
            row=LineString([at(*start),at(*end)]).buffer(.361,cap_style=2).difference(route.buffer(.118)).intersection(p)
            if row.is_empty:continue
            top=z+.265+.224*j
            w.slab(row,z+.021,top,'974e35','timber')
            w.slab(row,top-.038,top+.057,'c67957','timber')
            for part in parts(row):
                add_walls(w,[(part,z+.067,top+.057)])
    edge(w,[(-82.173,-75.739),(-93.288,-71.01)],z,.186,.213)
    edge(w,[(-100.095,-68.111),(-106.512,-65.381)],z,.186,.213)
    edge(w,[(-105.971,-65.869),(-101.121,-50.27)],z,.131,.213,False)
    # A slim guard returns at the north-west corner. Do not cross the
    # path where it continues across the grass.
    for x in [-65.06,-62.423,-59.803]:
        g=LineString([at(-107.38,x),at(-92.051,x-6.719)]).buffer(.085).intersection(p.buffer(-.272))
        w.slab(g,z+.008,z+.036,'dbd8c0','stone')


def wing(w,p,b,t):
    west=p.centroid.y>-65
    w.slab(p,b,t,'535458','stone')
    z=TOP-.041
    w.slab(p,t,z,'79903f' if west else '88914a','meadow')
    surface(w,p,z,True)
    for q,a,l in edges(p):
        f=Elevation(w,q,a,l)
        if west:
            if a>1.13 and a<1.3:continue
            frontage(w,f,t,True)
        elif .82<a<1.11:
            east_front(w,f,t)
        elif 2.32<a<2.51:
            seat_side(w,f,t)
        else:
            frontage(w,f,t,False)
    if west:
        west_roof(w,p,z)
    else:
        east_roof(w,p,z)
