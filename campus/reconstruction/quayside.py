"""Lower waterfront shops and the planted stair beside the theatre.

The two OSM shop points, shoreline and route 1091010396 locate the stair.
The 360° image constrains the radius and splayed retaining walls. For the
treads and planting use the more recent gallery photographs with the
2005–2026 numerals. The earlier view shows an all-timber flight here.
These flights are on the opposite shore of the plaza from the library.
"""
from math import atan2,ceil,cos,dist,pi,sin,tau
from random import Random
import shapely
from shapely.geometry import LineString, Polygon, Point

from .circulation import add_walls
from .facade import Elevation, WHITE
from .library import funnel_lamp
from .model import shift, shade, edges
from .square import at, uv, pad, shape, panel, surface, guard, AXIS, SQUARE, LOW

CX,CY=46.54,-44.16
GLAZING=7.967
R=8.66
Q=at(CX,CY)
PAVERS='d5d0c4'
LEVEL1=LOW+.4*(SQUARE-LOW)
LEVEL2=LOW+(SQUARE-LOW)*2/3
# Local stair axes. s increases towards the seating, t up the flights.
C,S=cos(.654),sin(.654)
START=-7.617
LAND=-3.441
CROSS=-2.193
BREAK=.471
TURN=2.133
END=5.737
OUTSIDE=15.59


def polar(r,a):
    return CX+r*cos(a),CY+r*sin(a)


def circle(r):
    return Point(Q).buffer(r,quad_segs=32)


def footprint():
    return Polygon([at(*polar(GLAZING,-tau*i/42)) for i in range(42)])


def st(s,t):
    return CX+C*s+S*t,CY-S*s+C*t


def corner(s,t):
    return at(*st(s,t))


def arc(start,mid,end,n=9):
    def lerp(a,b,t):return (a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t)
    return [lerp(lerp(start,mid,k/n),lerp(mid,end,k/n),k/n) for k in range(n+1)]


def safety(w,pts,h=SQUARE,fascia=True):
    """Individual clamped panes, a pencil rail and a pale return on the slab."""
    line=LineString([at(*p)for p in pts])
    add_walls(w,[(line.buffer(.052,join_style=1,cap_style=2),h,h+1.086)])
    for a,b in zip(pts,pts[1:]):
        p,q=at(*a),at(*b)
        size=dist(p,q)
        if size<.01:continue
        count=ceil(size/1.69)
        pitch=size/count
        angle=atan2(q[1]-p[1],q[0]-p[0])
        f=Elevation(w,p,angle,size,clip=False)
        f.band(h+1.137,0,.05,.072,'7b8183','metal')
        f.band(h+.094,0,.123,.09,'a3a59f','metal')
        if fascia:
            f.band(h-.527,0,.996,.245,'ebe9e2','frame')
            f.band(h-.053,0,.121,.287,'f2f1ec','frame')
            f.band(h-.943,0,.041,.264,'a5a29d','metal')
        for j in range(count):
            x=pitch*(j+.5)
            f.box(x,h+.618,0,pitch-.014,.968,.027,'83a2a4','balustrade')
            f.box(j*pitch,h+.588,0,.038,1.132,.053,'7d8586','metal')
            for s in (-1,1):
                f.box(x+s*.317*pitch,h+.126,0,.073,.251,.138,'818a8a','metal',1)
            if fascia:f.box(pitch*j,h-.52,0,.009,.924,.249,'b2b1ab','metal',1)


