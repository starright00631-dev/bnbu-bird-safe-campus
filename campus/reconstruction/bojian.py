"""T8, Bojian Building, between the clock and Excellence Road.

The Environmental Science introduction (slide 25) shows the clock face.
The north side is a different elevation, with three glazed balconies off
a dark stair tower. Six ribbons, the rail along the sunken walk and the
outline of the overhang can be seen in the street photograph. Roof plant,
obstructed panes and lower doors are inferred from the zoomable tour.
"""
from math import sin, cos, pi, atan2, dist
from random import Random
from shapely.geometry import LineString, Point, Polygon

from .circulation import add_walls
from .court_wings import rect
from .excellent_road import CEFC
from .facade import Elevation,WHITE
from .land import rail
from .lake_wing import awning_light
from .levels import plinth,slope_rail
from .model import parts,edges,shift,shade
from .square import surface
from .teaching_level import HIGH, CROSSING, RISE, SCALE

TILE='cda264'
JOINT='a9814d'
GREY='898684'
CAP='e8e7dd'
CHARCOAL='474647'
FRAME='394749'
TOP=24.516
ROOF=25.918
# Two landings share the actual heights of the T7 galleries.
UPPER=round(RISE+6.635*SCALE,5)
FLOORS=(CEFC,HIGH,CROSSING,UPPER,16.127,20.051,TOP)
LIGHTS=(3.041,7.176,10.924,14.473,18.189,22.061)
DEPTH=.193


def wall(f,lo,hi,b,t,tone=TILE,finish='brick',offset=0):
    x=(lo+hi)/2
    f.box(x,(b+t)*.5,offset+.034,hi-lo,t-b,.216,tone,finish)
    for z in FLOORS[1:]:
        if not b<z-.126<t:continue
        f.box(x,z-.126,offset+.157,hi-lo,.024,.024,JOINT if finish=='brick' else '6b6b68','metal',1)


def ribbon(f,a,b,z,h,n,*,operable=True,offset=0,alternate=False,seed=0):
    """A narrow band of individually framed lights with a deep sill."""
    l=b-a
    pitch=l/n
    x=(a+b)/2
    d=offset+DEPTH
    f.box(x,z,d-.029,l+.163,h+.127,.104,'40413e','metal')
    for i in range(n):
        u=a+pitch*(i+.5)
        open_pane=operable and ((i*13+seed*29)%29<4 or i%17 in (4,5))
        tinted=('354859','435a66','456775','375266','4c6277','3a4c50')[(i*37+seed*3)%6]
        f.box(u,z,d+.026,pitch-.016,h,.086,tinted,'glass')
        f.box(u-.5*pitch,z,d+.107,.047 if i%4 else .069,h+.039,.132,FRAME,'metal',1)
        if open_pane:awning_light(f,u,z-.034,d+.147,pitch-.073,h-.127)
        elif (i+seed)%9 in (2,3):
            f.box(u,z+.322*h,d+.077,pitch-.034,h*.343,.014,'b7b4ac','fabric',1)
        if alternate and i%9==5:
            f.box(u,z,d+.122,.107,h+.048,.11,'565d55','metal')
    f.box(b,z,d+.096,.068,h+.05,.115,FRAME,'metal')
    for s in (-1,1):
        f.box(x,z+s*(h*.5+.02),d+.09,l+.058,.071,.129,FRAME,'metal',1)
    f.box(x,z-h*.5-.057,d+.123,l+.212,.062,.311,'938474','stone',1)


def brow(f,l,r,z,h,right=True,d=.453):
    """Alternating white lintels turn down at just one jamb."""
    x=r if right else l
    f.box((l+r)*.5,z+h*.5+.124,d,r-l+.242,.174,.744,'f3f1e8','frame')
    f.box(x,z+.036,d,.243,h+.293,.744,'edece5','frame')
    f.box((l+r)*.5,z+h*.5+.211,d+.297,r-l+.296,.041,.172,'ccccbe','metal',1)


