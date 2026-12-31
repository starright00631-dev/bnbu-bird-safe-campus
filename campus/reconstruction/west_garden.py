"""The planted upper walk connecting V25, V26 and T29.

The house clock is on the lower teaching green in front of the podium.
Two different viewpoints constrain the same arrangement of the two
housing wings, the dark stair tower and the gap above the garden.
"""
from math import atan2,cos,pi,sin
from random import Random
import shapely
from shapely.geometry import Point,LineString,Polygon
from .facade import WHITE,Elevation
from .landmarks import stairs
from .land import outline,rail
from .model import edges,parts,shift
from .trees import shrub,twig,clipped_shrub
from . import canopy
from .catalogue import WAYS

GREY='595959'
STRIPE='cfb184'
CREAM='e4cc9f'
DARK='414449'
from .bo_ya_access import BASE,CUTS
CLOCK=(30.86,29.38)


def stairwell(f,b,t,x,width=4.03,reverse=False):
    w=f.w
    h=(t-b)/4
    left,right=x-width/2,x+width/2
    f.box(x,(b+t)*.5,1.802,width+.42,t-b,3.592,'454446','slate')
    # Leave the main stair shaft open between the columns.
    for side in (-1,1):
        f.box(x+side*width*.5,(t+b)/2,3.879,.439,t-b+.18,1.637,GREY,'slate')
        f.box(x+side*width*.5,(t+b)/2,4.747,.126,t-b+.06,.19,'76736e','metal')
    run=width-.394
    def tread(u,d):
        return f.at((right-u-.197 if reverse else left+u+.197),d)
    for k in range(3):
        z=b+k*h
        # Two flights are visible through the cut-out. These turn inside
        # the building and are not a traversable entrance in the model.
        for side in (-1,1):
            for i in range(11):
                u=run*(i+.5)/11
                v=u if side==1 else run-u
                height=z+((i+1)/11+(side==1))*h*.5
                pos=tread(v,3.738+side*.541)
                w.box(pos,height-.071,run/11+.009,1.005,.149,'bcb7af',f.a,'stone')
                if i%2==1:
                    w.pole(tread(v,3.738+side*1.031),height,height+.934,.022,'919693','metal',1)
            x0,x1=(0,run) if side==1 else (run,0)
            start=z+(side==1)*h*.5
            w.bar((*tread(x0,3.738+side*.54),start-.151),(*tread(x1,3.738+side*.54),start+h*.5-.151),1.126,.226,'b8b4aa','stone')
            w.bar((*tread(x0,3.738+side*1.044),start+.989),(*tread(x1,3.738+side*1.044),start+.989),.059,.071,'646c73','metal')
            if side==1:
                w.bar((*tread(x0,4.764),start+.407),(*tread(x1,4.764),start+h*.5+.407),.197,1.171,STRIPE,'brick')
        for v,z1 in ((0,z+h*.5),(run,z+h)):
            pos=tread(v,3.741)
            w.box(pos,z1-.105,.751,2.224,.231,'ddd7c9',f.a,'frame')
        f.box(x,z-.006,4.626,width,.314,.385,GREY,'slate')
    f.box(x,t-.254,3.71,width+.44,.634,2.337,GREY,'slate')


