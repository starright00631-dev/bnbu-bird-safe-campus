"""The south facades of Bo Ya Town, seen from the university's zoomable tour.

Each triplet is a leading edge, trailing edge and material code. Distances
are relative to the two ends of the visible room bank, in thousandths,
read along each row. A return changes the order on the adjacent side.
These are visual estimates. They say nothing about field pane IDs.
"""
from math import cos, sin
from shapely.geometry import Polygon,Point
from .model import parts, edges, shift
from .facade import Elevation,WHITE
from .court_wings import rect
from .circulation import add_walls
from .land import outline
from .residence_windows import road_face,west_gable,terrace

# At V16 the order runs A B C D A B from the ground up. The odd split
# in the three-room frame on the top level also appears at level three.
A=((0,248,'W'),(273,383,'O'),(435,802,'W'),(846,1000,'W'))
B=((0,141,'W'),(193,321,'W'),(371,625,'W'),(675,1000,'O'))
C=((0,245,'O'),(271,383,'W'),(435,566,'W'),(614,803,'O'),(850,1000,'W'))
D=((0,144,'W'),(194,324,'W'),(375,485,'W'),(507,1000,'W'))
E=((0,253,'W'),(278,392,'O'),(437,568,'W'),(616,805,'W'),(852,1000,'W'))
F=((0,239,'O'),(243,374,'W'),(434,814,'W'),(879,1000,'W'))
G=((0,152,'W'),(197,321,'W'),(377,624,'W'),(679,1000,'O'))
H=((0,233,'O'),(292,417,'W'),(458,846,'W'),(884,1000,'W'))
I=((0,133,'W'),(178,309,'W'),(342,609,'W'),(654,1000,'O'))
J=((0,259,'W'),(278,386,'O'),(434,579,'W'),(622,821,'W'),(849,1000,'W'))
K=((0,177,'W'),(203,342,'W'),(366,492,'W'),(516,992,'W'))
L=((0,263,'O'),(294,409,'W'),(454,588,'W'),(634,818,'O'),(871,1000,'W'))
M=((0,276,'W'),(307,501,'W'),(524,798,'O'),(829,1000,'W'))
N=((0,143,'W'),(173,369,'W'),(413,568,'O'),(607,789,'W'),(811,1000,'W'))
O=((0,242,'W'),(276,502,'O'),(532,674,'W'),(706,961,'W'))
P=((0,236,'W'),(263,531,'W'),(557,782,'W'),(829,1000,'W'))
Q=((0,258,'W'),(284,443,'W'),(475,751,'W'),(782,1000,'O'))
R=((0,112,'W'),(138,378,'O'),(408,618,'W'),(642,854,'W'),(876,1000,'W'))

# start and end of the bank, clear undercroft, number of room divisions,
# stair on right, and the run of surrounds on each storey.
# The south bank of V20 is shorter than the two blocks to its east.
# Green and blue returns are visible behind the white face of some bays.
DU_XING=(
    ((0,294,'W'),(326,558,'O'),(601,733,'W'),(787,998,'W')),
    ((0,429,'O'),(461,702,'W'),(748,1000,'W')),
    ((0,126,'W'),(166,285,'G'),(311,677,'W'),(721,976,'O')),
    ((0,178,'W'),(211,437,'W'),(475,687,'W'),(722,847,'G'),(886,1000,'O')),
    ((0,294,'W'),(328,571,'O'),(609,738,'W'),(779,989,'W')),
)
YA_ZHI=(
    ((0,227,'B'),(274,478,'W'),(519,707,'O'),(744,999,'B')),
    ((0,179,'W'),(214,519,'B'),(559,738,'W'),(764,991,'B')),
    ((0,207,'O'),(237,416,'W'),(448,824,'W'),(843,1000,'O')),
    ((0,194,'B'),(228,494,'O'),(519,734,'W'),(762,995,'O')),
    ((0,214,'W'),(269,487,'B'),(542,671,'W'),(713,1000,'B')),
)
FRONTS={
 'V16':(.137,.991,.369,.655,16,False,(A,B,C,D,E,G)),
 'V18':(.126,.971,.46,.654,16,False,(F,G,L,K,J,I,H)),
 'V20':(.019,.674,.199,.588,12,True,DU_XING),
 'V22':(.027,.731,.241,.491,12,True,YA_ZHI),
}
TILES='edece6'
WHEAT='cea16a'