def north(f):
    # Read in metres from the west end. The photograph looks up the
    # ramp, so the visible length of the nearest rooms is exaggerated.
    def u(x):return f.l-x
    for lo,hi in ((-.077,19.148),(29.36,f.l+.088)):
        wall(f,u(hi),u(lo),CEFC,ROOF)
    for k,z in enumerate(LIGHTS):
        h=1.203 if k in (0,1,4) else 1.318
        ribbon(f,u(18.641),u(1.184),z,h,22,seed=k)
        ribbon(f,u(f.l-1.062),u(29.815),z,h,50,seed=k+2)
        if k<2:
            # Bottom rows are divided into smaller service windows.
            for j in range(7):
                x=35.382+j*5.378
                f.box(u(x),z,.378,.487,h+.122,.299,TILE,'brick')
        if k>=2:
            b1,b2=(10.316,18.842) if k%2==0 else (1.093,10.668)
            brow(f,u(b2),u(b1),z,h,k%2==1)
        for l,r,right in ((),
                          ((46.82,69.73,False),),
                          ((39.76,58.75,True),),
                          ((29.524,58.131,False),),
                          ((38.559,69.72,True),),
                          ((29.871,63.54,False),))[k]:
            brow(f,u(r),u(l),z,h,right)
    # Vertical split and recessed landing doors. The cream balcony ends
    # are solid, the long side above them has green glass.
    x0,x1=u(29.36),u(19.148)
    tower=Elevation(f.w,f.at(x0),f.a,x1-x0)
    tower.band((CEFC+ROOF)*.5,.116,ROOF-CEFC,.298,'3f4849','slate')
    tower.box(x1-x0-2.195,(ROOF+CEFC)*.5,.411,4.446,ROOF-CEFC,.771,'505356','slate')
    for k,(a,b) in enumerate(zip(FLOORS,FLOORS[1:])):
        z=(a+b)*.5
        tower.glass(7.816,z,.861,1.086,b-a-1.371,1,'2f4448',.075,True)
        tower.box(7.816,a+.209,.873,1.161,.509,.159,'d9d9d2','frame')
        tower.glass(2.787,z,.358,4.936,b-a-.458,4,'35646a',.087,True)
        if k==0:
            tower.box(2.833,3.129,.632,5.593,3.362,.442,'3a7473','metal')
            for s in (-1,1):
                tower.box(2.788+s*.906,2.847,.901,1.763,2.856,.201,'507a72','metal')
                tower.box(2.782+s*.122,2.666,1.043,.056,.618,.073,'d6d5c9','metal',1)
    for k,a in enumerate(FLOORS[2:-1]):
        tower.box(2.796,a-.521,1.307,5.674,.963,2.57,'f0efe9','frame')
        tower.box(2.796,a+.113,1.328,5.688,.292,2.608,'dfdfd9','frame')
        tower.box(2.796,a-.099,2.634,5.707,.077,.062,'888e87','metal')
        tower.box(2.796,a+.665,2.589,5.619,.86,.043,'498b90','balustrade')
        for x in (0,1.839,3.751,5.569):
            tower.box(x,a+.712,2.611,.046,.911,.068,'566667','metal')
        for x in (.024,5.578):
            tower.box(x,a+.685,1.407,.063,.899,2.367,'618d8d','balustrade')
            tower.box(x,a+1.124,1.394,.082,.063,2.413,'444d4e','metal')
        tower.box(2.796,a+1.126,2.607,5.691,.059,.076,'465858','metal')
    # The top of the tower is under a longer beam over the western bay.
    f.box(u(15.769),24.823,1.213,31.791,.457,2.463,'dfded3','frame')
    f.box(u(15.769),24.861,2.407,31.912,.277,.182,'eeeae2','frame')
    for j in range(13):
        f.box(u(.889+2.484*j),24.498,1.243,.15,.366,2.356,'dadad0','frame')
    f.box(u(27.183),24.046,1.279,5.947,1.184,2.518,'e2e2da','frame')


def emblem(f,x,z):
    """The wall roundel and the two metal text lines on the historic view."""
    # The two rings are simple relief, not a reproduction of the fine seal.
    for r,d,tone in ((1.011,.36,'605d55'),(.933,.458,'a69f83'),(.801,.529,'686963'),(.417,.532,'92876e')):
        for i in range(40):
            a=i*pi/20
            b=(i+1)*pi/20
            p=(*f.at(x+r*cos(a),d),z+r*sin(a))
            q=(*f.at(x+r*cos(b),d),z+r*sin(b))
            f.w.face([(*f.at(x,d),z),p,q],tone,'metal')
            f.w.bar(p,q,.039,.048,'b9b3a1','metal',1)
    for j in range(24):
        a=j*pi/12
        f.box(x+.711*cos(a),z+.705*sin(a),.573,.048,.059,.062,'dad2b9','metal',1)
    f.sign('CEFC',z+.018,.632,1.052,.295,'dad1b4',x)
    f.sign('博 简 楼',z+.321,.412,4.061,1.341,'524d41',x+3.697)
    f.sign('CEFC  中国华信',z-.895,.412,3.81,.488,'504b40',x+3.712)

