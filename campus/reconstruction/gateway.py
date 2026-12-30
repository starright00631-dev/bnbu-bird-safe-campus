"""Shakespeare House and the entrance to Virtue Road.

Visible bay groups, coloured soffits, terrace and clinic lettering are
from Living Area 22. The photo is oblique. Hidden widths, levels and
the return of the clinic terrace are approximate.
"""
from math import pi,ceil,atan2
from shapely.geometry import Polygon,Point,LineString
from .facade import Elevation,WHITE
from .model import shift
from .land import rail
from .trees import shrub
from .circulation import add_walls
from .levels import strip,plinth
from .residence_windows import grille,room,road_face

TILES='e6e4da'
OCHRE='c98548'
GREY='696865'
GREEN='85a353'
GLASS='486272'


def clinic_corner():
    # Outer edge of the lower terrace. Stay outside the upper V25 wing.
    return Polygon([(-37.4812,-29.9707),(-26.1853,-33.6822),
                    (-24.748,-28.58),(-34.372,-24.86)]).buffer(.018,join_style=2)


def health_office(f):
    w=f.w
    # Above the lower sill the white tile turns into a projecting lintel.
    f.band(2.061,.067,3.741,.149,'353a39','metal')
    f.band(.328,.12,.378,.238,'686767','stone')
    for x in (.263,11.622):
        f.box(x,2.243,.266,.533,4.423,.601,TILES,'frame')
    for j in range(12):
        x=.552+(j+.5)*.898
        door=j in (5,6)
        if not door:
            f.box(x,1.987,.156,.898,2.953,.056,'a3a499' if j<4 or j>8 else '415353','glass')
        else:
            f.glass(x,1.934,.202,.874,2.965,1,'384f54')
            f.box(x+(.309 if j==5 else -.309),1.635,.347,.037,.82,.062,'b7b9b4','metal')
        f.box(x,3.598,.23,.898,.559,.116,'4d6567','glass')
        f.box(x-.446,2.199,.246,.057,3.443,.099,'373e40','metal')
        f.box(x,3.297,.271,.908,.065,.082,'494d4c','metal')
    f.band(4.083,.204,.5,.445,TILES,'frame')
    f.sign('医疗及健康教育中心',4.019,.449,3.363,.347,'665238',2.42)
    f.sign('UIC',4.019,.449,.609,.351,'665238',4.726)
    f.sign('Medical and Health Education Office',4.024,.449,5.856,.25,'65543c',8.342)
    f.band(4.562,1.392,.084,2.252,'74988a','balustrade')
    for j in range(12):
        x=.292+j*1.022
        f.box(x,4.471,1.428,.083,.114,2.322,'5c6460','metal')
        w.bar((*f.at(x,.344),4.234),(*f.at(x,1.904),4.45),.061,.054,'5b6361','metal',1)
    f.band(4.612,2.543,.092,.086,'8a9a8f','metal')
    for x in (3.19,8.931,10.62):
        f.box(x,2.417,.357,.716,.584,.04,'20749e','frame')
        for i in range(3):
            f.box(x,2.541-.157*i,.382,.522,.031,.022,TILES,'frame',2)
    # Three broad steps with a dark nosing at the office only. They
    # terminate at the glass frontage, well short of the road.
    for k in range(3):
        z=.241+.121*k
        f.box(6.544,z*.5,1.511-k*.398,8.122,z,.455,'9c9c92','stone')
        f.box(6.544,z,1.717-k*.398,8.122,.02,.049,'5e605a','stone',1)
    plinth(w,street_apron(f),.146,'c3bdb0')
    # Planted strip and the narrow open steel shelter on the return.
    bed=Polygon([f.at(*p) for p in [(-1.4,4.7),(4.13,4.42),(4.621,6.58),(-1.2,7.57)]])
    w.slab(bed,.129,.324,'677739','meadow')
    w.rim(bed,.131,.351,.082,'c6beae','stone')
    for j in range(22):
        for k in range(6):
            p=f.at(-.984+.225*j,5.11+.285*k)
            if bed.contains(Point(p)):shrub(w,p,.557,.326,'507139','lily',.585,1)
    for i in range(8):
        x=-2.239+.487*i
        for d in (1.465,3.167):
            if i in (0,3,7):w.pole(f.at(x,d),.183,2.471,.033,'adaca5','metal')
            w.bar((*f.at(x,d),2.486),(*f.at(x,2.316),2.881),.039,.049,'c6c4bd','metal',1)
    for d,z in ((1.465,2.455),(3.167,2.455),(2.316,2.866),(1.465,1.114),(1.465,.616)):
        f.box(-.537,z,d,3.463,.044,.054,'aaa8a1','metal')


def street_apron(f):
    return Polygon([f.at(*p) for p in ((-3.114,4.793),(-2.032,.134),(0,0),(f.l,0),
                     (f.l,5.171),(9.151,6.231),(4.03,4.612))])