def corridor(f,b,t):
    h=(t-b)/4
    l=f.l
    along=l>30
    count=round(l/5.57)
    step=l/count
    depth=3.076
    stair=l-5.85 if along else 4.511
    f.band((b+t)*.5,.018,t-b,.162,'dbcbb3','stone')
    for k in range(4):
        z=b+h*k
        f.band(z-.106,depth*.5,.307,depth+.18,'c7c3b4','stone')
        f.band(z+.111,depth,.786,.251,GREY,'slate')
        f.band(z+.837,depth,.705,.252,CREAM,'brick')
        f.band(z+1.22,depth,.081,.261,'999285','metal')
        f.band(z+h-.421,depth*.5,.106,depth+.05,'a9a498','metal')
        for j in range(15):f.band(z+h-.497,.151+j*.19,.146,.062,'e6e3d9','metal',1)
        if along:
            q=stair+2.39
            f.box((q+l)*.5,z-.09,3.762,l-q,.463,2.201,GREY,'slate')
            rail(f.w,f.at(l-.131,4.704),f.a+pi*.5,4.37,z+.147,1.074,True)
            f.box(l-.054,z-.033,2.414,.129,.855,4.773,GREY,'slate')
        for j in range(count):
            x=(j+.5)*step
            # A high row of four small lights and an inset green door.
            f.glass(x-.47,z+2.419,.183,step*.477,.598,4,'394850',.048)
            f.box(x+step*.369,z+1.221,.129,1.061,2.441,.261,'89847b','frame')
            f.box(x+step*.369,z+1.187,.277,.962,2.347,.079,'438366','metal')
            f.box(x+step*.424,z+1.038,.339,.027,.261,.052,'c9c5b8','metal',1)
            f.box(x+step*.228,z+2.004,.239,.34,.183,.128,'7a4938','metal',1)
        for i in range(4 if along else 2):
            x=2.032+i*(l-4.167)/(3 if along else 1)
            if abs(x-stair)<3:continue
            f.w.pole(f.at(x,1.39),z,z+h,.198,'dedbd3','frame')
        if k:f.band(z-.478,1.788,.066,.082,'ffdfb3','lamp',2)
        if k==0 and along:
            f.box(2.451,z+1.61,.397,4.446,3.212,.726,'333537','slate')
            f.glass(2.451,z+1.5,.819,3.671,2.844,3,'355365',.084,True)
    f.band(t-.192,1.443,.452,3.711,GREY,'slate')
    f.band(t-.271,3.076,.711,.72,GREY,'slate')
    if along:stairwell(f,b,t,stair,4.024,False)


def fins(f,b,t,number=False):
    """Pale perforated vertical fins grouped on the dark tiled end wall."""
    f.band((b+t)/2,.223,t-b+.497,.538,GREY,'slate')
    x=f.l*.601
    width=min(9.5,f.l*.51)
    for j in range(4):
        z=b+(t-b)*(j+.474)/4
        f.glass(x,z,.572,width,2.181,8,'263e4b',.081)
        for i in range(8):
            u=x+width*((i+.5)/8-.5)
            f.box(u,z,.822,.197,2.407,.63,'888888','metal')
            f.box(u,z,1.04,.146,2.391,.46,'bebfb9','screen')
            for s in (-1,1):
                f.box(u+.094*s,z,1.19,.029,2.404,.158,'ccccc4','metal',1)
    if number:
        f.sign('T29',b+2.608,.601,2.06,.824,'ecedea',1.52)
    f.band(t+.27,.227,.126,.763,'b2b2ab','metal')


def classroom(f,b,t):
    # The face above Virtue Road has long dark lights under pale
    # projecting hoods. The classroom doors are on the garden side.
    h=(t-b)/4
    l=f.l
    f.band((b+t)/2,.14,t-b+.366,.362,'c5a16a','brick')
    for i in range(4):
        z=b+(i+.555)*h
        f.glass(l/2,z,.379,l-2.036,h*.404,42,'3b555c',.054,True)
        f.box(l/2,z-h*.21,.479,l-1.958,.092,.516,'847562','stone')
        for j in range(5):
            f.box(2.094+j*(l-4.379)*.25,z,.47,.511,h*.405,.294,'c3a06d','brick')
        start=(1.04,7.421,1.04,1.04)[i]
        stop=(l-1.04,l-1.04,l-5.469,l-1.04)[i]
        f.box((start+stop)/2,z+h*.218,.647,stop-start,.154,.952,'e9e4d8','frame')
        f.box((start+stop)/2,z+h*.187,1.072,stop-start,.095,.209,'b7b1a1','metal')
    f.band(t+.166,.158,.509,.499,'cdad79','brick')
    f.band(t+.464,.22,.087,.654,'e4ded2','frame')
    f.box(.486,(t+b)/2,.394,.969,t-b+.532,.83,'c6a574','brick')
    f.box(l-.424,(t+b)/2,.391,.872,t-b+.532,.82,'706963','brick')


