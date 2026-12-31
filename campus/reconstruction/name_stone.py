"""South gate name stone, shallow basin and hydrangea border.

Set out in the plane of the front elevation. The stone leans back towards
the lodge. The measurements include the visible depth of the two rows
of letters as estimated from their shadows in the gallery photograph.
"""
from math import cos,sin,tau
from random import Random
from shapely.geometry import Point,Polygon
from .catalogue import read
from .plaza import relief
from .model import shift,shade
from .trees import shrub
from .circulation import add_walls
from .square import surface

# Offsets measured on the rectified elevation from top to bottom.
# Both ends of each slip are visible as a highlight and a cast shadow.
SLIPS=(
    ((576,736),(832,992)),
    ((226,353),(448,606)),
    ((172,365),(811,942)),
    ((297,458),),(),(),
    ((456,649),),
    ((552,720),(940,1104)),
    ((197,326),(424,585)),
    ((163,361),(811,943)),
    ((295,455),(683,846)),
    ((585,714),)
)

def masonry(w,p,a):
    rng=Random(681)
    top,bottom=2.18,.216
    lean=.406/(top-bottom)
    def toe(z):return -.665+(z-top)*lean
    def vertex(x,y,z):return (*shift(p,a,x,toe(z)+y),z)
    def course(x,X,z,t,depth,col,back=.075,shrink=0):
        v=[vertex(x,-depth,z),vertex(X,-depth,z),vertex(X-shrink,-depth,t),vertex(x+shrink,-depth,t)]
        r=[vertex(x,back,z),vertex(X,back,z),vertex(X-shrink,back,t),vertex(x+shrink,back,t)]
        w.face(v,col,'surface')
        w.face(r[::-1],col,'surface')
        for i in range(4):
            j=(i+1)%4
            w.face([v[i],r[i],r[j],v[j]],shade(col,(.744,.928,1.029,.869)[i]),'surface')
    # Plain returns close the two ends. A recessed core remains visible
    # at the narrow joints instead of letting daylight through them.
    course(-4.458,4.458,bottom,top,-.018,'c8c5bc',1.352,.046)
    for i,panels in enumerate(SLIPS):
        high=top-i*(top-bottom)/12
        low=high-(top-bottom)/12
        span=4.426+(i+1)*.0037
        joints=[-span]
        while joints[-1]<span-.006:
            dx=rng.uniform(.897,1.756)
            joints.append(span if span-joints[-1]-dx<.58 else joints[-1]+dx)
        for x,X in zip(joints,joints[1:]):
            course(x+.002,X-.002,low+.0018,high-.0018,0.,shade('eae6e0',rng.uniform(.975,1.014)))
        for x,X in panels:
            left=(x-650)/125
            right=(X-650)/125
            t=high-.005
            b=low+.002 if i!=6 else low-.106
            course(left-.004,right+.004,b,t,.052,'c3ccd6')
            course(left+.006,right-.006,b+.009,t-.004,.057,'d2d9dd')
    # The two rows read 北师香港浸会大学 / BEIJING NORMAL-HONG KONG BAPTIST UNIVERSITY.
    # Each stroke is attached to the sloping wall, including the side faces
    # and open counters, so the silhouette holds in the oblique view too.
    rows=read('evidence/comparisons/gate-elevation.json')['relief']
    for key,polygons in rows.items():
        depth=.125 if key=='upper' else .109
        origin=shift(p,a,0,toe(0)-depth*.5+.002)
        for loops in polygons:
            rings=[[(x*.001,h*.001) for x,h in ring] for ring in loops]
            stroke=Polygon(rings[0],rings[1:])
            relief(w,origin,a,0,stroke,depth,'005ac1','surface',lean,'143f82')
    add_walls(w,[(Polygon([shift(p,a,x,y) for x,y in
                   [(-4.464,-1.092),(4.464,-1.092),(4.464,.662),(-4.464,.662)]]),.145,top)])