def front(w,p):
    q,a,l=next((q,a,l) for q,a,l in edges(next(parts(p.simplify(.15)))) if l>45 and abs(a)<.4)
    return Elevation(w,q,a,l)

def undercroft(w,p,b,t,n):
    """Open three structural bays under V16, plus the visible cuts at
    V18, V20 and V22. A lobby and a recessed service screen remain behind."""
    f=front(w,p)
    _,_,lo,hi,_,_,_=FRONTS[w.key]
    start=f.l*lo
    end=f.l*hi
    h=(t-b)/n
    cap=b+h-.163
    reach=8.62 if w.key in ('V16','V18') else 5.448
    ground=p.difference(rect(f,start,end,1,-reach))
    ceiling=rect(f,start-.199,end+.192,1.491,-reach-.062)
    w.slab(ceiling,cap-.213,cap,'cbc7bd','frame')
    w.slab(ceiling,b+.016,b+.107,'928f87','paving')
    w.exclusion.append(ceiling.buffer(.43))
    middle=(start+end)*.5
    width=end-start
    f.box(middle,b+h*.461,-reach+.11,width,h*.917,.232,'36393b','slate')
    f.box(middle,b+1.238,-reach+.23,width-.143,2.11,.11,'36393a','screen')
    for off in (-1,1):
        f.box(middle,b+1.279,-reach+.277,2.941,2.31,.123,'363733','glass')
        f.box(middle+off*width*.489,b+1.446,-reach/2,.077,2.79,reach+.21,'777674','slate')
        f.box(middle+off*1.46,b+1.31,-reach+.376,.06,2.49,.087,'72756d','metal')
        f.box(middle+off*.105,b+1.196,-reach+.432,.043,.51,.037,'a1a8a5','metal',1)
    count=3 if w.key=='V16' else max(2,round(width/4.578))
    step=width/count
    for i in range(count+1):
        x=start+step*i
        for r,d in enumerate((.872,-4.178)):
            if r and reach<5: continue
            support=rect(f,x-.315,x+.315,d-.441,d+.441)
            col='e2dfd6' if not r else 'a9a69e'
            w.slab(support,b,cap-.063,col,'frame')
            add_walls(w,[(support,b,cap)])
            f.box(x,b+.189,d,.647,.165,.908,'888680','stone')
            f.box(x,cap-.289,d,.677,.299,1.0,'e3dfd5','frame')
        if i<count:
            for d in (-1.176,-4.792):
                f.box(x+step/2,cap-.256,d,1.128,.092,.127,'ffedca','lamp',1)
            if i%2==0:
                for j in range(6):
                    u=x+.618+j*.498
                    w.pole(f.at(u,-reach+1.11),b+.129,b+.47,.045,'858681','metal',1)
                    f.box(u,b+.411,-reach+1.11,.048,.039,.51,'848487','metal',1)
    return [(ground,b,cap),(p,cap,t)]

def entry_rooms(f,x0,x1,h,n):
    l=x1-x0
    mid=(x1+x0)*.5
    f.box(mid,h/2,.372,l,h,.781,'ad7953','stone')
    pitch=l/n
    for j in range(n):
        x=x0+pitch*(j+.5)
        width=pitch*.576
        f.glass(x,h*.504,.81,width,h-.421,3,'5a716b',.069,True)
        f.box(x,h*.157,.93,width,.217,.047,'aa9d6c' if j else '6f716f','metal')
        for r in range(1,3):f.box(x+width*(r/3-.5),h*.51,.92,.043,h-.31,.117,'5a5852','metal',1)
        if j!=0:
            f.box(x-width*.5-.186,.481,.982,.217,.527,.507,'b1a796','hvac',1)
            f.box(x-width*.5-.186,.724,.971,.166,.066,.453,'dcddd3','metal',1)

