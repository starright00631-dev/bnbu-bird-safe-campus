"""Upper promenade leading from Zhonghe Square to the cultural cluster.

Two routes share this footprint. The shop doors, service lane and waterfront
trees are on the lower one. The theatre, gallery and circular viewing bench
are reached from the striped upper pavement. The noses of the decks and
the position of the piers are estimates from the high and low lake views.
"""
from math import asin,atan2,ceil,cos,dist,pi,sin,tau
from random import Random
import shapely
from shapely.geometry import LineString, Polygon, Point

from .circulation import add_walls
from .facade import Elevation,WHITE
from .grounds import grade
from .library import funnel_lamp
from .model import shift,shade,edges,path_points
from .quayside import (arc,safety,circle,polar,st,R,END,OUTSIDE,CX,CY)
from .square import (at,uv,pad,shape,panel,surface,column,AXIS,SQUARE,LOW,DOCK)
from .trees import shrub

BEIGE='e1d9cb'
GREY='aaa9a8'


def paved(w,deck):
    """A pair of dark stone bands alternates with a ten-foot pale strip."""
    w.slab(deck,SQUARE-.182,SQUARE+.007,BEIGE,'paving')
    # The pattern changes direction under the gallery.
    for j in range(11):
        x=25.51+j*6.069
        tile=deck.intersection(pad(x,x+2.884,-104.,-7.18))
        w.slab(tile,SQUARE+.005,SQUARE+.021,GREY,'paving')
        for offset in (.945,1.89):
            strip=tile.intersection(pad(x+offset,x+offset+.012,-104.,-7.19))
            w.slab(strip,SQUARE+.017,SQUARE+.025,'858587','metal',1)
        if x>45.48:continue
        edge=deck.intersection(pad(x,x+6.034,-21.185,-7.2))
        for k in range(6):
            y=-8.974-2.274*k
            lo=deck.intersection(pad(x,x+2.888,y,y+.97))
            w.slab(lo,SQUARE+.019,SQUARE+.034,'e4dfd1' if (j+k)%3 else 'c3bbb1','paving')
            if k in (0,2,3)or j%2:
                w.slab(edge.intersection(pad(x+2.872,x+6.061,y,y+.871)),
                       SQUARE+.006,SQUARE+.022,'b9b8b1','paving')
    for k in range(15):
        y=-8.86-k*5.275
        w.slab(deck.intersection(pad(26.,102.,y,y+.018)),SQUARE+.008,SQUARE+.024,'a7a6a0','stone',1)
    # Expansion joints and square drain gratings, recessed slots.
    for x,y in ((29.264,-15.3),(32.638,-21.67),(44.77,-27.771),(52.43,-38.414),
                (63.134,-42.78),(63.134,-55.34),(68.46,-70.23),(74.441,-75.08)):
        panel(w,x,y,SQUARE+.029,.384,.612,.032,'797b7a','metal',1)
        for i in range(7):panel(w,x,y-.241+i*.081,SQUARE+.051,.271,.022,.018,'444443','screen',1)