def south(f):
    length=f.l
    wall(f,.976,51.618,CROSSING,ROOF)
    f.box(.312,(ROOF+HIGH)*.5,.408,1.377,ROOF-HIGH+1.151,.966,'797a79','slate')
    # Four rows above the open entry storey. The long eyebrow at the
    # top ends over the last quarter, while lower rows alternate ends.
    for j,z in enumerate(LIGHTS[2:]):
        h=1.303 if j<2 else 1.272
        ribbon(f,2.674,50.446,z,h,63,alternate=True,seed=j+4)
        for first,last,right in (
            ((2.522,13.636,True),(29.673,50.574,False)),
            ((18.943,50.571,False),),
            ((2.527,9.879,True),(26.641,50.578,False)),
            ((2.517,36.912,True),))[j]:
            brow(f,first,last,z,h,right)
    emblem(f,3.802,24.57)
    # The southern stair wall is on the other side of the building from
    # the north balconies. It ends on a white set-back between the links.
    x0,x1=51.618,58.47
    wall(f,x0,x1,HIGH,ROOF,'515559','slate',.187)
    for j,z in enumerate(LIGHTS[1:]):
        f.glass(54.369,z-.091,.438,1.311,2.116,2,'263d42',.047,True)
        f.box(54.369,z-1.256,.517,1.391,.289,.173,'dcdacf','frame')
        for side in (-1,1):
            f.box(54.369+.644*side,z,.519,.063,2.697,.109,'464c4d','metal',1)
    for x in (51.776,58.29):
        f.box(x,(ROOF+HIGH)*.5,.401,.159,ROOF-HIGH,.849,'66686b','slate')
    wing=Elevation(f.w,f.at(58.423),f.a-.0201,length-58.423)
    wall(wing,0,wing.l,HIGH,ROOF)
    left=6.612
    for k,(b,t) in enumerate(zip(FLOORS[1:],FLOORS[2:])):
        # The bridge touches the inset doors at two levels.
        if k<3:
            wing.glass(left*.5,(b+t)*.5,.244,left-.105,t-b-.435,6,'344d5d',.071,True)
            for d in (-1,1):
                wing.box(3.28+d*.161,b+1.221,.387,.053,.547,.043,'a3a99f','metal',1)
        else:
            wing.box(left*.5,(b+t)*.5,.223,left,t-b,.308,'dddbd4','frame')
            ribbon(wing,.119,left-.124,LIGHTS[k+1],1.487,8,offset=.239,seed=k)
        ribbon(wing,8.074,wing.l-.67,LIGHTS[k+1],.448,6,seed=k)
    wing.band(ROOF-.065,.201,.179,.536,'c9c6bc','frame')