def borders(f,offset,h,rows):
    """The narrow return is used for the vertical Chinese name and number."""
    l=offset
    f.box(l*.5,h*(rows+1)*.5,.408,l,h*(rows+1),.861,'e7e5db','frame')
    f.box(l-.369,h*(rows+1)*.5,.68,.962,h*(rows+1),1.42,'e3e0d7','frame')
    for i in range(rows+1):
        y=i*h
        f.box(l/2,y+.068,.863,l,.034,.077,'a7a49e','metal',1)
        if i:
            f.glass(l-.57,y+h*.51,1.449,1.062,1.197,2,'273c47',.048)
            f.box(l-.57,y+h*.314,1.49,1.146,.089,.17,'aaa8a0','metal')
    x=l*.677
    f.sign(f.w.key,h*2.662,.904,1.322,.619,'735342',x)
    f.sign(f.w.meta[f.w.key]['name'],h*1.918,.903,.774,2.368,'6f523f',x)

def surrounds(f,z,h,row,scale,accent):
    for i,(u,v,m) in enumerate(row):
        span=(v-u)*f.l*.001
        x=(v+u)*f.l*.0005
        d=1.424+.015*(i%2)
        tone=accent if m=='O' else TILES
        high=h*.857
        if m in ('B','G') and f.w.key not in ('V22','V20','V18'):
            # A coloured cheek sits *inside* the white cap. The narrow
            # open end and tinted recess are legible from up the slope.
            col='367d9a' if m=='B' else '7b9861'
            f.box(x+span*.5-.261,z,1.087,.279,high-.139,1.41,col,'surface')
            f.box(x+span*.5-.616,z,1.731,.791,high-.129,.139,col,'surface')
            f.box(x-span*.5+.22,z,1.162,.156,high-.138,1.17,col,'surface')
        for sign in (-1,1):
            f.box(x,z+high*.5*sign,d,span,.23 if sign>0 else .256,1.04,tone,'frame')
            f.box(x+sign*(span*.5-.109),z,d,.227,high,1.04,tone,'frame')
            f.box(x,z+sign*high*.5-.112,d+.534,span,.024,.027,'ae9c89','metal',1)
        if v-u>227 and f.w.key not in ('V22','V18','V20'):
            frac=.79 if v-u>300 else .31 if i%2==0 else .728
            split=round((x+span*(frac-.5))/scale)*scale
            if x-span*.5+.417<split<x+span*.5-.417:
                f.box(split,z,d,.173,high-.157,.894,accent if i%3 or m=='O' else TILES,'frame')

def panels(f,b,t,n,rooms,rows):
    """A recessed glazed room, clothes rail, screen band, metal balustrade
    and service grille occupy separate planes behind each projecting frame."""
    h=(t-b)/n
    pitch=f.l/rooms
    for k in range(n):
        z=b+(k+.5)*h
        f.band(z,.069,h,.155,'b8afa3','stone')
        f.band(z-h*.472,.632,h*.132,1.271,'504d4b','slate')
        f.band(z+h*.438,.648,h*.14,1.312,'574e49','slate')
        f.band(z-h*.356,1.325,.049,.144,'b7b5ad','metal')
        for j in range(rooms):
            x=pitch*(j+.5)
            narrow=(j+k*3)%7 in (0,3)
            offset=-1 if j%2 else 1
            f.box(x-pitch*.446,z,.839,pitch*.086,h*.802,1.626,'535253','stone')
            f.box(x,z-h*.405,.62,pitch,.131,1.348,'c2bbb0','stone')
            f.glass(x+offset*.17,z-.012,.212,pitch*.68,h*.746,2,'3f5861',.066)
            f.box(x+offset*.172,z+h*.175,.293,pitch*.691,.063,.106,'565957','metal')
            if narrow:
                f.box(x,z-h*.245,1.42,pitch*.931,h*.262,.149,'8a8984','stone')
                f.box(x,z-h*.114,1.461,pitch*.931,.081,.214,'d0aa75','frame')
                f.box(x-pitch*.291,z+.266,.377,.474,.947,.216,'e1ddcd','hvac',1)
                f.box(x-pitch*.291,z+.266,.493,.429,.712,.046,'656866','screen',1)
            else:
                f.box(x,z-h*.104,1.479,pitch*.88,.052,.066,'54595b','metal')
                f.box(x,z-h*.246,1.46,pitch*.881,h*.28,.037,'55747a','balustrade')
                for r in range(8):
                    f.box(x+pitch*(r/8-.432),z-h*.246,1.468,.021,h*.28,.023,'555657','metal',1)
                f.box(x,z+.96,.968,pitch*.773,.036,.045,'aaa49c','metal',1)
                if (j+3*k)%11==4:
                    f.box(x-.361,z+.528,.936,.382,.831,.051,'b1a889','fabric',1)
                if (j+k)%3==1:
                    f.box(x+.621,z+.496,1.011,.48,.992,.066,'666562','screen',1)
            f.box(x,z+h*.369,.71,pitch,.094,1.507,'807d73','stone')
        surrounds(f,z,h,rows[k],pitch,WHEAT)

