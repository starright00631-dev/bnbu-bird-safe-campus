"""Asymmetric stone stairs, blue seats and newly staked trees beside the café."""
from math import cos,sin,tau,atan2,dist,ceil,sqrt,pi
from random import Random
import shapely
from shapely.geometry import LineString,Polygon,Point
from .trees import shrub
from .circulation import add_walls
from .model import shift,shade
from .plaza import relief
from .quayside import (Q, SQUARE, LOW, START, LAND, CROSS, BREAK, TURN, END, LEVEL1, LEVEL2,
                       st,corner,section,outside,circle,AXIS,R,surface)

BLUE='0084ac'
DIRECTION=AXIS+.654+pi
BASE='d0cdc6'


def at(s,t):
    return corner(s,t)


def box(w,s,t,z,l,d,h,col,finish='stone',lod=0):
    w.box(at(s,t),z,l,d,h,col,DIRECTION,finish,lod)


def young_tree(w,s,t,z,h,pink):
    """Sparse newly planted trees, with three brown props and a tie at the fork."""
    rng=Random(round(37*s+t))
    p=at(s,t)
    bark='6e584c'
    w.pole(p,z-.066,z+h*.437,.057,bark,'bark')
    high=z+1.334
    w.pole(p,high-.081,high+.064,.078,'ac922f','metal')
    for i in range(3):
        q=shift(p,i*tau/3+.591,.678)
        w.bar((*q,z),(*p,high),.043,.049,'917359','timber')
    for j in range(6):
        ang=j*2.397
        q=shift(p,ang,rng.uniform(.351,.973))
        b=z+rng.uniform(.548,.781)*h
        w.bar((*p,z+h*.402),(*q,b),.046,.053,bark,'bark')
        for i in range(4):
            u=ang+rng.uniform(-1.338,1.531)
            r=shift(q,u,rng.uniform(.147,.678))
            v=b+rng.uniform(.107,.252)*h
            w.bar((*q,b),(*r,v),.023,.022,'705644','bark',1)
            if pink and rng.random()<.62:
                w.item('blossoms',r,v,.693,.594,.458,rng.choice(('cf5687','964576','da6289')),
                       u,'leaves',1)
            else:
                w.item('stand',r,v,.803,.714,.557,rng.choice(('789843','607636','7e8c3a','567d37')),
                       u,'leaves',1)
    w.trees.append([round(p[0],2),round(p[1],2),round(z,2),round(h,1),2.66,'blossom' if pink else 'slim'])


def planter(w,geometry,z,rng,accent=False):
    if geometry.is_empty or geometry.area<.05:return
    g=geometry.buffer(-.065,quad_segs=4).buffer(.064,quad_segs=6)
    if g.is_empty:return
    w.slab(g,LOW-.047,z-.045,'d8d5cf','stone')
    w.slab(g,z-.046,z,'e5e0d5','stone')
    w.slab(g.buffer(-.081),z,z+.023,'564536','surface')
    add_walls(w,[(g,LOW,z+.243)])
    for i in range(ceil(g.area*14)):
        x,y,X,Y=g.bounds
        p=(rng.uniform(x,X),rng.uniform(y,Y))
        if not g.contains(Point(p)):continue
        if i%3==1:
            w.item('tuft',p,z-.072,.47,.411,rng.uniform(.295,.541),'617f39',
                   i*2.4,'leaves',1)
        else:
            col=rng.choice(('753c5d','8a405e','654e5d')) if accent else rng.choice(('487039','60782c','6e932b','375e26'))
            shrub(w,p,rng.uniform(.179,.431),z-.014,col,width=.484,lod=1)


def strip(a,b):
    return lambda t:a+(b-a)*(t-START)/(LAND-START)


def flight(w,l,r,t,T,z,Z,n):
    dt=(T-t)/n
    for i in range(n):
        u=t+i*dt
        h=z+(Z-z)*(i+1)/n
        g=section(u,u+dt+.001,l,r)
        w.slab(g,LOW-.048,h-.04,'aaa7a0','stone')
        w.slab(g,h-.045,h,shade('d2d0cb',1-.013*(i%3)),'paving')
        w.slab(section(u,u+.056,l,r),h-.04,h+.007,'ebe8df','frame')
        for d in (.058,.084,.11):
            w.slab(section(u+d,u+d+.007,l,r),h,h+.004,'8d8a83','metal',1)
        # The navigation profile follows the sweep through the centre of
        # each bay. The outer parts take their height from the treads.
        surface(w,g,h)
        for k in (1,2):
            s=l(u)+(r(u)-l(u))*k/3
            w.bar((*at(s,u),h+.001),(*at(s,u+dt),h+.001),.009,.008,'868683','metal',1)
    p=at(.5*(l(t)+r(t)),t)
    q=at(.5*(l(T)+r(T)),T)
    width=min(r(t)-l(t),r(T)-l(T))
    skew=(T-t)/dist(p,q)
    w.access.setdefault('stairs',[]).append([list(p),list(q),z,Z,width*skew*.949])