def balcony(w):
    # The very first bend starts beside the back of the plaza display.
    # It must not close off the lower lane or the two stair heads.
    first=[(27.983,-7.205),*arc((27.792,-15.674),(27.755,-17.9),(29.242,-19.021),6),
           *arc((39.154,-27.79),(42.267,-30.371),polar(R,2.172),11)]
    head=asin((END-.041)/R)-.654
    drum=[polar(R,2.172-i*(2.172-head)/15) for i in range(1,16)]
    returns=[*w.shop_cheek[::-1],*arc((63.141,-74.131),(63.953,-77.18),(67.076,-77.913),8),
             (82.57,-80.784),(87.276,-85.44)]
    apron=shape(*first,*drum,*returns,(96.731,-96.66),(104.735,-95.61),(106.82,-78.926),
                (92.238,-57.116),(92.238,-20.597),(50.815,-19.422),(49.18,3.284),
                (46.19,2.934),(45.31,-6.78))
    # Retain the shared top plane without overlapping the skin of the drum.
    deck=apron.difference(circle(R-.032)).difference(w.square_apron)
    w.slab(deck,SQUARE-.544,SQUARE-.167,'dfddd5','frame')
    paved(w,deck)
    surface(w,deck.buffer(.012),SQUARE,True)
    safety(w,first)
    safety(w,returns)
    w.exclusion.append(apron.buffer(1.156))
    w.theatre_walk=apron
    for q in ((28.491,-14.929),(34.484,-22.793),(61.862,-49.457),
              (60.734,-61.217),(63.691,-73.405),(77.638,-79.428)):
        funnel_lamp(w,at(*q),SQUARE+.018)
    # A row of menu boards follows the projecting fascia. The names
    # reflect the dated photographs. The glazing is recessed behind them.
    names=[("我选我味","c36938","51362c"),("时光鲜果","80ae3a","faf5ea"),
           ("遇见小面","b13d39","fcf4ed"),("McCafé","d99f64","694326"),
           ("STARBUCKS","efeee5","106446"),("Pizza Hut","b13332","fff5ee")]
    p,q=at(39.154,-27.79),at(29.242,-19.021)
    angle=atan2(q[1]-p[1],q[0]-p[0])
    length=dist(p,q)
    f=Elevation(w,p,angle,length,clip=False)
    pitch=length/6
    for j,(name,c,ink) in enumerate(names):
        x=(j+.5)*pitch
        f.box(x,4.587,.173,pitch-.087,.835,.129,c,'surface')
        f.sign(name,4.601,.242,pitch*.859,.46,ink,x)
    shops(w)
    for a,b in zip(first[-10:],first[-9:]):
        p,q=at(*b),at(*a)
        f=Elevation(w,p,atan2(q[1]-p[1],q[0]-p[0]),dist(p,q),clip=False)
        f.band(SQUARE-.61,.135,.637,.083,'ebe8dd','frame')
    return deck


def benches(w):
    """An inset green strip on the theatre side has two short timber seats."""
    from .grounds import bench
    rng=Random(37514)
    garden=shape((47.7,-21.12),(47.44,-24.09),(55.07,-24.263),(55.,-26.074),
                 (67.726,-26.598),(67.813,-24.219),(64.793,-24.11),(64.723,-21.663))
    w.slab(garden,SQUARE+.019,SQUARE+.324,'b2ab9e','stone')
    w.slab(garden.buffer(-.082),SQUARE+.318,SQUARE+.731,'5d842a','meadow')
    add_walls(w,[(garden,SQUARE,SQUARE+.981)])
    for x,y in ((50.918,-24.282),(56.743,-26.451),(66.152,-26.881)):
        bench(w,at(x,y),AXIS+.033,SQUARE+.013,False)
    for i in range(690):
        p=at(rng.uniform(47.56,67.74),rng.uniform(-26.591,-21.19))
        if garden.contains(Point(p)):
            shrub(w,p,rng.uniform(.201,.502),SQUARE+.582,
                  rng.choice(('6e952d','638a25','94ab2c','7b992f')),width=.584,lod=1)
    for i in range(3):
        for j in range(43):
            p=at(58.11+j*.152,-22.79+i*.393)
            shrub(w,p,.712,SQUARE+.749,'426322',width=.871)
    for u,v in ((55.409,-25.54),(63.051,-24.946)):
        panel(w,u,v,SQUARE+1.03,.089,.082,1.862,'959687','metal')
        panel(w,u,v,SQUARE+1.652,.396,.144,.664,'ced2d0','metal')
        panel(w,u,v-.082,SQUARE+1.69,.327,.021,.477,'4d8ca0','mark',1)