def shopfront(w,p):
    # The image shows tall narrow lights outside the floor slab, with a
    # warm grey head, blue door stickers and two joints in the glass.
    w.slab(circle(7.715),.072,SQUARE-.421,'343f41','slate')
    for j,(point,theta,length) in enumerate(edges(p)):
        f=Elevation(w,point,theta,length,clip=False)
        x=length*.5
        u,v=uv(f.at(x))
        a=atan2(v-CY,u-CX)%tau
        if a>5.049:
            f.band(2.827,0,4.173,.29,'afa99e','stone')
            continue
        if .175<a<2.24:
            f.band(2.69,0,3.734,.213,'87847e','stone')
            continue
        if 2.22<a<3.26:
            # Living Area 15. Full-height glazing under a deep charcoal header.
            f.glass(x,2.036,.117,length+.006,2.378,1,'39504e' if j%3 else '455c5a',.045)
            f.band(.899,.165,.125,.146,'424744','metal')
            f.band(3.836,.097,1.277,.286,'454346','metal')
            f.box(.012,2.066,.196,.067,2.474,.122,'252425','metal')
            f.band(1.949,.182,.113,.022,'c2cac0','mark',1)
            for k in range(8):
                f.box((k+.5)*length/8,1.948,.198,.054,.032,.012,'167057' if k%2 else 'c05436','mark',1)
            continue
        f.band(LOW+.1,.068,.194,.195,'777c7c','stone')
        f.glass(x,2.801,.059,length-.013,3.609,1,'405c65' if j%3 else '4c686d',.038)
        f.band(4.302,.121,.511,.166,'646867','metal')
        f.band(4.051,.22,.048,.117,'b4bab7','metal')
        f.band(1.037,.194,.071,.091,'8a8e8d','metal')
        f.box(.023,2.746,.139,.068,3.814,.18,'6d767a','metal')
        f.box(.019,2.74,.241,.035,3.78,.051,'bcc1ba','metal',1)
        if 2.48<a<4.83:
            f.box(x,3.064,.124,.59,.239,.018,'3479a3','mark',1)
            f.box(x-.148,3.067,.135,.207,.021,.011,'cfebef','mark',1)
            f.band(1.818,.123,.039,.021,'7095a0','mark',1)
        if j%6 in (2,3):
            f.band(3.381,.177,.061,.111,'9da4a5','metal')
            f.box(.124 if j%6==2 else length-.124,2.096,.268,.044,.732,.063,'ccd1cd','metal')
    for a in (2.212,2.561,2.986,3.341,3.872,4.323,4.773):
        pt=at(*polar(8.286,a))
        w.pole(pt,4.627,4.713,.111,'ffe6af','lamp',1)


def roof(w):
    g=circle(R)
    # Clear landing across the semicircular timber bench. Narrow runs of
    # the grey and cream granite from the adjacent concourse continue here.
    w.slab(g,SQUARE-.458,SQUARE-.06,'e3e3df','frame')
    w.slab(g.buffer(-.037),SQUARE-.071,SQUARE+.004,PAVERS,'paving')
    surface(w,g,SQUARE,True)
    band=pad(CX-2.327,CX+R+.11,CY-R-.4,CY+R+.4).intersection(circle(R-.738))
    axis=pad(CX-R-.21,CX+2.286,CY-1.941,CY+1.941)
    w.slab(band,SQUARE,SQUARE+.055,'b5725c','timber')
    for j in range(78):
        x=CX-2.29+j*.137
        w.slab(pad(x,x+.007,CY-R,CY+R).intersection(band),SQUARE+.054,SQUARE+.061,'754e40','timber',1)
    for j in (-1,1):
        y=CY+j*4.187
        strip=g.intersection(pad(CX-R,CX-2.327,y-.739,y+.739))
        w.slab(strip,SQUARE,SQUARE+.026,'a4a4a0','paving')
    cross=axis.intersection(circle(R-.209))
    w.slab(cross,SQUARE+.003,SQUARE+.081,'a3a3a1','paving')
    for i in range(13):
        x=CX+2.279-.85*i
        w.slab(pad(x,x+.012,CY-1.944,CY+1.944).intersection(cross),SQUARE+.076,SQUARE+.087,'797d7e','metal',1)
    for i in range(1,5):
        y=CY-1.94+.777*i
        w.slab(pad(CX-R,CX+2.299,y,y+.012).intersection(cross),SQUARE+.076,SQUARE+.087,'797d7e','metal',1)
    seat=circle(7.86).difference(circle(6.929)).intersection(pad(CX-2.318,CX+R,CY-R,CY+R))
    w.slab(seat,SQUARE+.028,SQUARE+.49,'94553e','timber')
    w.slab(seat.buffer(.044,quad_segs=2),SQUARE+.481,SQUARE+.578,'b56c51','timber')
    add_walls(w,[(seat,SQUARE,SQUARE+.58)])
    for a in range(35):
        angle=-1.857+a*.109
        w.bar((*at(*polar(6.898,angle)),SQUARE+.577),(*at(*polar(7.891,angle)),SQUARE+.577),.016,.009,'864938','timber',1)
    for i in range(3):
        line=circle(7.138+i*.256).exterior.intersection(seat)
        w.slab(line.buffer(.007),SQUARE+.574,SQUARE+.581,'783f2e','timber',1)
    edge=[polar(R-.106,2.172+(tau-.013-2.172)*i/34)for i in range(35)]
    safety(w,edge,fascia=False)
    for start,end in zip(edge,edge[1:]):
        p,q=at(*start),at(*end)
        w.bar((*p,SQUARE-.317),(*q,SQUARE-.317),.274,.608,'b3b6b4','metal')
        w.bar((*p,SQUARE-.049),(*q,SQUARE-.049),.289,.071,'e5e2dc','frame')
    funnel_lamp(w,at(*polar(8.166,2.289)),SQUARE)
    funnel_lamp(w,at(*polar(8.156,-.083)),SQUARE)


