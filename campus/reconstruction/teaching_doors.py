"""Recessed classroom pairs from BNBU's Teaching Buildings gallery.

The signs in the photograph identify two doors in T7. Only their relative
order is known. The placement on the fourth-floor gallery, dimensions and
repeat pattern are estimates. The cutbacks stop at the view through each
open leaf. They don't represent an interior plan or public circulation.
"""
from math import ceil, cos, pi, radians

import shapely
from .circulation import add_walls
from .court_wings import rect
from .facade import Elevation, pane_tint
from .model import edges, parts, shift

ENAMEL='e8b240'
EDGE='aa7124'
SILVER='c5c6bf'
PLASTER='edeae0'
FACE=.644
PIVOT=.215
JAMB=.746
LEAF=.738
HEIGHT=2.255
OPENING=.889
BACK_SPLIT={'T7':21.901,'T6':21.753,'T5':21.826}
PHOTO_BAY=(29.71,4.58)
ROOMS=('T7-404','T7-403')


def centres(mid,width):
    return (mid-width*.5-OPENING,mid+width*.5+OPENING)


def back_gallery(w,p):
    q,a,l=next(e for e in edges(next(parts(p.simplify(.15)))) if e[2]>58 and cos(e[1])<-.63)
    split=BACK_SPLIT[w.key]
    return Elevation(w,shift(q,a,split),a,l-split)


def upper_wall(w,p,bottom,top,floors):
    if w.key!='T7':
        return [(p,bottom,top)]
    f=back_gallery(w,p)
    z,cap=floors[2:4]
    cuts=[]
    for x in centres(*PHOTO_BAY):
        cuts.append(rect(f,x-1.64,x+1.64,.2,-2.01))
    return [(p,bottom,z),(p.difference(shapely.union_all(cuts)),z,cap-.43),(p,cap-.43,top)]


def lining(f,x,z,cap):
    # Dark interior return and threshold can be seen around the open leaf.
    # No furniture or room dimensions are inferred from the room numbers.
    h=cap-z-.43
    f.box(x,z+h/2,-1.99,3.27,h,.06,'585c5a','surface')
    f.box(x,z+.011,-.894,3.277,.032,2.202,'8c877d','stone')
    f.box(x,z+.092,-1.953,3.262,.14,.028,'494944','metal',1)
    for side in (-1,1):
        f.box(x+side*1.611,z+h/2,-.972,.064,h,2.034,'74756d','surface')
        f.box(x+side*1.214,z+h/2,.052,.891,h,.189,'c5beb0','surface')
    f.box(x,z+(h+HEIGHT)*.5,.052,1.546,h-HEIGHT,.189,'c5beb0','surface')


def panel(f,x,d,z,width,h):
    f.box(x,z,d,width,h,.053,ENAMEL,'surface')


def leaf(f,x,z,side,angle):
    """The leaf, vision light, beading and lock all rotate about one jamb."""
    horizontal=f.a+side*radians(angle)
    hinge=f.at(x+side*JAMB,PIVOT)
    start=shift(hinge,horizontal,-LEAF) if side>0 else hinge
    g=Elevation(f.w,start,horizontal,LEAF,z,clip=False)
    # Four solid rails around an actual opening. The inset pane is narrower
    # than a mullion module and the stop is painted rather than aluminium.
    c=LEAF*.5-side*.033
    light=.168
    sill,head=.849,2.061
    left,right=c-light*.5,c+light*.5
    panel(g,LEAF*.5,0,(.028+sill)*.5,LEAF,sill-.028)
    panel(g,LEAF*.5,0,(HEIGHT+head)*.5,LEAF,HEIGHT-head)
    mid=(sill+head)*.5
    panel(g,left*.5,0,mid,left,head-sill)
    panel(g,(LEAF+right)*.5,0,mid,LEAF-right,head-sill)
    g.box(c,mid,-.004,light,head-sill,.014,pane_tint(f.w,'627c80'),'vision')
    for u in (left,right):
        g.box(u,mid,.024,.014,head-sill,.014,'604c2e','metal',1)
        g.box(u+(.016 if u>c else -.016),mid,.026,.026,head-sill+.044,.033,'e4b34e','surface')
    for v in (sill,head):
        g.box(c,v,.027,light+.051,.023,.031,'e5b448','surface')
    for t in (.245,1.193,2.042):
        f.w.pole(hinge,z+t-.066,z+t+.066,.016,'46392b','metal',1)
        g.box(LEAF-.025 if side>0 else .025,t,.029,.052,.111,.009,EDGE,'metal',1)
    # Escutcheon, thumb cylinder, spindle and matching lever on each side.
    lock=LEAF*.5-side*(LEAF*.5-.068)
    for outer in ((1,-1) if angle else (1,)):
        g.box(lock,1.005,outer*.034,.046,.201,.016,SILVER,'metal',1)
        g.box(lock,.957,outer*.045,.011,.025,.009,'3b3a32','metal',1)
        g.box(lock,1.046,outer*.062,.023,.024,.064,'acafa9','metal',1)
        g.box(lock+side*.063,1.046,outer*.091,.147,.025,.025,'d7d9d5','metal',1)
        g.box(lock+side*.128,1.045,outer*.08,.018,.024,.036,'a4a6a4','metal',1)
    if angle:
        g.box(.002,.988,.002,.01,.166,.031,SILVER,'metal',1)
        g.box(-.008,1.009,.005,.017,.021,.012,'787973','metal',1)
        # Link the closer arm to the header, even for the open door.
        g.box(LEAF-.19,2.178,.041,.244,.073,.046,'b3b5b1','metal',1)
        f.w.bar((*g.at(LEAF-.22,.063),z+2.212),
                (*f.at(x+.421,PIVOT+.075),z+2.273),.017,.021,'92938b','metal',1)
    return g