def entry(w,f):
    """Recessed clock-side lobby below the tiled corner."""
    mid=23.879
    door=Elevation(w,f.at(0,-4.228),f.a,47.758)
    door.band((HIGH+CROSSING)*.5,.058,CROSSING-HIGH,.079,'54534b','stone')
    for j in range(9):
        span=door.l/9
        x=span*(j+.5)
        if j in (1,5,7):
            door.door(x,HIGH,.191,3.703)
            door.box(x,HIGH+2.811,.358,3.834,.286,.348,'584f43','metal')
        else:
            door.glass(x,HIGH+1.567,.17,span-.344,2.839,4,'315468',.076,True)
        door.box(x-span*.5+.086,HIGH+1.611,.18,.292,3.298,.518,'d5cabe','stone')
    end=Elevation(w,f.at(.019),f.a-pi*.5,4.174)
    end.glass(2.096,HIGH+1.604,.139,3.937,2.791,4,'365966',.092,True)
    # The open grid turns around the west end. Recessed light tracks run
    # inside each bay and the white lower band extends past the piers.
    f.box(mid,CROSSING-.384,-1.756,47.951,.462,5.423,'bdbbae','frame')
    f.box(mid,CROSSING-.268,.868,48.373,.668,.447,'aca89b','frame')
    f.box(mid,CROSSING-.588,.936,48.378,.136,.418,'ecece6','frame')
    f.box(mid,HIGH+.044,-1.45,48.183,.218,5.713,'b4aa96','paving')
    g=rect(f,-.16,47.922,-4.254,1.387)
    surface(w,g,HIGH+.132)
    w.exclusion.append(g)
    for j in range(10):
        x=.383+5.207*j
        q=rect(f,x-.316,x+.316,.429,-.364)
        w.slab(q,HIGH,CROSSING-.392,'e2dfd4','frame')
        add_walls(w,[(q,HIGH,CROSSING-.391)])
        f.box(x,HIGH+.192,.035,.683,.214,.866,'807969','stone')
        f.box(x,CROSSING-.569,-1.824,.548,.432,5.017,'dbd9d2','frame')
        if j==9:continue
        for r in range(7):
            u=x+.516+r*.695
            f.box(u,CROSSING-.654,-1.874,.043,.112,4.322,'dad7cd','metal',1)
        f.box(x+2.681,CROSSING-.695,-1.741,1.773,.141,.165,'ffe9c1','lamp',1)
    # Small dark tiled entrance return. The T7 bridge starts to the east.
    wall(f,47.76,51.661,HIGH,CROSSING,'646464','slate')
    f.glass(49.634,HIGH+1.631,.211,2.728,2.929,3,'365159',.069,True)
    f.box(49.645,CROSSING-.327,.604,3.925,.479,1.274,'e5e3db','frame')
    f.sign('T8',HIGH+2.057,.489,.91,.451,'f1f0e4',49.654)


def west(f):
    # Unbroken warm end wall above the lower porch. The shadow joints
    # show individual stories despite the lack of side windows.
    wall(f,0,f.l-.796,CEFC,ROOF)
    wall(f,f.l-.797,f.l+.015,CEFC,ROOF+.487,'8d8e8b','slate')
    for x in (1.68,6.052,10.431,14.836,19.23):
        f.box(x,(ROOF+CEFC)*.5,.153,.026,ROOF-CEFC,.026,'a68151','metal',1)
    f.box(f.l-.231,ROOF+.046,.273,.814,.961,.651,'858587','slate')
    f.box(f.l*.5,24.768,.517,f.l,.247,1.206,'e9e6d9','frame')
    f.box(12.747,7.125,.21,5.211,3.627,.255,'9c8a63','brick')
    f.glass(12.749,7.106,.379,4.899,2.874,5,'425865',.069,True)
    f.box(12.749,8.459,.815,5.452,.31,1.672,'efede2','frame')
    f.box(12.749,5.267,.736,5.547,.409,1.659,'d4d0c8','frame')


def east(f):
    # This end combines a pale return with tiny hopper lights, exposed
    # stair landings and a broad blank ochre wall next to the road.
    wall(f,0,10.744,HIGH,ROOF,'d3d1cb','stone')
    for i,z in enumerate(LIGHTS[1:]):
        ribbon(f,1.557,9.062,z-.037,.431,11,seed=3*i)
    x=.5*(10.793+15.661)
    wall(f,10.688,15.741,HIGH,ROOF,'535957','slate')
    for k,z in enumerate(FLOORS[1:-1]):
        f.box(x,z-.131,.671,4.909,.493,1.55,'e6e1d9','stone')
        f.glass(x,z+1.631,.322,3.217,2.682,3,'354754',.058,True)
        f.box(x,z+.402,1.446,4.987,.992,.261,'eae7db','frame')
        f.box(x,z+.981,1.438,4.992,.105,.316,'a49c87','metal')
    wall(f,15.582,f.l+.104,CEFC,ROOF,TILE,'brick',1.173)
    f.box(15.753,(HIGH+ROOF)*.5,.672,.337,ROOF-HIGH,1.517,TILE,'brick')
    for k in (0,3,5):
        ribbon(f,f.l-2.973,f.l-.042,LIGHTS[k],1.109,4,offset=1.193,seed=k)
    f.band(ROOF-.059,.327,.243,1.038,'c9c7bd','stone')