def facade(f,t,n):
    from .bo_ya import section, stair
    if f.w.key in ('V25','V28'):
        from .gateway import facade as entrance
        return entrance(f,t,n)
    if f.w.key=='V15':
        if 13<f.l<14 and abs(f.a)<.32:
            residence_end(f,t,n)
            return True
        if 39<f.l<40 and abs(f.a)<.32:
            upper_court(f,t,n)
            return True
    key=f.w.key
    if key=='V20' and 14.93<f.l<16.21 and f.a<-1.497:
        west_gable(f,t,n)
        return True
    if key=='V22' and 14.93<f.l<16.21 and f.a<-1.497:
        west_screen(f,t,n)
        return True
    if key in ('V20','V18') and 1.244<f.a<1.613 and f.l>50:
        east_return(f,t,n)
        return True
    if f.w.key not in FRONTS or f.l<44 or abs(f.a)>.47:return False
    a,b,c,d,rooms,at_right,rows=FRONTS[f.w.key]
    lo,hi,start,end=[v*f.l for v in (a,b,c,d)]
    h=t/n
    assert n==len(rows)+1
    if not at_right:
        borders(f,lo,h,n-1)
        f.box((hi+f.l)/2,t/2,.686,f.l-hi,t,1.418,TILES,'frame')
    else:
        f.box(lo/2,t/2,.639,lo,t,1.313,TILES,'frame')
        f.box(hi+.279,t/2,.678,.572,t,1.428,TILES,'frame')
        tower=section(f,hi+.541,f.l-.317)
        if f.w.key=='V20':
            stepped_core(tower,h,n)
        else:
            street_core(tower,h,n)
        f.box(f.l-.241,t/2,.611,.506,t,1.297,'55545a','slate')
    entry_rooms(f,lo,start,h,2)
    entry_rooms(f,end,hi,h,max(1,round((hi-end)/5.9)))
    f.box((lo+hi)/2,h,.692,hi-lo,.364,1.836,TILES,'frame')
    if key in ('V22','V18','V20'):
        road_face(section(f,lo,hi),h,t,n-1,rows)
    else:
        panels(section(f,lo,hi),h,t,n-1,rooms,rows)
    if key=='V18':
        terrace(f,t)
        return True
    f.band(t+.528,.592,1.136,1.756,'e4e4e1','frame')
    f.band(t+1.102,.662,.113,1.972,'d2d2ce','metal')
    return True