def outside(t):
    if t>=.66:return OUTSIDE
    u=max(0,.66-t)/2.66
    return OUTSIDE+1.81*u*u if u<1 else 17.4+(-2.-t)*1.21


def section(t,T,l,r):
    return Polygon([corner(l(t),t),corner(r(t),t),corner(r(T),T),corner(l(T),T)])


def quay(w,p,t):
    shopfront(w,p)
    roof(w)
    cafe(w)
    convenience(w)
    from .terrace_planting import planted_steps
    w.shop_cheek=planted_steps(w)


def cafe(w):
    """Glazed entry around a short, dark louvred utility bay."""
    from .trees import shrub
    # The front of a tangent sign faces outwards at the middle of its run.
    def tangent(angle,radius,span):
        a=AXIS-angle+pi/2
        return Elevation(w,shift(at(*polar(radius,angle)),a,-span*.5),a,span,clip=False)
    centre=-2.461
    f=tangent(centre,8.107,3.451)
    f.glass(1.726,2.38,0,3.441,2.912,4,'3a5863',.064)
    for x in (.091,1.626,1.844,3.36):
        f.box(x,2.241,.148,.035,1.476,.077,'ceb480','metal')
    for x in (.093,3.366):
        f.box(x,2.57,.061,.083,3.785,.161,'949593','metal')
    f.box(1.727,3.848,.229,3.566,.934,.608,'eee9dc','frame')
    f.box(1.726,3.788,.554,2.967,.404,.149,'342f2f','surface')
    f.sign('FOR YOU',3.793,.689,1.741,.343,'f7e6ce',1.041)
    f.sign('浮屿',3.773,.689, .392,.184,'f3dfc8',2.208)
    for j in range(14):
        a=-1.278-.086*j
        g=tangent(a,8.622,.771)
        g.band(4.826,.118,.623,.344,'e3e2d8','frame')
        g.band(4.475,.241,.116,.491,'f4efe2','frame')
    # The raised letters on the lake-facing rim are over the shop sign.
    for j in range(5):
        g=tangent(-1.484-.108*j,8.021,.903)
        g.band(2.693,.263,3.902,.547,'313636','screen')
        for x in (.027,.862):
            g.box(x,2.643,.576,.063,3.977,.094,'545b61','metal')
        for k in range(29):
            g.band(.963+.123*k,.583,.041,.166,'565e65','metal')
        g.band(4.491,.485,.091,.621,'d0cebd','metal')
    a,b=-2.069,-1.29
    pts=[polar(8.31,a+(b-a)*i/12) for i in range(13)]
    box=shape(*pts,*[polar(9.37,a+(b-a)*i/12)for i in reversed(range(13))])
    w.slab(box,LOW-.096,LOW+.219,'b9b1a7','stone')
    w.slab(box.buffer(-.083),LOW+.214,LOW+.239,'52402e','surface')
    for j in range(40):
        p=at(*polar(8.827+(j%2)*.262,a+.017+(b-a)*j/42))
        shrub(w,p,.337,LOW+.171,'436934' if j%7<5 else '7c484f',width=.56,lod=1)
    for a in (centre-.189,centre+.19):
        g=tangent(a,9.03,.478)
        g.box(.224,1.46,0,.377,1.221,.127,'4b514f','metal')
        g.box(.224,1.733,.071,.353,.648,.043,'508d91','mark')
        g.box(.224,.855,0,.459,.083,.431,'7c7d78','metal')
    for a in (centre+.53,centre+.41):
        g=tangent(a,8.563,1.021)
        g.band(LOW+.056,.211,.117,1.626,'454848','screen')
    structure=LineString([at(*polar(8.367,a))for a in (-1.424,-1.731,-2.011)]).buffer(.463,cap_style=2)
    add_walls(w,[(structure,LOW,4.47)])