def basin(w,p,a):
    def at(x,y):return shift(p,a,x,y)
    def rect(x,X,y,Y):
        return Polygon([at(x,y),at(X,y),at(X,Y),at(x,Y)])
    rim=Polygon([at(x,y)for x,y in [(-3.553,-7.317),(3.752,-7.317),
           (4.554,-1.429),(4.576,.768),(-4.59,.768),(-4.591,-1.402)]])
    rim=rim.buffer(-.427).buffer(.427,quad_segs=12)
    w.slab(rim,.091,.261,'d2d3cf','surface')
    inner=rim.buffer(-.121)
    w.slab(inner,.259,.271,'737c86','surface')
    for i in range(10):
        for j in range(12):
            x=-4.992+j*.843
            y=-7.216+i*.801
            tile=rect(x+.004,x+.839,y+.004,y+.797).intersection(inner)
            w.slab(tile,.271,.275,shade('929da6',1+sin(i*3.42+j)*.057),'surface',1)
    surface(w,rim,.273)
    # Dark stone and a polished top. The sides flare slightly at the toe.
    lower=rect(-3.37,3.37,-3.509,-.894)
    upper=rect(-3.082,3.082,-3.214,-1.278)
    w.slab(lower.buffer(.121),.246,.301,'393b3b','slate')
    for i in range(4):
        u,v=lower.exterior.coords[i:i+2]
        q,r=upper.exterior.coords[i:i+2]
        w.face([(*u,.301),(*v,.301),(*r,.447),(*q,.447)],'353638','stone')
    w.slab(upper,.435,.453,'65737b','metal')
    w.rim(upper,.452,.459,.033,'737577','surface')
    for side in (-1,1):
        w.box(at(side*3.472,-2.26),.321,.138,2.499,.054,'3e3c39',a,'screen')
    flowers(w,p,a,inner)
    add_walls(w,[(inner.intersection(rect(-4.72,4.72,-5.511,-.896)),.166,.796)])


def flowers(w,p,a,inner):
    rng=Random(74531)
    def at(x,y):return shift(p,a,x,y)
    beds=Polygon([at(x,y)for x,y in ((-4.1,-5.43),(4.14,-5.43),
      (4.57,-.876),(3.444,-.876),(3.418,-3.947),(-3.423,-3.947),(-3.496,-.876),(-4.573,-.876))])
    beds=beds.intersection(inner.buffer(-.037))
    w.slab(beds,.253,.315,'493f2d','surface')
    w.rim(beds,.311,.349,.048,'343329','metal')
    # Pool of dark leaf clusters under lighter, irregular heads. Use
    # groups of related hues along the planting rather than a polka dot mix.
    for i in range(956):
        x=rng.uniform(-4.52,4.51)
        y=rng.uniform(-5.437,-.913)
        q=at(x,y)
        if not beds.contains(Point(q)):continue
        side=y>-3.97
        height=rng.uniform(.151,.288)+(.119 if side else .053*max(0,1-abs(y+4.557)))
        if y<-5.211:height*=.68
        for j in range(3):
            leaf=rng.choice(('749832','8ca735','a0af3f','567b21','608b32','87a426','3d6a24'))
            pt=shift(q,rng.random()*tau,rng.uniform(.021,.139))
            shrub(w,pt,height*rng.uniform(.83,1.11),.298,leaf,width=.267,lod=0)
        hue=sin(6.261*x+3.1*y)+cos(4.731*y-3.446*x)+rng.uniform(-.93,.933)
        color=rng.choice(('7284d6','7c6ccb','a7afff','618bea')) if hue<-.77 else rng.choice(
               ('ef88bc','ea9ed7','e3b8d9','d94e90','ff83b1','dd66bd','f9b4cc'))
        if rng.random()<.08:color='eae9dd'
        head=rng.uniform(.093,.16)
        for j in range(4):
            r=shift(q,2.4*j,rng.uniform(.01,.079))
            h=height+.311+rng.uniform(-.056,.037)
            w.item('petals',r,h,head*1.26,head*1.15,head*.846,shade(color,rng.uniform(.94,1.128)),
                   rng.random()*tau,'foliage',1 if j>1 else 0)