def rooftop(w,p,f):
    """The south skylight, plant trench, blue tanks and condenser rows."""
    from .teaching_roofs import cabinet
    w.slab(p,TOP-.039,TOP+.076,'b0a89a','roof')
    w.rim(p,TOP+.027,ROOF,.329,TILE,'brick')
    w.rim(p.buffer(.016,join_style=2),ROOF-.053,ROOF+.056,.404,'c7c3b6','metal')
    # The roof rises over the stair end, with a pale, thin projecting plate.
    f.box(15.642,26.716,-16.452,32.526,.214,14.922,'ebe9dd','frame')
    f.box(15.681,26.879,-16.491,32.422,.139,14.831,'b9b8b1','roof')
    for x in (1.092,6.696,12.291,17.866,23.464,29.056):
        for d in (-10.815,-21.774):
            f.box(x,25.97,d,.244,1.528,.319,'99998d','metal')
    f.box(25.686,25.568,-19.492,7.618,2.259,5.723,CHARCOAL,'slate')
    for lo,hi,d in ((31.982,65.492,-9.318),(2.264,47.864,-1.733),(35.884,68.193,-20.531)):
        width=hi-lo
        f.box((hi+lo)/2,TOP+.567,d,width,.169,.185,'9d5a40','metal')
        for j in range(1,round(width/3.131)):
            f.box(lo+3.131*j,TOP+.364,d,.123,.479,.762,'63655e','metal')
    f.box(53.949,TOP+.696,-4.176,8.151,1.371,5.842,'b4b1a5','stone')
    f.box(53.996,TOP+1.428,-4.232,8.548,.118,6.067,'928978','roof')
    for i in range(4):
        c=f.at(51.829+i*1.743,-8.214)
        w.pole(c,TOP+.06,TOP+1.577,.804,'34587c','metal')
        w.pole(c,TOP+1.577,TOP+1.704,.813,'376e9d','metal')
        w.pole(c,TOP+1.701,TOP+1.787,.203,'6c8ea5','metal')
    for x in (3.279,21.333,39.85,57.711,68.161):
        f.box(x,TOP+1.592,-11.312,.247,.263,20.844,'cecbc1','frame')
    for x in (6.671,11.327,45.619,63.447):
        for d in (-3.767,-6.922,-10.167):
            if x<22 and d<-8.02:continue
            cabinet(f,x,d,TOP+.093,False)
    for i in range(10):
        cabinet(f,34.285+3.413*i,-16.359,TOP+.067,i%2==0)
    for lo,hi in ((7.532,31.491),(42.437,47.471)):
        f.box((lo+hi)/2,TOP+.699,-6.411,hi-lo,1.313,2.372,'58574e','screen')
        f.box((lo+hi)/2,TOP+1.337,-6.411,hi-lo+.136,.224,2.478,'8d948e','metal')
        for i in range(round((hi-lo)/.529)):
            f.box(lo+i*.529,TOP+1.447,-6.411,.058,.064,2.221,'dbd9ce','metal',1)


def lab(w,p):
    q,a,l=next((q,a,l) for q,a,l in edges(next(parts(p.simplify(.15)))) if l>42 and abs(a)<.1)
    rows=list(edges(next(parts(p.simplify(.15)))))
    end=rows[2][0]
    f=Elevation(w,q,atan2(end[1]-q[1],end[0]-q[0]),dist(q,end))
    east_end,north_wall,west_end=[Elevation(w,*s) for s in rows[2:]]
    # Beneath the classroom bank the columns and recessed curtain wall
    # leave a real covered walk, with the stone edge against the clock lawn.
    inset=rect(f,-1.874,47.756,1.,-4.228)
    low=p.difference(inset)
    w.slab(p,.064,HIGH-.028,'b69765','brick')
    w.slab(low,HIGH-.04,CROSSING-.23,TILE,'brick')
    w.slab(p,CROSSING-.234,TOP,TILE,'brick')
    add_walls(w,[(p,.06,HIGH-.029),(low,HIGH-.032,CROSSING-.291),(p,CROSSING-.291,TOP)])
    entry(w,f)
    south(f)
    north(north_wall)
    west(west_end)
    east(east_end)
    rooftop(w,p,f)
    w.exclusion.append(p.buffer(2.616,join_style=2))