def facade(f,b,t):
    if f.l<1:return
    if (-1.6<f.a<-1.47 and f.l>34) or (abs(f.a)<.15 and f.l>19):
        corridor(f,b,t)
    elif abs(f.a)<.071 and f.l<14:
        f.band((b+t)*.5,.143,t-b,.382,'e4ded5','stone')
        for k in range(4):
            z=b+(t-b)*k/4
            f.glass(f.l*.5,z+1.758,.332,f.l*.78,2.728,7,'466477',.066,True)
            f.band(z-.045,1.364,.421,3.353,'e7dfd0','stone')
            f.band(z+.016,2.984,.813,.237,GREY,'slate')
            rail(f.w,f.at(0,2.966),f.a,f.l,z+.438,.864,True)
            f.box(f.l-.412,z+1.77,1.119,.716,3.651,2.41,STRIPE,'brick')
        f.band(t-.149,1.551,.59,3.767,GREY,'slate')
    elif 1.58<f.a<1.66 and f.l>43:
        classroom(f,b,t)
    elif -.85<f.a<-.6:
        fins(f,b,t,True)
    elif .75<f.a<1.1:
        # Beyond the fluted wall the set-back, shadowed stair has
        # three paired flights opening towards the gallery.
        f.band((b+t)/2,.135,t-b+.459,.32,'555455','slate')
        stairwell(f,b,t,f.l-3.51,4.215,True)
        for i in range(4):
            z=b+i*(t-b)/4
            f.box(f.l-1.026,z+.214,1.574,2.145,.992,3.152,GREY,'slate')
            f.box(f.l-1.027,z+.919,3.019,2.152,.77,.215,CREAM,'brick')
    elif 2.38<f.a<2.53:
        corridor(f,b,t)
    elif -2.45<f.a<-2.1 or f.l<13:
        fins(f,b,t)
    else:
        n=max(3,round(f.l/3.873))
        step=f.l/n
        f.band((b+t)*.5,.061,t-b,.144,'9c8d80','stone')
        for k in range(4):
            z=b+(k+.5)*(t-b)/4
            for j in range(n):
                x=(j+.5)*step
                f.glass(x,z,.237,step-.276,2.34,3,'456e7b',.062,True)
                f.box(x-step*.5,z,.471,.312,3.71,.933,GREY,'slate')
            f.band(z+1.464,.5,.598,1.108,STRIPE,'brick')
            f.band(z-1.459,.311,.63,.672,GREY,'slate')
            f.band(z+1.815,.53,.1,1.33,'d2cabe','metal')


def dormant_tree(w,q,ground,height,rng):
    """Short, tapered forks. Living Area 4 shows these without a canopy."""
    split=height*rng.uniform(.19,.31)
    w.item('stem',q,ground+split*.5-.011,.113,.111,split+.041,'625547',height,'bark')
    twist=rng.uniform(0,2*pi)
    for k in range(5):
        a=twist+k*2.399+rng.uniform(-.34,.31)
        r=shift(q,a,rng.uniform(.226,.67))
        stem=(*r,ground+height*rng.uniform(.491,.728))
        elbow=(*shift(q,a-.17,.215),ground+split+(stem[2]-ground-split)*.525)
        twig(w,(*q,ground+split),elbow,.071,'65513c')
        twig(w,elbow,stem,.047,'675441')
        for j in range(4):
            angle=j*1.82+a+rng.uniform(-.34,.345)
            v=shift(r,angle,rng.uniform(.151,.416))
            tip=(*v,stem[2]+height*rng.uniform(.12,.204))
            bend=(*shift(r,angle+rng.uniform(-.438,.368),.124),stem[2]+.083)
            twig(w,stem,bend,.038,'594739')
            twig(w,bend,tip,.028,'5b4938')
            for s in (-1,1):
                off=shift(v,angle+s*.826,rng.uniform(.099,.206))
                end=(*off,tip[2]+rng.uniform(.095,.255))
                twig(w,tip,end,.019,'796754')
                leaf=shift(off,angle+s*1.123,.08)
                twig(w,end,(*leaf,end[2]+rng.uniform(.043,.168)),.011,'6a573e')
                if rng.random()<.54:
                    fork=shift(off,angle-s*.921,.118)
                    twig(w,end,(*fork,end[2]+.106),.013,'655042')


