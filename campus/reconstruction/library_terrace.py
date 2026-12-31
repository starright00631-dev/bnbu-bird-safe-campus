"""Approach to the original Learning Resource Centre from Zhonghe Square.

Looking from the island, two fans of stone seats rise to the LEFT of
the glass entrance. The interrupted timber seats are much wider at the
bottom. A narrower lit stair is tucked against the glass. The top path
continues between the buildings. Neither tier crosses the pond.

Coordinates are in the stage axes so the lower lane, planted terrace
edge, T1 approach and upper square meet at the same joints. See the wide
BNBU twilight photo, learning gallery and the zoomed vertical tour.
"""
from math import atan2,dist,ceil,pi
from random import Random

import shapely
from shapely.geometry import Polygon,Point,LineString
from .circulation import add_walls
from .facade import Elevation,WHITE
from .land import rail
from .landmarks import stairs
from .model import shade,parts,shift,path_points
from .square import SQUARE,LOW,AXIS,at,uv,pad,shape,panel,surface,guard
from .trees import shrub

TOP=10.826
MIDDLE=(SQUARE+TOP)*.5
STONE='c4c3ba'
FRAME='485659'
WHITE_TILE='e7e6de'
# Two separate straight flights with a paved cross landing. The visible
# band of seating stops short of the middle door in the charcoal wall.
RUNS=((-39.09,-46.056,SQUARE,MIDDLE),(-49.153,-56.036,MIDDLE,TOP))


def rear(x):
    # The braced glass box is rotated 21.46 degrees to the long wing.
    return -38.894-(x+67.339)*.39312


def cheek(x):
    # The narrow steps follow the glass rather than the seat ends.
    return rear(x)+.456


def run(a,b,left,right):
    return shape((a,left(a)),(a,right(a)),(b,right(b)),(b,left(b)))