def clinic_base(w,shape):
    from .bo_ya_access import wall
    wall(w,shape,3.36,4.66,'989184')
    w.slab(shape,4.652,5.114,TILES,'stone')
    w.slab(shape,5.114,5.167,'c3c1b7','paving')
    for p,q in [((-37.4812,-29.9707),(-26.1853,-33.6822)),
                ((-26.1853,-33.6822),(-24.748,-28.58))]:
        a=atan2(q[1]-p[1],q[0]-p[0])
        e=Elevation(w,p,a,LineString([p,q]).length,clip=False)
        e.band(4.73,.187,.936,.468,TILES,'frame')
        rail(w,e.at(0,.236),a,e.l,5.191,1.189,True)
    # Dark inset tiles on the wall behind the glass parapet.
    w.bar((-34.372,-24.86,6.197),(-24.748,-28.58,6.197),.142,2.118,'766f66','slate')


def south_base(f):
    if 14<f.l<16:
        f.band(3.592,.087,7.608,.264,'626363','brick')
        for x in (.275,f.l-2.611):
            f.box(x,3.621,.19,.519,7.526,.429,TILES,'frame')
        f.box(f.l-1.249,3.64,.199,2.523,7.477,.406,TILES,'frame')
        f.box(f.l-1.37,2.02,.463,1.108,3.83,.27,'514e48','metal')
        f.band(7.179,.261,.275,.552,TILES,'frame')
    else:
        f.band(3.592,.221,7.717,.519,'ae744c','brick')
        f.band(7.043,.608,.691,1.251,TILES,'frame')
        f.box(.309,3.622,.542,.69,7.346,1.089,TILES,'frame')
        for j in range(5):
            f.glass(1.426+1.908*j,4.784,.54,1.838,2.844,2,'73878b',.056,True)
        for j in range(27):
            shrub(f.w,f.at(j*.329,1.317),.724,.142,'527638',width=.694,lod=1)


def shakespeare_stair(f,t,n):
    # One blank expanse of charcoal tile on the right, six dark lines
    # at the slab joints, blue glass in a smaller projecting bay.
    h=t/n
    x=f.l-1.712
    f.band(t*.5,.157,t,.39,'43413e','slate')
    f.box(x,t*.5,1.067,5.249,t+.956,1.117,'66696c','brick')
    f.box(x,t+.78,1.053,5.249,1.253,1.093,'66696c','brick')
    for k in range(n):
        z=h*(k+.5)
        f.box(x,z+h*.5,1.635,5.249,.04,.021,'3a3939','metal')
        if k==0:
            f.box(9.38,1.373,.55,7.206,2.737,.57,'554a44','slate')
            f.box(7.95,1.346,.923,4.073,2.471,.046,'253030','glass')
            continue
        f.box(5.979,z,.721,4.041,h,.942,'878786','brick')
        f.box(5.979,z,1.485,3.906,h,.557,'91908b','stone')
        f.glass(5.979,z,1.819,3.846,h*.819,4,GLASS,.079)
        for s in (-1,1):
            f.box(5.98,z+.448*h*s,1.589,4.123,.116*h,.708,'94928f','brick')
            f.box(5.979,z+.158*h*s,1.904,3.968,.069,.075,'84898b','metal')
            f.box(5.979+s*1.967,z,1.57,.065,h*.81,.607,'3f535b','glass')
        f.box(8.359,z-.427*h,.761,.814,.412,1.62,'7b7671','brick')
        for j in range(5):
            f.box(8.359,z-.338*h+j*.204,1.443,.874,.032,.051,'b6b8ae','metal',1)
    f.box(5.979,t+.433,1.067,4.082,1.009,1.34,'8d8d87','brick')
    # Orange screen, double-height open balconies and wire guard.
    f.box(.36,t*.48,.914,.722,t*.99,1.757,TILES,'frame')
    for k in range(1,n,2):
        z=k*h
        f.box(1.053,z+h,.963,.735,h*2,1.914,OCHRE,'brick')
        f.box(2.558,z+h,.264,2.866,h*2,.277,'584d44','slate')
        f.box(2.431,z,1.034,3.38,.282,1.982,TILES,'frame')
        f.box(2.586,z+.391,1.786,3.033,.59,.249,OCHRE,'brick')
        f.box(2.467,z+.996,1.821,3.103,.862,.032,'4c5151','screen')
        for u in range(41):
            f.box(.98+u*.075,z+1.047,1.871,.012,1.018,.016,'95938a','metal',1)
        f.box(2.518,z+1.538,1.887,3.137,.053,.048,'b4aea6','metal')
        for v in range(5):
            f.box(1.139,z+3.823+.121*v,1.856,.396,.077,.058,'414749','metal')
    f.box(f.l*.5,t+1.368,-.083,f.l+.555,.253,4.692,WHITE,'frame')
    # Small roof-mounted camera visible above the corner.
    p=f.at(f.l-.18,1.64)
    f.w.pole(p,t+1.493,t+2.283,.033,'939593','metal')
    f.box(f.l-.18,t+2.322,1.654,.206,.149,.364,'a9a8a3','metal')
    f.box(f.l-.18,t+2.322,1.846,.119,.096,.033,'303b3d','metal')