def solar_rails(w,p,t):
    """Angled collector rows on the two parapets and services in between."""
    from .teaching_roofs import array,cabinet
    for q,a,l in edges(next(parts(p.simplify(.15)))):
        if l<19:continue
        if w.key=='V18' and 1.244<a<1.61 and l>50:continue
        f=Elevation(w,q,a,l)
        if w.key=='V18' and l>47 and abs(a)<.47:
            # The street edge is open above its glass guard.
            for j in range(4):
                array(f,4.366+j*7.77,10.789+j*7.77,-5.804,2.189,t+1.21,.072)
            continue
        f.band(t+1.164,-1.793,.138,3.833,'c4c5c4','metal')
        # The pipes run in pairs and return to the roof plant.
        for off,col in ((-4.387,'994e42'),(-4.71,'b3aaa0')):
            f.box(l/2,t+.357,off,l-.338,.186,.21,col,'metal')
        length=min(8.343,l*.24)
        count=max(1,round((l-3.3)/length))
        pitch=(l-3.3)/count
        for j in range(count):
            x=1.66+j*pitch
            if j==count-1 and a>1.58 and l<36:continue
            array(f,x,x+pitch-.168,-1.782,3.06,t+1.246,.019)
            for d in (-.711,-3.031):
                f.box(x+.386,t+.628,d,.134,1.158,.136,'7e8182','metal',1)
            if (j+1)%3==0 and p.contains(Point(f.at(x,-6.324))):
                cabinet(f,x,-6.334,t+.061,False)
    q,a,l=max(edges(next(parts(p.simplify(.15)))),key=lambda row:row[2])
    g=Elevation(w,q,a,l)
    for u in (.233,.686):
        x=g.l*u
        if not p.contains(Point(g.at(x,-8.755))):continue
        g.box(x,t+1.096,-9.6,5.826,2.228,4.79,'c7c4bc','stone')
        g.box(x,t+2.296,-9.6,6.123,.167,5.03,'e0e1d9','frame')
        g.box(x,t+1.066,-7.183,1.29,1.956,.1,'838682','metal')
        for i in range(5):
            g.box(x,t+1.491+i*.129,-7.099,1.065,.064,.091,'464a4c','metal',1)

def residence_end(f,t,n):
    """South return of V15, beside the red path. Narrow windows sit
    between the white wall carrying the name and the stair screen."""
    h=t/n
    l=f.l
    joint=l*.458
    width=l*.136
    x=joint+width*.5
    strip=joint+width
    end=l-strip
    f.band(t*.5,.122,t,.259,'625d59','stone')
    f.box(joint*.5,(t+h)*.5,.581,joint,t-h,1.187,TILES,'frame')
    f.box(joint*.5,h*.5,.201,joint,h,.218,'b2835e','stone')
    for s in (.248,.854):
        f.glass(s*joint,h*.497,.342,1.606,h-.167,2,'25383e',.061)
    f.box(x,t/2,.285,width,t,.53,'706f70','slate')
    f.box(x,t-.063,.506,width,.19,.987,'eeeae5','frame')
    f.box(strip+.193,t/2,.608,.417,t+.175,1.281,'e2ded4','frame')
    f.box(l-.103,t/2,.531,.326,t+.223,1.167,TILES,'frame')
    for k in range(n):
        z=k*h
        f.glass(x,z+h*.664,.588,width-.176,h*.463,2,'253c49',.059)
        f.box(x,z+h*.391,.592,width,.113,.22,'5b5c60','metal')
        if k>0:
            f.box(joint*.5,z,1.175,joint,.052,.046,'bab8af','metal')
        f.box(strip+end*.5,z+h*.5,.278,end-.22,h,.291,'56545a','slate')
        f.box(strip+end*.5,z+.093,.711,end-.488,.11,.648,'525050','metal')
    for j in range(33):
        u=strip+.51+j*(end-.855)/32
        f.box(u,(t+h)*.5,.868,.051,t-h,.343,'92908f','metal')
    for u in (strip+.751,l-.739):
        f.box(u,h*.485,.798,.805,h,.647,'5e5b5f','slate')
    f.door(strip+end*.539,.139,.491,2.102)
    f.sign(f.w.key,h*2.324,1.236,1.471,.638,'6f5645',joint*.848)
    f.sign(f.w.meta[f.w.key]['name'],h*1.579,1.242,.696,2.376,'65554b',joint*.848)
    f.box(joint*.5,t+.629,-1.322,joint+1.06,.272,4.664,TILES,'frame')