def planted_roof(w):
    """Terrace with grass, curved paving, concrete seats and planted courts."""
    from .grounds import bench
    from .roof_walk import promenade
    rng=Random(2631)
    w.use('Podium_garden')
    podium=w.sites['T29_SSAC_PODIUM'][2]
    cut=CUTS
    blocks=shapely.union_all([w.sites[k][2] for k in ('V25','V26','T29')])
    grass,ground=promenade(w,podium,blocks,rng)
    remaining=grass
    # The saplings stand in roof planters above an occupied building.
    # They have their own shallow raised beds, separate from the terrain trees.
    for x,y in [(-79,58.21),(-81.825,68.67),(-82.127,75.699),(-57.2,65.178),
                (-66.4,78.91),(-53.118,71.379),(-42.905,80.187),(-46.66,64.305),
                (-71.085,50.11),(-61.29,42.257),(-60.955,58.16),(-47.911,44.83),
                (-44.636,40.712),(-29.033,42.186),(-35.183,32.415),(-30.684,62.46)]:
        point=Point(x,y)
        if not grass.contains(point) or (-69<x<-45 and y<50):continue
        h=rng.uniform(2.09,3.312)
        q=(x,y)
        # Distinct from the low, round shrubs below. Their small crowns
        # grow from one tapered trunk above the occupied podium.
        material='68543f'
        angle=2.399*x+y
        w.item('stem',q,ground+.211*h,.109,.11,h*.45,material,angle,'bark')
        leaf=rng.choice(('719144','628141','70924d'))
        profile='rounded_'+str(int(abs(x*137+y*17))%4)
        canopy.crown(w,profile,q,ground,h*.716,h*.828,h*.81,h*.68,angle,material,leaf)
    # V25 on the left, V26 beyond it and T29 on the right. These are
    # sight-line estimates for the grass on the residence side of the
    # promenade. Keep the model paths and occupied roofs unchanged.
    pruned=Random(1507)
    for x,y,h in [(-54.995,39.974,2.121),(-60.051,43.127,2.235),(-62.31,48.261,2.131),
                  (-50.702,42.913,2.267),(-67.066,47.51,2.245),(-65.872,52.101,2.438),
                  (-51.325,70.692,1.812),(-49,71.54,1.88),(-44,68.72,2.07),(-45.77,68.92,1.674),
                  (-53.55,73.25,1.953),(-38.3,72.14,1.894),(-40.293,73.465,1.77),(-45.134,82.1,1.922)]:
        if grass.contains(Point(x,y).buffer(.76)):
            dormant_tree(w,(x,y),ground,h,pruned)
    for x,y,h,d in [(-52.06,39.105,1.091,1.574),(-53.741,42.875,.946,1.32),
                    (-57.22,44.684,.99,1.432),(-59.067,46.072,.86,1.312),
                    (-60.717,41.442,1.124,1.484),(-64.811,43.072,.858,1.217),
                    (-65.82,50.65,1.025,1.386)]:
        if grass.contains(Point(x,y).buffer(d*.56)):
            clipped_shrub(w,(x,y),ground,h,d,pruned.choice(('546e22','437223','5c8033')),pruned.random()*2*pi)
    for q in ((-56,75.171),(-50.541,67.597),(-45.719,71.436),(-38.543,76.312)):
        if not grass.contains(Point(q)):continue
        w.box(q,ground+.215,1.257,1.197,.434,'b6b5ac',.021,'frame')
        w.box(q,ground+.452,1.38,1.344,.105,'d5d4cd',.021,'stone')
        w.box(q,ground+.517,.681,.67,.038,'747e80',.021,'screen')
        shrub(w,shift(q,1.48,-1.07),.815,ground,'657537','clipped',1.26,1,rng=pruned)
    for j in range(45):
        x,y=rng.uniform(-91,-27),rng.uniform(32,84)
        if (-72<x<-41 and 32<y<54) or not grass.contains(Point(x,y).buffer(.922)):continue
        shrub(w,(x,y),rng.uniform(.69,1.079),ground,
              rng.choice(('576d2a','4e752f','70923b','597431')),'clipped',rng.uniform(1.091,1.35),1,rng=pruned)
    for p,a in (((-60.02,57.465),1.134),((-50.41,51.763),-.352),((-84.08,65.19),.22),
                ((-48.14,79.794),.011),((-30.13,51.78),.21),((-24.19,54.11),.123)):
        if not remaining.contains(Point(p).buffer(1.482)):continue
        bench(w,p,a,BASE+.063,False)
        w.box(p,ground+.178,2.014,.647,.334,'cccac1',a,'stone')
    from .roof_walk import bollards
    bollards(w,grass,ground)
    # Keep the balustrade open at both stair heads and the bridge.
    from .gateway import clinic_corner
    rim=podium.boundary.difference(blocks.buffer(.14)).difference(cut.buffer(.864)).difference(clinic_corner())
    rim=rim.difference(LineString(WAYS[1091010375]['xy']).buffer(2.58))
    for g in shapely.get_parts(rim):
        for p,q in zip(g.coords,list(g.coords)[1:]):
            a=atan2(q[1]-p[1],q[0]-p[0])
            length=LineString([p,q]).length
            rail(w,p,a,length,BASE,1.235,True)
