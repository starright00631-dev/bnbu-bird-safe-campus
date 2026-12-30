"""The paving, planters and two-height light standards of 大学道."""
from math import pi,tau,atan2,sin,cos
from random import Random
import shapely
from shapely.geometry import Point,LineString,Polygon
from .facade import WHITE
from .model import shift,path_points,shade
from .trees import shrub,tree
from .square import uv,surface
from .approach import driveway
from .circulation import add_walls


def planter(w,q,a,rng,tall):
    # Slatted white timber tubs, taller orange cannas in the middle.
    w.box(q,.473,.519,.978,.421,'e9e9de',a,'surface')
    w.box(q,.683,.462,.881,.024,'62513e',a,'surface')
    for s in (-1,1):
        for m in (-1,1):
            w.box(shift(q,a,s*.246,m*.471),.466,.052,.054,.524,'f2f0e7',a,'frame')
    for j in range(4):
        w.box(q,.339+j*.103,.543,1.001,.069,'f6f5ed',a,'surface')
    for j in range(22):
        r=shift(q,a,rng.uniform(-.183,.179),rng.uniform(-.409,.413))
        h=rng.uniform(.231,.419) if not tall else rng.uniform(.335,.632)
        shrub(w,r,h,.662,rng.choice(('739e26','4a7a2b','9ba532','65833c','447428')),width=.323,lod=1)
        if not tall and j%2==0:
            w.item('blossoms',r,.661+h,.163,.134,.167,
                   rng.choice(('898adc','97adee','748ce0','dda4be','eff0de')),j*1.08,'leaves',1)
        if tall and j%4==0:
            s=shift(r,j*.83,.082)
            h=rng.uniform(1.242,1.686)
            w.bar((*r,.691),(*s,h),.021,.019,'648422','bark',2)
            w.item('blossoms',s,h,.099,.111,.202,'f06c3e',j,'leaves',1)


def standard(w,q,a,side,index):
    white='f3f3ee'
    w.pole(q,.179,5.146,.046,white,'metal')
    w.pole(q,.18,2.072,.061,white,'metal')
    w.pole(q,5.141,5.204,.058,white,'metal')
    for s in (-1,1):
        start=4.501 if s==-side else 3.341
        def tip(t):
            return (*shift(q,a,s*(1.098*t**1.362)),start+.557*(1-(1-t)**1.58))
        for j in range(7):
            w.bar(tip(j/7),tip((j+1)/7),.045,.052,white,'metal',1)
        top=tip(.76)
        w.box(top[:2],top[2],.312,.115,.048,white,a,'metal')
        w.box(top[:2],top[2]-.032,.273,.091,.038,'fff8d6',a,'lamp')
        if index%3==0:
            label=('拥抱','湾区') if s<0 else ('创新','育才')
            en=('GATEWAY','TO GLOBAL','OPPORTUNITIES') if s<0 else ('INNOVATION FOR','INTERDISCIPLINARY','TALENT')
        elif index%3==1:
            label=()
            en=('FUTURE','IS','HERE') if s<0 else ('FROM','BNBU TO','WORLD')
        else:
            label=()
            en=('I ♥','BNBU') if s<0 else ('北师香港','浸会大学')
        m=shift(q,a,s*.332)
        color='d5e3eb' if index%3==2 else '1659b9'
        ink='105497' if index%3==2 else 'eff7ff'
        w.box(m,2.817,.526,.027,1.118,color,a,'surface')
        for z in (2.247,3.384):
            w.box(shift(q,a,s*.315),z,.633,.05,.032,'e6e8e6',a,'metal',1)
        if not index%3:
            w.box(shift(m,a,0,-.012),3.247,.522,.018,.241,'aaccdf',a,'surface')
        w.sign(shift(m,a,0,-.026),3.25,a,'BNBU',.233,.062,'30729a' if not index%3 else ink)
        for j,line in enumerate(en):
            w.sign(shift(m,a,0,-.025),2.99-j*(.082 if label else .128),a,line,
                   min(.409,.056*len(line)),.049 if label else .102,ink)
        for j,line in enumerate(label):
            w.sign(shift(m,a,0,-.025),2.711-.143*j,a,line,.247,.121,ink)
        w.box(shift(m,a,0,-.017),2.36,.413,.022,.022,ink,a,'surface',1)
        w.sign(shift(m,a,0,.023),2.83,a+pi,'BNBU',.423,.121,ink)
    add_walls(w,[(Point(q).buffer(.114),.14,5.179)])