def foreshore(w):
    # The shore offsets deliberately start at the mapped water, which also
    # constrains how far towards the steps the accessible lower floor reaches.
    shore=shape((12.157,-32.693),(12.157,-37.665),(24.631,-43.895),
                (31.64,-63.454),(43.956,-73.957),(68.73,-75.34),
                (89.464,-76.06),(95.452,-57.075),(95.452,-20.166),
                (46.03,-18.014),(45.913,.212),(31.847,.415),(24.508,-15.091),
                (22.424,-23.857),(22.744,-32.747))
    # Three shallow limestone courses wrap under the tops of the two trees.
    w.exclusion.append(shore.buffer(1.215))
    lip=shore.intersection(pad(15.81,65.114,-72.86,-32.715))
    widths=(.017,.579,1.142,1.69)
    stones=('b7b3a5','c8c6bc','d8d7cc','deddd3')
    heights=(.268,.454,.639,LOW)
    for i in range(3):
        g=lip.difference(w.lakes.buffer(widths[i],quad_segs=4)).intersection(
            w.lakes.buffer(widths[i+1]+.01,quad_segs=4))
        w.slab(g,-.324,heights[i]-.052,'a19b8d','stone')
        w.slab(g,heights[i]-.057,heights[i],stones[i],'paving')
        surface(w,g,heights[i])
        for p in shapely.get_parts(w.lakes.buffer(widths[i]+.111,quad_segs=4).boundary.intersection(lip)):
            if p.length<.32:continue
            for q,angle in path_points(p,1.37):
                w.box(q,heights[i]+.004,.014,.818,.009,'817f76',angle,'stone',1)
    floor=shore.difference(w.lakes.buffer(.019)).difference(lip.intersection(w.lakes.buffer(widths[-1])))
    floor=floor.difference(w.lower_concourse)
    w.slab(floor,-.168,LOW-.096,'a9a397','stone')
    w.slab(floor,LOW-.102,LOW,'cfcbc1','paving')
    surface(w,floor.buffer(.014),LOW)
    # The upper promenade shelters a service lane. The outer walk alone
    # is exposed to daylight. Its trapezoidal pieces are fitted to the bank.
    lane=LineString([at(*q)for q in ((37.017,-2.826),(36.133,-12.394),(38.639,-17.967),
                     (58.142,-32.063),(69.573,-40.741),(68.13,-60.219),(72.55,-68.138))])
    cover=lane.buffer(2.289).intersection(w.theatre_walk).difference(w.sites['QUAY'][2])
    w.slab(cover,LOW-.006,LOW+.012,'aaa8a2','paving')
    w.rim(cover,LOW+.009,LOW+.021,.148,'797c7c','stone')
    for s in (-1,1):
        edge=lane.offset_curve(1.758*s).intersection(w.theatre_walk)
        w.slab(edge.buffer(.039),LOW+.009,LOW+.028,'e6d59a','mark')
    for j in range(9):
        poly=pad(22.459,38.99,-25.612-j*.89,-25.607-j*.89).intersection(floor)
        w.slab(poly,LOW,LOW+.011,'807d75','metal',1)
    for u,v in ((33.998,-33.38),(28.505,-31.634)):
        q=at(u,v)
        bed=Point(q).buffer(1.184,quad_segs=9)
        w.slab(bed,LOW+.002,LOW+.044,'654931','stone')
        w.rim(bed,LOW+.027,LOW+.099,.088,'807c70','stone')
        w.streetProps.append(('tree',q,LOW+.022,6.677 if u<30 else 7.863))
        rng=Random(round(u))
        for j in range(56):
            p=shift(q,rng.uniform(0,tau),rng.uniform(.34,.97))
            shrub(w,p,.221,LOW+.036,'466d29','tuft',.453,1)
    for p in ((24.32,-30.506),(39.89,-61.113),(52.585,-63.944)):
        funnel_lamp(w,at(*p),LOW+.015)
    # A handful of the darker utility covers and channel grates.
    for u,v in ((26.41,-26.86),(31.114,-29.115),(35.717,-43.331),(55.629,-60.022),(63.38,-67.37)):
        q=at(u,v)
        w.pole(q,LOW+.001,LOW+.022,.286,'7e807a','metal')
        w.pole(q,LOW+.017,LOW+.029,.248,'97988f','metal')
        for j in range(5):
            panel(w,u-.142+j*.071,v,LOW+.032,.027,.233,.008,'5f605a','screen',1)