def plaque(f,x,z,code):
    u=x-OPENING-.31
    f.box(u,z+1.639,FACE+.019,.394,.191,.038,'13497e','metal')
    f.box(u,z+1.594,FACE+.04,.353,.05,.009,'5d84ad','surface',1)
    if code:f.sign(code,z+1.676,FACE+.044,.278,.073,'faf9f5',u-.033)
    f.sign('Classroom 教室',z+1.594,FACE+.048,.254,.038,'fcfcf9',u)


def doorway(f,x,z,cap,code,angle):
    h=cap-z-.398
    top=z+HEIGHT
    if code:lining(f,x,z,cap)
    else:f.box(x,z+HEIGHT*.5,.119,1.516,HEIGHT,.032,'30312c','surface')
    f.box(x,top+(h-HEIGHT)*.5,.191,2*OPENING,h-HEIGHT,.082,PLASTER,'surface')
    f.box(x,top+.036,PIVOT,1.612,.079,.132,ENAMEL,'surface')
    f.box(x,top+.005,PIVOT+.019,1.5,.012,.051,EDGE,'metal',1)
    f.box(x,z+.023,.386,2*OPENING,.011,.51,'c0bcb5','stone')
    for side in (-1,1):
        f.box(x+side*.832,z+h*.5,.181,.114,h,.123,PLASTER,'surface')
        f.box(x+side*.78,z+1.148,PIVOT,.069,2.298,.129,ENAMEL,'surface')
        f.box(x+side*.748,z+1.141,PIVOT-.016,.018,2.26,.07,EDGE,'metal',1)
        moving=angle if side==1 else 0
        panel_frame=leaf(f,x,z,side,moving)
        if moving:
            add_walls(f.w,[(rect(panel_frame,0,LEAF,-.029,.029),z,z+HEIGHT)])
    # Access reader on the side wall of the recess.
    f.box(x-OPENING+.014,z+1.242,.459,.031,.157,.09,'293335','metal',1)
    f.box(x-OPENING+.035,z+1.273,.459,.014,.009,.05,'63afa6','lamp',2)
    plaque(f,x,z,code)

def cabinet(f,u,z):
    """Flush off-white fire cabinet with a separate red box underneath."""
    f.box(u,z+1.336,FACE+.018,.762,1.18,.047,'c4c0b7','metal')
    f.box(u,z+1.336,FACE+.046,.727,1.14,.024,'ece9e1','surface')
    f.box(u-.291,z+1.278,FACE+.064,.027,.161,.024,'929289','metal',1)
    f.box(u,z+1.612,FACE+.063,.482,.005,.014,'b35446','metal',1)
    f.sign('消火栓',z+1.714,FACE+.065,.292,.09,'b43728',u)
    f.box(u,z+.289,FACE+.117,.581,.548,.24,'a43125','metal')
    f.box(u,z+.57,FACE+.12,.604,.031,.259,'c73d31','metal',1)
    f.box(u,z+.283,FACE+.241,.009,.511,.009,'702a20','metal',1)
    for dx in (-.15,.15):
        f.box(u+dx,z+.355,FACE+.243,.061,.136,.016,'5a312b','metal',1)


def bay(f,mid,width,z,cap,accent,*,photo=False,ends=None):
    """Make a pair of doors and the two deep returns of the colour panel."""
    x1,x2=centres(mid,width)
    left,right=ends or (x1-OPENING-.687,x2+OPENING+.653)
    h=cap-z-.397
    # A white return on either side keeps both jambs free of the stair.
    for a,b,c in ((left,x1-OPENING,PLASTER),(mid-width*.5,mid+width*.5,accent),
                  (x2+OPENING,right,PLASTER)):
        if b<=a:continue
        f.box((a+b)*.5,z+h*.5,(FACE+.084)*.5,b-a,h,FACE-.084,c,'surface')
        f.box((a+b)*.5,z+.082,FACE+.008,b-a,.121,.018,'a69f95','stone',1)
    for index,x in enumerate((x1,x2)):
        code=ROOMS[index] if photo else None
        doorway(f,x,z,cap,code,(51,38)[index] if photo else 0)
        # Downlight at the centre of the opening, between ceiling baffles.
        f.w.pole(f.at(x,1.19),cap-.472,cap-.399,.079,'898980','metal',1)
        f.w.pole(f.at(x,1.19),cap-.479,cap-.468,.061,'f8efd7','lamp',1)
    cabinet(f,mid-width*.352,z)
    add_walls(f.w,[(rect(f,left,right,.012,FACE),z,cap-.421),
                   (rect(f,mid-width*.352-.3,mid-width*.352+.3,FACE,FACE+.25),z,z+.59)])


def rails(w,p,a,length,z,h):
    """Glass panels with paired through-bolts beside the slim steel posts."""
    from .land import rail
    rail(w,p,a,length,z,h,True)
    n=max(1,ceil(length/1.7))
    if length/n<.27:return
    for j in range(n):
        for dx in (.095,length/n-.095):
            x=j*length/n+dx
            for dz in (.166,h-.222):
                w.item('round',shift(p,a,x),z+dz,.046,.046,.081,SILVER,a-pi*.5,'metal',2,pi*.5)