def upper_court(f,t,n):
    """Two slim, pale stair towers interrupt the V15 courtyard rooms."""
    from .bo_ya import section,lobby
    h=t/n
    lobby(f,h,WHEAT)
    for i,(start,stop) in enumerate(((6.08,24.964),(28.831,f.l-.416))):
        g=section(f,start,stop)
        # The nearest building obscures the bottom three rows.
        row1=((0,636,'W'),(658,984,'W'))
        row2=((0,398,'W'),(488,1000,'W'))
        row3=((0,497,'O'),(498,1000,'O'))
        row4=((0,484,'W'),(521,998,'O'))
        rows=(row2,row3,row1,row4,row2) if not i else (row3,row1,row3,row2,row1)
        panels(g,h,t,n-1,7 if not i else 4,rows)
    for x0,x1 in ((2.743,6.08),(24.964,28.831)):
        x=(x0+x1)*.5
        f.box(x,t*.5+1.133,.201,x1-x0,t+2.316,3.855,TILES,'frame')
        f.box(x,t+2.419,.218,x1-x0+.216,.184,4.068,'ccc9c6','stone')
        for k in range(n):
            z=h*(k+.537)
            f.glass(x,z,2.151,1.208,1.476,2,'283945',.048)
            f.box(x,z-.739,2.22,1.282,.097,.213,'babab4','metal')
    f.box(1.396,(t+h)*.5,.751,2.795,t-h,1.581,'bbaa9a','stone')
    f.band(t+.652,.435,1.331,1.953,TILES,'frame')

def stepped_core(f,h,n):
    """Three distinct planes at the southeast corner of V20."""
    l=f.l
    t=h*n
    f.band(t/2,.136,t,.334,'44434a','slate')
    # Left laundry bay, middle stair, right vertical slit and return.
    x=.294*l
    hi=.632*l
    end=.785*l
    f.box((x+hi)/2,t/2+.172,.961,hi-x,t+.344,1.883,'606164','slate')
    f.box((l+end)/2,t/2,.518,l-end,t,1.092,'666668','slate')
    for j in range(n):
        g=j*h
        f.box((hi+end)/2,g+.329,.411,end-hi,.616,.76,'747679','stone')
        f.glass((hi+end)/2,g+h*.594,.346,end-hi-.16,h*.618,2,'323b3e',.053,True)
        f.box((hi+end)/2,g+h*.565,.886,end-hi,.193,.252,'868587','metal')
        f.box((x+hi)/2,g+.091*h,1.969,hi-x,.176*h,.207,'505056','slate')
        f.glass((x+hi)/2,g+.573*h,1.936,hi-x-.338,h*.61,4,'395052',.073,True)
        f.box((x+hi)/2,g+.483*h,2.038,hi-x-.236,.096,.076,'3e4344','metal')
        for k in range(4):
            if (k-j)%3:continue
            from .lake_wing import awning_light
            awning_light(f,x+.169+(hi-x-.338)*(k+.5)/4,g+f.base+.409*h,2.099,(hi-x-.338)*.223,.894)
        for s in (-1,1):
            f.box((hi+x)*.5+s*((hi-x)*.5-.069),g+h*.5,1.361,.151,h,1.512,'616467','stone')
        f.glass(x*.5,g+h*.524,.436,x-.362,h*.737,3,'39484c',.065,True)
        if j%2==1:
            f.box(x*.5,g+.172,.927,x,.367,1.802,'9e9b8e','stone')
            f.box(x*.5,g+.816,1.811,x-.083,.928,.137,'b68150','timber')
            f.box(x*.5,g+1.302,1.829,x,.066,.193,'928572','metal')
            for k in range(4):
                f.box(x*.5,g+h-.212,.633+k*.329,x-.418,.05,.049,'858182','metal',1)
        else:
            f.box(x*.5,g+.22,.513,x,.376,1.117,'6d6660','stone')
            f.box(x*.5,g+.744,1.128,x,.735,.078,'505656','screen')
        f.box((l+end)/2,g+.078,1.075,l-end,.059,.103,'44474b','metal')
    f.band(t+.183,.588,.509,1.574,'767777','stone')
    f.box((hi+x)/2,t+.559,1.193,hi-x+.194,.917,2.041,'66686b','stone')
    f.box((hi+x)/2,t+1.028,1.199,hi-x+.292,.109,2.168,'b5b4ac','metal')