def walk(w,a,b,z,t):
    # Light strips descend on both sides. The risers follow the long
    # classroom wall and end obliquely at the return glazing.
    count=18
    width=4.847
    p=at(a,cheek(a)+width/2)
    q=at(b,cheek(b)+width/2)
    w.access.setdefault('stairs',[]).append([list(p),list(q),z,t,width*.919])
    for i in range(count):
        start=a+(b-a)*i/count
        end=a+(b-a)*(i+1)/count
        h=z+(t-z)*(i+1)/count
        step=run(start+.009,end,cheek,lambda u:cheek(u)+width+.039)
        w.slab(step,SQUARE-.042,h,STONE,'paving')
        center=cheek(start)+width*.5
        panel(w,start+.011,center,h-.028,.059,width,.074,WHITE_TILE,'frame')
        panel(w,start-.087,center,h+.003,.024,width,.012,'959792','metal',1)
        # Flush, paired lights. Their reflections are visible in the
        # window next to the right-hand stringer.
        for side in (-1,1):
            v=center+side*1.418
            panel(w,start+.026,v,h-.079,.023,.231,.098,'6e726e','metal')
            panel(w,start+.039,v,h-.079,.012,.149,.066,'fff9d1','lamp')
        if i%2==0:
            panel(w,start-.19,center+.779*((i//2)%3-1),h+.002,.384,.012,.011,'93968d','metal',1)
    # Continuous low kerb against the window. No rail through the landing.
    w.bar((*at(a,cheek(a)-.106),z+.071),(*at(b,cheek(b)-.106),t+.071),.209,.328,'bdbdb4','stone')


def bank(w,a,b,z,t,k):
    """Timber sections sit on the pale lip, alternating across ten beds."""
    rng=Random(412+k)
    # Distances from the grey end wall. The last two bays are shorter.
    pads=(((1.89,5.13),(8.13,11.46)),((.24,3.83),(6.137,9.714)),((2.054,6.157),),
          ((4.775,8.981),),((.529,4.106),(8.399,11.286)),
          ((.346,3.516),(6.187,8.961)),((2.729,6.228),),((3.841,7.661),),
          ((.431,3.669),),((1.277,4.749),))
    wall=-28.179
    def limit(x):return cheek(x)+4.846
    for j in range(5):
        u=a+(b-a)*j/5
        U=a+(b-a)*(j+1)/5
        h=z+(t-z)*(j+1)/5
        tread=run(u,U,limit,lambda v:wall)
        w.slab(tread,SQUARE-.021,h-.077,'adaea5','stone')
        cap=run(u+.036,u-.504,limit,lambda v:wall)
        w.slab(cap,h-.114,h,'d8d6cb','stone')
        w.slab(run(u-.499,U,limit,lambda v:wall),h-.082,h-.012,'789444','turf')
        panel(w,u+.014,(wall+limit(u))/2,h-.178,.047,wall-limit(u),.021,'8f9086','metal',1)
        for i in range(1,int((wall-limit(u))/1.171)):
            panel(w,u+.009,wall-i*1.171,h-.248,.014,.018,.407,'929183','metal',1)
        # A few low blades of mondo grass protrude behind the seat edge.
        for i in range(ceil((wall-limit(U))*4.14)):
            pos=at(rng.uniform(U+.108,u-.625),rng.uniform(limit(U)+.12,wall-.149))
            shrub(w,pos,rng.uniform(.083,.147),h-.047,'7d9b44','grass',.381,1)
        for start,end in pads[5*k+j]:
            end=min(end,wall-limit(u)-.071)
            if end-start<.351:continue
            length=end-start
            for r in range(5):
                panel(w,u-.071*r,wall-(start+end)*.5,h+.035,.069,length,.071,shade('976342',1+.026*r),'timber')
            panel(w,u+.051,wall-(start+end)*.5,h-.016,.077,length,.139,'ab6c4f','timber')
            for r in range(ceil(length/.88)):
                v=wall-start-(r+.5)*length/ceil(length/.88)
                for offset in (0,.271):w.pole(at(u-offset,v),h+.064,h+.074,.009,'787363','metal',1)
    add_walls(w,[(run(a,b,limit,lambda v:wall),z,t+.056)])


def upper(w):
    for i,(a,b,z,t) in enumerate(RUNS):
        bank(w,a,b,z,t,i)
        walk(w,a,b,z,t)
    mid=run(RUNS[0][1],RUNS[1][0],lambda x:rear(x)+.142,lambda x:-28.01)
    w.slab(mid,SQUARE-.039,MIDDLE,'c9c7bc','paving')
    surface(w,mid,MIDDLE,True)
    # The roof walk exits on the narrow end of the triangular terrace,
    # continuing straight to the ramp across the teaching green.
    head=shape((-55.98,cheek(-55.98)),(-67.218,-38.794),(-74.39,-35.25),
               (-80.816,-34.17),(-80.837,-27.767),(-55.98,-27.894))
    w.slab(head,SQUARE-.223,TOP,'c5c4ba','paving')
    surface(w,head,TOP,True)
    for i in range(4):
        x=-57.8-i*4.24
        y=rear(x)+.71
        panel(w,x,(y-28.011)/2,TOP+.01,.019,-28.011-y,.019,'9e9e97','metal',1)
    # A sloping window base. The stair runs next to, never behind, this
    # glass. The black-tiled side is detailed separately on the west wing.
    for a,b,z,t in RUNS:
        w.bar((*at(a,rear(a)+.208),z+.18),(*at(b,rear(b)+.208),t+.18),.259,.382,'a3a7a2','stone')


def planted(w,g,base,color,seed,rise=.31):
    rng=Random(seed)
    w.slab(g,base,base+.109,'b2a99c','stone')
    inside=g.buffer(-.048,join_style=2)
    w.slab(inside,base+.107,base+rise*.78,color,'turf')
    for shape_ in parts(inside):
        for p,a in path_points(shape_.exterior,.284,.058):
            shrub(w,p,rng.uniform(.72,1.17)*rise,base+.10,shade(color,rng.uniform(.86,1.185)),'bush',.516,1)
        x,y,X,Y=shape_.bounds
        for j in range(round(shape_.area*5.37)):
            v=rng.uniform(x,X),rng.uniform(y,Y)
            if shape_.contains(Point(v)):shrub(w,v,rng.uniform(.81,1.293)*rise,base+.105,color,'bush',.646,1)


def waterfront(w,p):
    """Wrap the exposed edge around the kink in the archived lake polygon."""
    from .library import funnel_lamp
    edge=[(-23.112,-7.114),(-23.73,-23.589),(-24.031,-57.026),(-16.919,-59.795),
          (-17.916,-62.254),(-28.055,-88.48),(-31.709,-96.968)]
    # The horizontal canopy follows a different line from the balustrade
    # below. This apron lies between them. It does not lead into the lake.
    ledge=shape(*edge,(-33.107,-97.13),(-29.233,-54.033),(-33.26,-27.834),
                (-31.129,-7.114))
    # Fill the triangular turn between the glass cube, lake rail and
    # entrance apron. The two original plan outlines only met at a point.
    turn=shape((-36.86,-49.7),(-30.63,-45.49),(-28.,-48.17),
               (-27.43,-64.21),(-33.723,-64.21))
    full=p.union(ledge).union(turn).union(pad(-31.86,-23.114,-12.137,-6.76))
    w.slab(full,SQUARE-.397,SQUARE-.051,'e7e6de','frame')
    w.slab(full,SQUARE-.052,SQUARE+.007,'c7c6bf','paving')
    surface(w,full,SQUARE,True)
    w.exclusion.append(full.buffer(.541))
    from .stonework import flags
    flags(w,full.difference(p.buffer(.012)),SQUARE+.011,at(-24,-56),AXIS,.643,.637,
          joint=.009,palette=lambda i,j: 'cac9c4' if j%4 else 'c5c5c0',seed=723)
    # Angle change at the library corner. Joint lines in the paved strip
    # turn with the landscaped apron, rather than running into the lake.
    centre=LineString([at(*v) for v in [(-27.45,-6.733),(-28.854,-40.491),
        (-27.66,-47.34),(-27.21,-54.739),(-34.427,-80.761)]])
    strip=centre.buffer(1.817,cap_style=2,join_style=2).intersection(full)
    w.slab(strip,SQUARE+.006,SQUARE+.023,'a0a19e','paving')
    for i,(a,b) in enumerate(zip(edge,edge[1:])):
        guard(w,a,b,SQUARE)
        q=at(*a);end=at(*b)
        w.bar((*q,SQUARE-.098),(*end,SQUARE-.098),.205,.32,WHITE_TILE,'frame')
        mid=LineString([q,end])
        if i in (1,4):
            for pos,angle in path_points(mid,10.51,2.213):
                funnel_lamp(w,shift(pos,angle,0,.674),SQUARE)
        for pos,angle in path_points(mid,1.546,.162):
            w.box(pos,SQUARE-.206,.011,.232,.327,'b5b4ae',angle,'metal',1)
    # Two tapered beds. One faces the steps down to the water and one
    # faces the main entrance. A slim timber pad folds around each bed.
    for i,j in enumerate([
        [(-23.394,-7.542),(-28.737,-9.298),(-27.552,-12.88),(-26.326,-14.74),(-26.322,-23.467),(-23.907,-23.467)],
        [(-24.183,-50.171),(-28.33,-50.831),(-28.48,-53.771),(-21.963,-62.152),(-16.932,-59.851),(-24.052,-56.998)]]):
        base=shape(*j).buffer(0).intersection(full.buffer(-.158))
        if not base.is_valid:base=base.buffer(0)
        planted(w,base,SQUARE+.021,'653741',601+i)
        centre=shape(*([(-23.42,-8.253),(-25.609,-9.302),(-25.707,-21.894),(-23.843,-23.374)] if not i else [
          (-24.1,-51.164),(-26.828,-52.48),(-21.615,-59.854),(-18.28,-59.839),(-24.198,-56.983)])).buffer(0).intersection(base)
        planted(w,centre,SQUARE+.087,'789b39',803+i,.409)
        add_walls(w,[(base,SQUARE,SQUARE+.516)])
    # The small diagonal seat and the triangular green insert in the aerial sit
    # inside the guard, clear of the middle of the walk.
    inset=shape((-27.949,-77.161),(-25.784,-73.927),(-25.588,-68.534)).intersection(full)
    planted(w,inset,SQUARE+.037,'74903f',829,.318)
    add_walls(w,[(inset,SQUARE,SQUARE+.422)])
    for x,v,y in ((-27.386,-11.07,2.269),(-26.706,-75.865,3.15)):
        a=AXIS+(1.222 if y<3 else 2.121)
        q=at(x,v)
        w.box(q,SQUARE+.176,y+.092,.552,.32,'b2ada1',a,'stone')
        for j in range(4):
            w.box(shift(q,a,0,-.163+j*.112),SQUARE+.365,y,.108,.068,'aa7353',a,'timber')
    # Low evergreen strip under the rail.
    g=LineString([at(*q) for q in edge[:3]]).buffer(.534,cap_style=2).intersection(full)
    w.slab(g,SQUARE+.007,SQUARE+.153,'638233','turf')
    from .groundcover import DEEP, border
    border(w,g,SQUARE+.146,892,DEEP,.24)
    for j in range(18):
        x=-31.42+j*.774
        v=-87.432+(x+31.42)*.581
        if full.contains(Point(at(x,v))):panel(w,x,v,SQUARE+.031,.473,.228,.013,'aa9175','paving',1)
    return edge


# The lake polygon follows the outer edge of the low landing. At the upper
# level the rail takes the chord behind it. The two surfaces cannot share
# a single footprint or a single walking height.
BAY=((-24.105,-7.321),(-24.46,-24.095),(-24.875,-40.571),
     (-30.718,-40.691),(-30.718,-54.601),(-24.309,-57.201),
     (-17.516,-59.886),(-18.404,-62.139),(-28.462,-88.306),(-32.301,-97.007))
DOCK=((-17.916,-62.254),(-14.493,-63.676),(-25.549,-89.658),(-28.055,-88.48))


def recess():
    return shape(BAY[1],*BAY[2:7],(-12.,-60.215),(-12.,-26.02))


def landing_plan():
    return shape(*DOCK).union(shape(BAY[7],DOCK[0],DOCK[3],BAY[8]))


def low_landing(w):
    """Timber platform, pale fascia, inset edge lights and threshold."""
    from .stonework import joints
    p=shape(*DOCK)
    w.slab(p,.028,LOW-.04,'b8b4a9','stone')
    w.slab(p,LOW-.055,LOW,'b77151','timber')
    q,r=at(*DOCK[1]),at(*DOCK[2])
    a=atan2(r[1]-q[1],r[0]-q[0])
    joints(w,p,LOW,at(*DOCK[0]),a,.179,3.167,'805339',width=.008)
    ledge=shape(BAY[7],DOCK[0],DOCK[3],BAY[8])
    w.slab(ledge,.16,LOW,'93837b','stone')
    surface(w,landing_plan(),LOW)
    for j in range(7):
        pos=shift(q,a,1.29+j*4.203,.269)
        w.pole(pos,LOW,LOW+.139,.106,'716350','metal')
        w.pole(pos,LOW+.136,LOW+.203,.088,'ffcd87','lamp')
        w.pole(pos,LOW+.2,LOW+.228,.095,'968367','metal')
    for left,right in zip(DOCK,DOCK[1:]):
        x,y=at(*left),at(*right)
        w.bar((*x,.756),(*y,.756),.108,.139,'d3cfbf','frame')
    w.exclusion.append(p)


def under(w,p):
    """Walkway over a recessed water bay, with an independent glazed base."""
    body=p.buffer(-.231,join_style=2).difference(recess())
    wing=shape(*BAY,(-38.51,-94.52),(-34.522,-53.252),(-33.463,-28.54),(-31.624,-7.539))
    block=body.union(wing).buffer(0)
    w.slab(block,.082,SQUARE-.384,'404742','stone')
    add_walls(w,[(block,0,SQUARE-.259)])
    for i,(a,b) in enumerate(zip(BAY,BAY[1:])):
        x,y=at(*a),at(*b)
        g=Elevation(w,x,atan2(y[1]-x[1],y[0]-x[0]),dist(x,y),clip=False)
        if i in (0,4):
            g.band(2.62,.031,4.186,.222,'545459' if i==0 else 'ece9dd','slate' if i==0 else 'frame')
            if i==0:
                g.box(6.079,2.218,.175,2.164,2.906,.091,'97958d','metal')
                g.box(6.079,2.218,.264,.031,2.906,.067,'4d4c46','metal')
                for u in (3.28,13.76):
                    g.glass(u,3.614,.189,1.347,.978,1,'4e6167',.053)
        else:
            n=(0,8,3,12,0,6,2,22,7)[i]
            pitch=g.l/n
            for j in range(n):
                u=(j+.5)*pitch
                if i==3 and j in (6,7):
                    g.box(u,2.679,.111,pitch,4.05,.384,'414548','slate')
                    continue
                door=i==7 and j in (2,3,16,17)
                bars=(1.546,3.461,3.114) if door else (1.546,3.461)
                g.glass(u,2.675,.104,pitch+.004,4.022,1,'45707b' if (j+3*i)%7 else '547480',.061,
                        transoms=tuple((h,None) for h in bars))
                g.box(u,3.461,.214,pitch,.074,.122,'344b50','metal')
                g.box(u,1.546,.201,pitch,.041,.074,'828b85','metal',1)
                g.box(u-pitch/2,2.677,.191,.079,4.182,.187,'374e50','metal')
                if door:
                    g.box(u,3.114,.24,pitch,.106,.144,'434745','metal')
                    g.box(u+(-1 if j%2 else 1)*(pitch*.5-.108),1.972,.317,.037,.65,.066,'cec5ae','metal',1)
                    g.box(u,LOW+.017,.313,pitch,.083,.434,'928b7b','metal')
                elif (i==1 and j in (0,1,4,5,6)) or (i==7 and j in (0,1,5,9,10,14,18,19,20)):
                    drop=1.652 if j%3 else 1.053
                    g.box(u,4.617-drop*.5,.229,pitch-.119,drop,.037,'98a7a5','metal',1)
                    for k in range(1,8):g.box(u,4.618-drop*k/8,.253,pitch-.12,.014,.019,'748482','metal',1)
            g.box(g.l,2.673,.197,.081,4.175,.166,'304047','metal')
        g.band(.381,.123,.756,.349,'c4bdaf','stone')
        g.band(.097,.147,.112,.399,'62584c','stone')
        g.band(SQUARE-.431,.146,.226,.439,'dbd9d0','frame')
    low_landing(w)


def stairs_and_walk(w,p):
    under(w,p)
    waterfront(w,p)
    upper(w)