def dongpo_stair(f,t,n):
    f.band(t*.5,.217,t+.26,.551,'777674','brick')
    f.box(f.l*.503,t*.5,.617,f.l*.672,t+.152,.859,'55585b','brick')
    for x,side in ((1.251,-1),(f.l-1.296,1)):
        f.box(x,t*.5,.661,2.611,t+.811,1.443,'dbd9cf','stone')
        for k in range(n):
            f.box(x,t*k/n+.06,1.399,2.605,.059,.047,'858581','metal',1)
            if k%3==1 or k==n-1:
                grille(f,x-.55,x+.55,(k+.46)*t/n,1.616,1.412,False)
        f.box(x+.939*side,t*.5,1.494,.557,t+.729,.544,TILES,'frame')
    f.band(t+.466,.173,.872,1.538,WHITE,'frame')
    f.band(t+1.807,-.189,.178,3.974,TILES,'frame')
    for x in (1.327,4.247,8.91,13.561):
        f.box(x,t+1.309,.54,.119,1.071,.123,'898980','metal')


def entrance_wing(f,t,n,clinic):
    """Room pairs joined by a common box across a narrow service grille."""
    h=t/n
    start=0 if clinic else 1
    if not clinic:
        f.band(h*.51,.483,h*.979,1.018,'77746e','slate')
        for i in range(12):
            grille(f,i*f.l/12+.038,(i+1)*f.l/12-.038,h*.487,h*.783,1.022,True)
        f.band(h-.248,.713,.569,1.426,TILES,'frame')
    # The long wings expose a fixed grid of deep vents. Frames
    # alternate, even though the ventilation stacks do not move.
    a=.66
    b=f.l-.681
    count=7
    step=(b-a)/count
    patterns=((2,1,2,1,3,2,1,2),(1,1,3,2,1,2,1,3),(3,1,2,1,2,1,3,1),
              (1,2,2,1,3,2,1,2),(2,1,3,1,1,2,1,3),(1,2,1,3,1,2,2,2))
    for k in range(start,n):
        z=h*(k+.5)
        f.band(z,.617,h,1.256,'6b6058','brick')
        f.band(z-.407*h,.885,.129*h,.551,'756a60','brick')
        for j in range(count):
            x=a+step*j
            # The outside face by the clinic is glazed throughout.
            for side in range(2):
                u=x+step*.5*side
                size=step*.5
                grating=side==1
                l,r=u+.126,u+size-.125
                if grating:
                    grille(f,r-.984,r,z,h*.744,1.348,True)
                    r-=1.012
                tint=('547381','4b7489','5a7185','618094')[(j+k*5+side)%4]
                room(f,l,r,z,h*.724,1.368,tint)
                f.box(u,z,1.385,.162,h*.814,.698,OCHRE if (j+side)%2 else TILES,'frame')
        cursor=a
        row=k-start
        for j,m in enumerate(patterns[row]):
            length=m*step*.5
            width=length-.146
            x=cursor+length*.5
            # The third down on V28 is ochre. Green occurs on the
            # underside of the surrounding white projecting frames.
            gold=j in ((1,5),(2,4),(1,4),(2,6),(3,5),(1,4))[row] if clinic else (j+2*row)%5==1
            col=OCHRE if gold else TILES
            lining=GREEN if not clinic and not gold and j%3!=2 else col
            for s in (-1,1):
                f.box(x,z+s*h*.411,1.594,width,.203,.938,col,'frame')
                f.box(x+s*(width/2-.091),z,1.646,.182,h*.847,.803,col,'frame')
            f.box(x,z+h*.411-.102,1.656,width-.335,.036,.714,lining,'frame')
            cursor+=length
    for x in (.311,f.l-.311):
        f.box(x,t*.5,.868,.696,t+.173,1.818,TILES,'frame')
    f.band(t+.33,.734,.836,1.941,TILES,'frame')
    f.band(t+1.946,-.821,.221,5.28,WHITE,'frame')
    f.band(t+2.089,-1.068,.106,4.138,'807c73','roof')
    for i in range(14):
        f.box((i+.5)*f.l/14,t+1.301,.09,.118,1.286,.174,'65615e','metal')


def facade(f,t,n):
    if f.w.key=='V28' and .85<f.a<.91 and 12<f.l<14:
        shakespeare_stair(f,t,n)
    elif f.w.key=='V28' and 2.4<f.a<2.5 and f.l>48:
        entrance_wing(f,t,n,False)
    elif f.w.key=='V25' and .995<f.a<1.08 and f.l>48:
        entrance_wing(f,t,n,True)
    elif f.w.key=='V25' and -.68<f.a<-.49 and 14<f.l<16:
        dongpo_stair(f,t,n)
    else:
        return False
    return True