def blue_seat(w,s,t,z):
    # Two semicircular faces straddle the plank, with a thin blue shelf
    # between the halves. The mounting plates remain visible at eye height.
    q=at(s,t)
    for k in (0,1):
        pts=[(.302*cos((j/16+k)*pi),.302*sin((j/16+k)*pi))for j in range(17)]
        relief(w,q,DIRECTION,z+(.03 if k==0 else -.042),Polygon(pts),.065,BLUE,'surface')
    box(w,s,t-.145,z,.657,.46,.054,'0495b4','surface')
    box(w,s,t-.152,z+.025,.641,.459,.021,'199cbe','surface')


def planted_steps(w):
    rng=Random(222)
    shell=circle(R+.004)
    def inner(t):return sqrt((R+.004)**2-t*t)-.026
    def end(t):return outside(t)-.016
    # Two lower aisles. The outer one angles in with the tapered cheek.
    left,right=strip(8.472,9.558),strip(11.384,12.413)
    seat,wide=strip(15.078,15.012),strip(18.543,15.351)
    edge=strip(21.249,17.861)
    flight(w,left,right,START,LAND,LOW,LEVEL1,12)
    flight(w,wide,edge,START,LAND,LOW,LEVEL1,12)
    for j in range(6):
        a=START+j*(LAND-START)/6
        b=a+(LAND-START)/6
        h=LOW+(LEVEL1-LOW)*(j+1)/6
        g=section(a,b,right,seat)
        w.slab(g,LOW-.08,h-.104,'d0c9bd','stone')
        w.slab(g,h-.12,h,'9e6550','timber')
        for k in range(5):
            u=a+.131*k
            w.slab(section(u,u+.009,right,seat),h,h+.004,'704331','timber',1)
        if j in (0,1,3,4):
            blue_seat(w,right(a)+(1.155 if j==1 else .361 if j==4 else 1.926),a-.036,h-.068)
    for n,l,r in ((4,inner,left),(4,seat,wide),(3,edge,end)):
        for j in range(n):
            a=START+j*(LAND-START)/n
            b=START+(j+1)*(LAND-START)/n
            h=LOW+(LEVEL1-LOW)*(j+1)/n
            g=section(a,b,l,r).difference(shell)
            planter(w,g,h,rng,j%3==0 and n!=3)
    young_tree(w,22.005,-6.761,LOW+.566,4.018,True)
    young_tree(w,18.922,-4.291,LEVEL1,3.327,False)
    young_tree(w,16.52,-6.228,LOW+.875,4.192,False)
    young_tree(w,7.519,-6.433,LOW+.887,3.744,True)
    # The main flight moves towards the drum after the break. One side
    # of the first landing has a pale counter above a turquoise divider.
    for a,b,h in ((LAND,CROSS,LEVEL1),(BREAK,TURN,LEVEL2)):
        landing=section(a,b,inner,end).difference(shell)
        w.slab(landing,LOW-.037,h,'dcd8d1','paving')
        surface(w,landing,h)
    box(w,13.536,-2.556,LEVEL1+.633,2.216,.052,.392,'188ca8','surface')
    box(w,13.531,-2.572,LEVEL1+.957,2.382,.549,.048,'b1a99c','metal')
    for u in (12.482,13.57,14.581):box(w,u,-2.573,LEVEL1+.457,.044,.057,.963,'87827b','metal')
    add_walls(w,[(section(-2.844,-2.282,lambda t:12.34,lambda t:14.69),LEVEL1,LEVEL1+.98)])
    for a,b,z,Z,n in ((CROSS,BREAK,LEVEL1,LEVEL2,8),(TURN,END,LEVEL2,SQUARE,10)):
        def l(t):return 10.11
        def r(t):return 13.893
        flight(w,l,r,a,b,z,Z,n)
        for lo,hi in ((inner,l),(r,end)):
            for j in range(4):
                u=a+(b-a)*j/4
                v=a+(b-a)*(j+1)/4
                g=section(u,v,lo,hi).difference(shell)
                h=z+(Z-z)*(j+1)/4
                if a==CROSS and lo==r and j<3:
                    w.slab(g,LOW-.065,h-.063,BASE,'stone')
                    w.slab(g,h-.068,h,'a86f53','timber')
                    blue_seat(w,14.29,u-.066,h-.075)
                else:planter(w,g,h,rng,j==2)
    young_tree(w,9.096,-1.314,LEVEL1+.637,3.58,True)
    young_tree(w,14.738,2.57,LEVEL2+.349,3.73,False)
    # The curved side masks the area under the upper promenade.
    stations=(START,-2.,*[-2.+2.66*i/8 for i in range(1,9)],END)
    line=[st(outside(t)+.051,t)for t in stations]
    wall=LineString([corner(outside(t)+.051,t)for t in stations])
    side=wall.buffer(.141,cap_style=2)
    w.slab(side,LOW,SQUARE-.038,'dfded9','frame')
    add_walls(w,[(side,LOW,SQUARE-.05)])
    return line