def street_core(f,h,n):
    """Pale ceramic corner and recessed grey grille next to V22."""
    t=h*n
    l=f.l
    f.band(t/2,.125,t,.29,'55575c','slate')
    start=l*.103
    end=l*.651
    x=(start+end)*.5
    f.box((end+l)*.5,t*.5,.51,l-end,t,1.042,'75716c','slate')
    f.box(x,t*.5,.452,end-start,t,.974,'818789','slate')
    f.box(start*.5,t/2,.362,start,t,.741,'424247','slate')
    for j in range(n):
        z=(j+.497)*h
        f.glass(x,z,.997,end-start-.633,h*.688,4,'64838a',.064,True)
        f.box(x,z-.043*h,1.124,end-start-.439,.097,.171,'53585a','metal')
        for m in range(5):
            u=x+(m-2)*(end-start-.633)/4
            f.box(u,z+.016,1.065,.074,h*.701,.123,'515458','metal')
        f.box((l+end)*.5,z-.478*h,1.047,l-end,.027,.087,'757677','metal')
        f.box(start*.5,z,.82,start*.827,h,.133,'4a4c51','screen')
    for j in range(12):
        f.box(.112+j*start/12,t/2,.98,.049,t,.103,'828487','metal',1)
    f.sign('V22',h*1.756,1.147,1.653,.739,'f2f1ed',l*.884)
    f.band(t+.158,.446,.506,1.106,'787471','stone')
    f.band(t+1.164,-.487,.339,5.769,'e9e6dc','frame')


def west_screen(f,t,n):
    """Fine rectangular louvres covering the west stair facing T29."""
    f.band(t*.5,.281,t,.617,'656b69','screen')
    l=f.l
    for x in (.382,l-.396):
        f.box(x,t*.5,.621,.783,t,1.411,TILES,'frame')
    for i in range(n):
        f.band(t*i/n+.139,.726,.198,.192,'6f716b','metal')
    for i in range(1,25):
        x=.749+(l-1.49)*i/25
        f.box(x,t*.5,.755,.027,t,.115,'b0ae9f','metal',1)
    for i in range(92):
        f.band(t*i/92,.79,.024,.125,'aeae9f','metal',1)
    f.band(t+.197,.651,.512,1.638,'ebe9e1','frame')


def east_return(f,t,n):
    """V20 has a full balcony return. The corner of V18 has a grey spine."""
    from .bo_ya import section,lobby
    h=t/n
    l=f.l
    left=.731
    if f.w.key=='V18':
        left=13.312
        g=section(f,.686,left-.321)
        stepped_core(g,h,n)
        f.box(.343,t*.5,.63,.786,t+.16,1.467,TILES,'frame')
    else:f.box(.358,t*.5,.684,.746,t+.176,1.396,TILES,'frame')
    f.box(l-.331,t*.5,.711,.687,t+.213,1.538,TILES,'frame')
    bank=section(f,left,l-.677)
    lobby(bank,h,WHEAT)
    rows=[
        ((0,153,'G'),(182,444,'W'),(462,691,'O'),(724,997,'W')),
        ((0,297,'W'),(319,444,'G'),(486,624,'W'),(657,903,'O'),(924,999,'W')),
        ((0,187,'O'),(206,411,'W'),(438,758,'W'),(781,1000,'G')),
        ((0,142,'W'),(161,422,'O'),(466,647,'W'),(696,1000,'W')),
        ((0,244,'W'),(262,514,'G'),(532,756,'O'),(786,999,'W')),
        ((0,142,'W'),(181,393,'W'),(411,636,'O'),(665,843,'W'),(877,999,'W')),
        ((0,263,'O'),(297,431,'W'),(464,687,'W'),(719,999,'W'))]
    if f.w.key=='V18':
        # Warm surrounds change ends between the first, third and seventh
        # rows on the eastern return. The centre remains predominantly white.
        rows[1]=((0,172,'O'),(194,392,'W'),(429,632,'W'),(676,845,'W'),(878,999,'W'))
        rows[5]=((0,288,'O'),(318,434,'W'),(467,636,'W'),(664,833,'W'),(876,999,'W'))
        rows[6]=((0,174,'W'),(216,392,'W'),(424,598,'W'),(634,863,'O'),(898,999,'W'))
        road_face(bank,h,t,n-1,rows)
        terrace(f,t)
        return
    road_face(bank,h,t,n-1,rows)
    f.band(t+.546,.658,1.094,1.673,TILES,'frame')
    f.band(t+1.122,.614,.143,1.815,'cdcac2','metal')
