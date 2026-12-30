"""The through paths in Ren Ai House and Du Xing House.

The bends of ways 1593947985, 1593947990 and 1593947989 are distinct.
They determine which ground floor areas need to be open. The section of
each pier, soffit detail and recess depth are estimates. The rooms beside
the walkway remain closed.
"""
from math import atan2,ceil,dist
import shapely
from shapely.geometry import Point, LineString

from .model import edges,parts,shift
from .catalogue import WAYS
from .circulation import add_walls
from .facade import Elevation, WHITE
from .court_wings import rect
from .residence_fronts import front

OPEN_HOUSES=('V17','V20')


def hall(w,p,b,t,n):
    f=front(w,p)
    h=(t-b)/n
    top=b+h-.158
    if w.key=='V20':
        # The route jogs to the right inside the undercroft, then turns
        # towards the next court. The return is narrower than the mouth.
        left,right=.199*f.l,.588*f.l
        opening=rect(f,left,right,2.744,-7.88).union(rect(f,19.754,26.51,-5.162,-19.22))
        opening=opening.union(rect(f,28.,30.947,-2.783,-6.813))
        details(w,p,opening,f,b,top,left,right,7.88,
                [left,14.34,20.132,25.126,right],19.754,26.51)
        cut=opening
    else:
        # The lower arm crosses from the centre of the planted court up
        # to the rear path. The second cut runs east-west.
        left,right=29.081,45.602
        main=rect(f,left,right,2.951,-7.615).union(rect(f,34.756,41.359,-7.521,-19.457))
        wing=Elevation(w,(134.58,180.99),atan2(.31,16.11),16.11)
        across=rect(wing,-3.503,19.883,-3.426,3.426)
        cut=main.union(across)
        details(w,p,main,f,b,top,left,right,7.615,
                [left,33.632,36.367,42.403,right],34.756,41.359)
        lateral(w,p,across,wing,b,top)
    w.portals[w.key]=(cut,top)
    return [(p.difference(cut),b,top),(p,top,t)]


def block(f,x,d,b,t):
    rect1=rect(f,x-.294,x+.294,d-.425,d+.425)
    f.w.slab(rect1,b,t,'dcd9d1','frame')
    add_walls(f.w,[(rect1,b,t)])
    for y,h,mat in ((b+.209,.241,'89857f'),(t-.314,.397,'e4e1d9')):
        f.box(x,y,d,.627,h,.914,mat,'stone')
    f.box(x,b+.998,d+.432,.294,.301,.017,'a79564','metal',1)


def floor(w,shape,b,top):
    w.slab(shape,b+.017,b+.078,'a39d92','paving')
    w.slab(shape,top-.152,top,'cdcbc2','frame')
    w.exclusion.append(shape.buffer(.265))


def room(f,low,high,b,top,doors):
    l=high-low
    n=max(1,round(l/3.233))
    h=top-b
    z=b+h*.472
    f.box((low+high)/2,z,-.012,l,h*.955,.147,'56524d','slate')
    for j in range(n):
        x=low+l*(j+.5)/n
        door=doors and j==n//2
        f.glass(x,z,.117,l/n-.138,h-.507,2,'354849' if door else '476265',.06,True)
        f.box(x,b+.187,.155,l/n,.199,.079,'696969','metal')
        if door:
            for side in (-1,1):
                f.box(x+side*.106,b+1.138,.235,.038,.582,.046,'a8a7a1','metal',1)
                f.box(x+side*.106,b+1.142,.226,.061,.718,.046,'59564f','metal',1)
        else:
            f.box(x,b+.994,.176,l/n-.097,.237,.021,'a3997e','frame',1)
        f.box(x-l/(2*n),z,.171,.113,h-.173,.226,'5f605e','metal')
    f.box((low+high)/2,top-.302,.172,l,.321,.527,'807967','frame')


def details(w,p,opening,f,b,top,left,right,depth,pillars,a,c):
    cap=opening.intersection(p.buffer(1.566,join_style=2))
    floor(w,cap,b,top)
    m=(left+right)/2
    width=right-left
    # Soft grey ceiling panels and a lowered fascia over the front row.
    f.box(m,top-.243,1.25,width+.24,.383,.451,'eceae3','frame')
    f.box(m,top-.271,1.487,width+.173,.204,.042,'a99677','stone')
    for j,x in enumerate(pillars):
        block(f,x,.898,b,top)
        if j in (0,len(pillars)-1):block(f,x,-depth+.807,b,top)
        if j:
            span=x-pillars[j-1]
            for y in (-1.27,-5.155):
                f.box(x-span*.5,top-.181,y,1.318,.064,.202,'fff0ce','lamp',1)
            for k in range(1,5):
                f.box(x-span*k/5,top-.162,-3.083,.018,.021,8.612,'9b9892','frame',1)
    # Use the visible rear walls, leaving the middle clear all the way
    # through. One small lobby is recessed an extra bay.
    back=Elevation(w,f.at(0,-depth),f.a,f.l)
    room(back,left+.288,a,b,top,True)
    room(back,c,right,b,top,False)
    for u,sign in [(a,1),(c,-1)]:
        pos=f.at(u,-depth)
        g=Elevation(w,pos,f.a+sign*1.570796327,8.18)
        if sign<0:g=Elevation(w,f.at(u,-depth-8.18),g.a,8.18)
        room(g,0,8.093,b,top,False)
        for v in (1.097,6.689):
            block(f,u+sign*.241,-depth-v,b,top)
    for j in range(3):
        d=-depth-1.547-j*2.663
        f.box((a+c)/2,top-.184,d,1.196,.08,.134,'ffedd0','lamp',1)
        f.box((a+c)/2,top-.228,d-.745,c-a,.177,.196,'c2bdb4','frame')
    # Number and Chinese name on a small plaque between the entrance
    # piers, with a pair of returns to keep the lower level legible.
    panel=(pillars[2]+pillars[3])*.5
    f.box(panel,top-.373,1.552,3.684,.591,.136,'785d45','timber')
    f.sign(w.key+'   '+w.meta[w.key]['name'],top-.358,1.634,2.842,.389,'faf3de',panel)
    w.slab(rect(f,a+.722,c-.722,-depth+.527,-17.472),b+.073,b+.093,'b9b5ac','paving')
    for x in (a+.801,c-.801):
        f.box(x,b+.096,-(depth+17.2)*.5,.119,.022,17.2-depth,'726f68','paving',1)


def lateral(w,p,opening,f,b,top):
    floor(w,opening.intersection(p.buffer(1.885)),b,top)
    for s in (-1,1):
        f.box(8.05,top-.273,s*3.27,17.982,.273,.313,'ece8e2','frame')
        f.box(8.05,b+1.358,s*3.38,16.417,2.736,.106,'99836e','stone')
        for j in range(4):
            x=.067+5.314*j
            block(f,x,2.634*s,b,top)
            if j<3:
                f.box(x+2.62,b+.447,s*2.986,3.581,.131,.553,'97715a','timber')
                for r in (.329,.667):
                    f.box(x+5.31*r,b+.241,s*3.047,.221,.421,.417,'675749','frame')
                f.box(x+2.659,b+1.862,s*3.288,3.522,1.274,.098,'494643','screen')
        f.box(8.05,b+.091,s*1.889,18.752,.027,.156,'747066','paving')
    for i in range(6):
        f.box(1.29+i*2.703,top-.219,0,.157,.094,1.172,'fff4d5','lamp')