def convenience(w):
    """Curved west shop in Living Area 15. Adjacent tenants have changed over time."""
    def face(a,r,l):
        angle=AXIS-a+pi/2
        return Elevation(w,shift(at(*polar(r,a)),angle,-l/2),angle,l,clip=False)
    def seven(f,z,d,h):
        f.box(.5*f.l,z,d,.923*h,h,.044,'faf5e6','frame')
        f.box(.5*f.l-.056*h,z+.303*h,d+.037,.596*h,.156*h,.051,'ee571b','surface')
        f.brace(.5*f.l+.207*h,z+.365*h,.5*f.l-.048*h,z+.01*h,d+.068,.189*h,.044,'c71f1b')
        f.box(.5*f.l-.051*h,z-.197*h,d+.07,.157*h,.351*h,.056,'cf2414','surface')
        f.box(.5*f.l,z-.038*h,d+.11,.634*h,.168*h,.021,'faf6ed','surface')
        f.sign('ELEVEN',z-.029*h,d+.129,.609*h,.157*h,'006648')
    # A row of short curved modules carries the tricolour, the projecting
    # blade faces down the footpath. Both signs share a higher concrete ring.
    a=2.505
    for j in range(-7,8):
        f=face(a+j*.042,8.264,.357)
        f.band(3.864,0,.842,.17,'eee7d9','frame')
        if abs(j)>1:
            for h,t,col in ((.294,.119,'f05b23'),(0,.185,'00734d'),(-.288,.136,'cd1820')):
                f.band(3.864+h,.089,t,.038,col,'surface')
        g=face(a+j*.053,8.616,.472)
        g.band(4.808,.098,.632,.341,'c1b7a2','stone')
        g.band(4.498,.068,.058,.371,'b9ad97','stone')
        if j%2==0:g.box(.23,4.464,-.084,.074,.021,.088,'fff2cd','lamp',1)
    seven(face(a,8.395,.814),3.873,0,.791)
    for j,(s,dx,width) in enumerate(zip('FORYOU浮屿',[-1.082,-.726,-.341,.14,.507,.921,1.342,1.586],[.282,.381,.337,.385,.387,.354,.212,.211])):
        g=face(a+.022-dx/8.85,8.966,width*1.256)
        g.sign(s,4.841 if j<6 else 4.75,0,width,.478 if j<6 else .236,'ffdec1')
    # Brackets at the far mullion, painted rim and a back-to-back blade.
    g=face(2.883,8.139,1.054)
    for z in (3.358,3.969):
        g.box(.527,z,.659,.057,.055,1.404,'6f7370','metal')
    for s in [-1,1]:
        a=g.a+s*pi/2
        p=g.at(.527,1.64)
        blade=Elevation(w,shift(p,a,-.43),a,.86,clip=False)
        blade.band(3.681,.043,.848,.127,'126451','metal')
        seven(blade,3.681,.112,.777)
    decal=face(2.663,8.164,.529)
    seven(decal,2.488,.013,.538)
    # The waterside footpath has its own small conical light.
    funnel_lamp(w,at(*polar(10.294,3.031)),LOW+.017)
