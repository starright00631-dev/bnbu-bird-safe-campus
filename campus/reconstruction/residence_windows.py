"""Road faces in BNBU Living Area 17 and 19, and the return in 22.

The continuous wall behind the projecting boxes has three types of bay.
The glazed rooms stand well forward of the small open laundry balconies.
The third type is a floor-height metal grille, often behind a frame edge.
Only the relative spacing and visible patterns are recoverable here.
"""
from .facade import Elevation
from .model import shade

WHITE='e9e7dd'
WARM='c7864c'
BLUE='336e94'
YELLOW='d8b854'
GREEN='90ae5e'

def grille(f,start,stop,z,h,depth,pale):
    x=(start+stop)/2
    w=stop-start
    f.box(x,z,depth-.032,w,h,.132,'544f48' if not pale else '74726c','screen')
    for u in (start+.021,stop-.021):
        f.box(u,z,depth+.033,.052,h,.125,'565759','metal')
    for i in range(26):
        f.box(x,z+h*((i+.5)/26-.5),depth+.064,w-.064,.043,.062,
              'b7b3a9' if pale else '888681','metal',1)


def room(f,start,stop,z,h,depth,tone,divider=True):
    w=stop-start
    x=(start+stop)/2
    f.glass(x,z,depth-.083,w,h,max(2,round(w/.91)),tone,.062)
    f.box(x,z-h*.153,depth+.002,w,.057,.062,'596667','metal')
    if divider:
        for i in (-1,1):
            f.box(x+w*.386*i,z,depth+.036,.027,h,.042,'525a60','metal',1)
        f.box(x,z+h*.363,depth+.015,w,.06,.104,'596367','metal',1)
    f.box(x,z-h*.5,depth+.031,w,.079,.276,'bdb6a7','frame')


def laundry(f,start,stop,z,h,k):
    w=stop-start
    x=(start+stop)/2
    f.box(x,z,.294,w,h,.114,'c2b7a3','stone')
    f.glass(x-w*.177,z+.048,.372,w*.552,h-.13,2,'526467')
    for s in (-1,1):
        f.box(x+(w-.069)*s*.5,z,.89,.087,h,1.18,'dbd2ba','frame')
    f.box(x,z-h*.487,.942,w,.137,1.253,'afaa9c','stone')
    f.box(x,z-h*.342,1.47,w,.294*h,.098,'706e67','stone')
    f.box(x,z-h*.195,1.49,w,.084,.148,'c4b9a6','metal')
    f.box(x,z+h*.344,.987,w,.037,.049,'95958c','metal',1)
    if k%3:
        # A few light and dark fabrics on the drying rail between the bays.
        for i in range(2+k%3):
            cx=x-w*.26+i*.162
            tint=('eee6d2','545a64','7e999d','d9b4aa','b9ada1')[(i+2*k)%5]
            f.box(cx,z+h*.325,1.003,.016,.14,.02,'918578','metal',1)
            f.box(cx,z+h*.206,.994+.026*i,.258,.486+.086*((i+k)%3),.059,tint,'fabric',1)
    else:
        f.box(x+w*.22,z-.254,.771,.623,.553,.683,'bbb8a8','hvac',1)