def underside(w,deck):
    from .society_court import pipe
    # Cast beams and service pipes follow the same bays as the arcade.
    for x in (29.389,32.918,40.199,47.36,54.521,61.682,65.277,72.441,79.602,86.763):
        for g in shapely.get_parts(deck.intersection(LineString([at(x,-6.18),at(x,-83.89)]))):
            if g.length<.94:continue
            a,b=g.coords[0],g.coords[-1]
            w.bar((*a,4.448),(*b,4.448),.564,.406,'d8d7ce','frame')
            if x in (32.918,47.36,65.277,79.602) and g.length>4.41:
                pipe(w,a,b,4.018,0,.098)
                pipe(w,shift(a,AXIS,.271),shift(b,AXIS,.271),4.018,0,.069)
            for q,angle in path_points(g,4.913,.74):
                r=shift(q,AXIS,.924)
                if not deck.contains(Point(r).buffer(.622)):continue
                w.box(r,4.582,.284,1.021,.123,'797d7c',AXIS,'metal',1)
                w.box(r,4.509,.212,.96,.047,'ffe6bc',AXIS,'lamp')
    for x,y in ((28.29,-16.47),(30.82,-12.316),(34.83,-22.726),
                (40.199,-20.713),(40.199,-27.312),(43.314,-7.815),(47.36,-16.847),
                (49.228,-28.472),(56.126,-39.948),(62.897,-44.183),(63.62,-52.29),
                (63.58,-61.43),(64.911,-70.676),(73.317,-65.643),(77.047,-77.832)):
        column(w,x,y,LOW,SQUARE-.444,.543)
        panel(w,x,y,SQUARE-.665,.693,.705,.257,'d0d0c8','frame')
    entry=[(41.065,-35.26),(43.86,-31.073),(49.337,-29.145),(59.915,-35.053),
           (64.138,-43.355),(61.3,-48.336)]
    # Shaded glass shopfronts return towards the angled service lane.
    for a,b in zip(entry,entry[1:]):
        p,q=at(*a),at(*b)
        f=Elevation(w,p,atan2(q[1]-p[1],q[0]-p[0]),dist(p,q),clip=False)
        f.band(2.61,.008,3.61,.221,'474846','slate')
        f.glass(f.l*.5,2.511,.16,f.l-.109,3.242,ceil(f.l/1.53),'314c57',.062,True)
        f.band(1.09,.227,.431,.123,'707675','metal')
        f.band(4.248,.217,.402,.419,'94938e','metal')
        f.band(2.139,.231,.046,.061,'6794ab','mark')
        for i in (-1,1):
            f.box(f.l*.5+i*.12,2.041,.308,.056,.561,.112,'9da4a5','metal',1)
    block=shape(*entry,(49.91,-42.418))
    w.slab(block,.735,4.527,'484443','slate')
    add_walls(w,[(block,LOW,4.518)])


def promenade(w):
    w.use('Theatre_promenade')
    deck=balcony(w)
    benches(w)
    w.use('Lakeside_terrace')
    foreshore(w)
    underside(w,deck)
    from .lake_letters import dates
    dates(w)


def shops(w):
    """Two recessed glazed units plus a taller dark return to the café."""
    # The lower route to the square turns north beyond the last sign.
    p,q=at(41.33,-29.41),at(31.187,-19.989)
    run=dist(p,q)
    a=atan2(q[1]-p[1],q[0]-p[0])
    f=Elevation(w,p,a,run,clip=False)
    # Confine the enclosed volume to the band between this shopfront
    # and the service lane running obliquely behind it.
    shell=Polygon([f.at(0,-1.345),f.at(run,-1.345),f.at(run,-3.178),f.at(0,-4.18)])
    w.slab(shell,LOW-.15,4.223,'333c42','slate')
    for x,size in ((.051,6.76),(6.855,run-6.901)):
        f.glass(x+size*.5,2.578,-1.259,size,3.412,6,'2d464d',.052,True)
        f.box(x+size*.5,4.147,-1.176,size,.44,.379,'403b3d','metal')
        f.box(x+size*.5,2.035,-1.201,size,.045,.041,'92b8be','mark')
        for n in (1,2):
            u=x+(n+.5)*size/6
            f.box(u,2.717,-1.153,.558,1.162,.06,'854134' if n==1 else 'ece7d7','mark',1)
        for s in (-1,1):
            f.box(x+size*4/6+s*.098,2.241,-1.127,.042,.815,.094,'c4bcad','metal')
    for u in (.018,6.797,run-.043):
        f.box(u,2.512,-1.127,.166,3.277,.571,'827467','metal')
    for x in (1.42,3.62,5.82,8.13,10.35,12.56):
        f.box(x,4.467,-.492,.862,.061,.189,'fff7d6','lamp',1)
    add_walls(w,[(shell,LOW,4.316)])