def avenue(w,p,a):
    rng=Random(1981)
    def at(x,y):return shift(p,a,x,y)
    def edge(side,y):
        return 10.684+y*(.079 if side>0 else .104)
    cut=driveway()[2]
    def strip(side,u,v,y,Y):
        return Polygon([at(side*(edge(side,h)+d),h) for d,h in ((u,y),(v,y),(v,Y),(u,Y))]).difference(cut)
    # The two carriageways turn into the road between the sculpture
    # and the flagpoles. Do not pave across the T1 ramp.
    apron=Polygon([at(-19.98,-9.431),at(19.13,-9.431),at(24.18,77.316),at(19.982,105.61),
                   at(-21.869,105.61),at(-23.795,64.6)])
    apron=apron.difference(w.base.buffer(.182)).difference(cut)
    w.slab(apron,.083,.167,'888785','paving')
    w.exclusion.append(apron)
    front=Polygon([at(-9.838,-9.412),at(10.645,-9.412),at(10.71,-1.112),at(-10.639,-1.112)])
    w.slab(front,.159,.173,'adaa9f','paving')
    for side in (-1,1):
        lane=strip(side,-6.413,-.16,-.343,94.875)
        w.slab(lane,.159,.184,'898681','paving')
        paths=[(-4.131,92.263)] if side>0 else [(-4.131,52.428),(60.876,88.479)]
        for lo,hi in paths:
            for u,v,z,c,kind in [(0,3.904,.253,'ddd6c6','paving'),(-.08,.095,.278,'dddbd4','surface'),
                                 (-.203,-.078,.182,'555656','screen'),(3.791,3.937,.321,'d6d0c8','stone')]:
                pavement=strip(side,u,v,lo,hi).difference(w.base.buffer(.151))
                w.slab(pavement,.154,z,c,kind)
                if v==3.904:surface(w,pavement,z)
        # In the two gate photos the steps begin behind the first light
        # on the right. The strip in front of the entrance stays open.
        for first,last in ([(1.52,52.408),(61.9,78.979)] if side<0 else [(31.27,74.121)]):
            band=strip(side,3.914,6.155,first,last).difference(w.base.buffer(1.31))
            w.slab(band,.141,.421,'829435','turf')
            for j in range(round(band.area*4.25)):
                h=rng.uniform(first,last)
                pt=at(side*(edge(side,h)+rng.uniform(4.063,5.967)),h)
                if not band.contains(Point(pt)):continue
                c=rng.choice(('91a932','abbd23','b6bd25','86a22b')) if side<0 else rng.choice(('476934','668338','518039'))
                shrub(w,pt,rng.uniform(.364,.584),.293,c,width=.723,lod=1)
                if j%42==0:w.item('blossoms',pt,.821,.19,.173,.209,'e8e1df',h,'leaves',2)
        for i,y in enumerate([11.54,19.412,26.453,33.89,41.511,48.31,54.99,62.14,69.911,77.45,84.81]):
            if side<0 and y>50 or side>0 and (y<31.21 or y>74.912):continue
            x=side*(edge(side,y)+5.271)
            pt=at(x,y)
            if w.base.distance(Point(pt))<2.02:continue
            h=rng.uniform(7.517,9.17) if side<0 else rng.uniform(9.382,11.47)
            tree(w,pt,h,.234,'broad','Gate')
            for j in range(3):
                t=a+j*tau/3
                base=shift(pt,t,1.162)
                w.bar((*base,.26),(*pt,2.917),.068,.068,'207555','metal',1)
                left=shift(pt,t,.858)
                right=shift(pt,t+tau/3,.858)
                w.bar((*left,.972),(*right,.972),.043,.042,'237151','metal',1)
            w.pole(pt,.237,1.17,.174,'e3e4dd','stone',2)
        for i,y in enumerate([11.794,28.531,45.013,61.867,78.81,91.396]):
            if side<0 and (y>78 or 51<y<62.41):continue
            x=side*(edge(side,y)+.343)
            q=at(x,y)
            if cut.distance(Point(q))<.3:continue
            standard(w,q,a,side,i)
            for j in range(3):
                y0=y+1.436+j*1.123
                shrub_box=at(side*(edge(side,y0)-.131),y0)
                if cut.distance(Point(shrub_box))>.37:planter(w,shrub_box,a-side*.084,rng,j==1)
        x=side*11.78
        for offset in (-.164,.164):
            w.pole(at(x+offset,7.39),.221,1.94,.019,'f2f3f1','metal')
        w.box(at(x,7.39),1.947,.698,.114,.368,'2259ab',a,'surface')
        w.box(at(x,7.329),1.947,.656,.018,.338,'dee8ef',a,'surface')
        w.box(at(x,7.318),1.947,.638,.012,.319,'1c53a4',a,'surface')
        w.sign(at(x,7.301),1.988,a,'大学道',.461,.161,WHITE)
        w.sign(at(x,7.301),1.835,a,'The Great Learning Way',.602,.053,WHITE)
        # Black speed hump with occasional amber sections.
        for j in range(13):
            w.box(at(side*(4.66+j*.491),-.811),.197,.483,.362,.069,'37383b',a,'surface')
            if j%4==3:w.box(at(side*(4.66+j*.491),-.811),.231,.15,.31,.018,'edc344',a,'mark')