def road_face(f,b,t,n,rows):
    """Horizontal spans of the glazing and surrounds remain independent.

    Each room pair has a common vent or a short drying balcony. A surround
    can enclose part of the next pair, particularly on alternating storeys.
    """
    from .residence_fronts import surrounds
    key=f.w.key
    street=key=='V22'
    # Along the street the last bays tuck immediately into the V22 tower.
    # At V18 the last divider in the long superframe is ochre.
    count={'V22':5,'V20':5,'V18':6}[key] if f.l<47 else 7
    step=f.l/count
    h=(t-b)/n
    for k,row in enumerate(rows[:n]):
        z=b+h*(k+.5)
        f.band(z,.114,h,.249,'9b9589','stone')
        f.band(z-.431*h,.594,.152*h,1.218,'78716a','slate')
        f.band(z+.425*h,.601,.156*h,1.231,'716b66','slate')
        f.band(z-.329*h,1.171,.17,.091,'bf935b','brick')
        f.band(z+.346*h,1.142,.168,.152,'b0a294','stone')
        # Visible service bays line up vertically even where the frames
        # alternate. Use a pair of windows either side of each vent.
        for j in range(count):
            start=step*j
            end=start+step
            x=start+step*.479
            vent=min(.952,step*.167)
            left=x-vent*.5
            right=x+vent*.5
            full=street and j>=count-1
            curtain=('5d8080','68847f','708987','627e81','747e7f')[(j+3*k)%5]
            for u in (start+.043,end-.043):
                f.box(u,z,.849,.083,h*.757,1.31,'a69b88','stone')
            room(f,start+.076,left-.039,z,h*.719,1.366,curtain)
            grille(f,left,right,z,h*.746,1.344,key=='V18')
            if full or (j+k)%4==2:
                room(f,right+.047,end-.072,z,h*.722,1.356,curtain)
            else:
                laundry(f,right+.041,end-.035,z,h*.738,j*7+k)
        # Colored linings at the recessed ends. The frame itself stays
        # white except on the whole ochre boxes.
        for i,(u,v,m) in enumerate(row):
            if m=='O':continue
            lining=BLUE if street else (GREEN if key=='V20' else YELLOW)
            if street and m!='B':continue
            if not street and (i+k)%3==2:continue
            side=1 if street else -1
            pos=f.l*((v if street else u)*.001)-side*.229
            f.box(pos,z,1.637,.049,h*.801,.573,lining,'frame')
            f.box(f.l*(v+u)*.0005,z+h*.382,1.667,f.l*(v-u)*.001-.447,.038,.498,lining,'frame')
        surrounds(f,z,h,row,step,WARM)


def west_gable(f,t,n):
    """V20 seen behind V22 in Living Area 17. The louvres face downhill."""
    l=f.l
    h=t/n
    f.band(t*.5,.174,t,.386,'ece8dd','frame')
    width=l*.617
    x=l-width*.5-.187
    f.box(x,t*.5,.501,width,t,.646,'7c7975','slate')
    for k in range(n):
        z=h*(k+.529)
        f.band(k*h+.026,.403,.034,.071,'a5a397','metal')
        f.box(x,k*h+.083,.868,width,.104,.138,'636462','metal')
        f.glass(x-width*.363,z,.863,1.871,1.426,2,'647575',.064)
        f.box(x-width*.363,z+.713,.962,2.031,.073,.214,'69635d','metal')
    for j in range(74):
        u=x-width/2+width*(j+.5)/74
        if x-width*.363-1.017<u<x-width*.363+1.017:continue
        f.box(u,t*.5,.889,.041,t,.132,'aaa6a2','metal',1)
    f.box(l-width-.343,t*.5+.463,.654,.281,t+.957,1.367,WHITE,'frame')
    f.box(x,t+1.206,-.637,width+.964,.302,3.714,WHITE,'frame')
    f.box(l*.193,t+.624,.127,l*.386,1.134,.429,'e6e4df','frame')


def terrace(f,t):
    """Green glass guard at V18 with a separate open solar canopy behind."""
    from .teaching_roofs import array
    side=f.a>1.
    start=.604
    end=f.l-.512
    f.band(t+.137,.714,.289,1.747,WHITE,'frame')
    f.band(t+.291,.652,.092,1.727,'bebcb6','metal')
    steps=round((end-start)/1.734)
    dx=(end-start)/steps
    for j in range(steps):
        x=start+dx*(j+.5)
        f.box(x,t+.834,.917,dx-.021,1.038,.04,'608e85','balustrade')
        f.box(x-dx/2,t+.827,.932,.057,1.116,.075,'546360','metal')
    f.band(t+1.367,.938,.06,.086,'495653','metal')
    # Long cantilever on the return, short return behind the stair.
    if side:
        lo=-.834
        hi=end+.276
    else:
        lo=f.l-6.711
        hi=f.l-.013
    f.box((lo+hi)*.5,t+2.918,-2.113,hi-lo,.365,5.287,WHITE,'frame')
    n=max(1,round((hi-lo)/5.234))
    for j in range(n):
        u=lo+(hi-lo)*j/n+.193
        f.box(u,t+1.405,-1.216,.499,2.859,.599,'d1cdc4','stone')
        f.box(u,t+1.405,-4.07,.467,2.859,.599,'bfbcb3','stone')
        if side:
            a=u+.396
            b=lo+(hi-lo)*(j+1)/n-.174
            array(f,a,b,-2.764,2.356,t+3.066,.099)
    if not side:
        f.box(f.l-1.046,t+1.301,.809,1.846,3.286,1.891,WHITE,'frame')
