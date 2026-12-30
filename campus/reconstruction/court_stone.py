"""Stone courses, gallery edges and planted quays between T4 and the LRC.

A different setting-out line is visible on each of the two floors. On
the lower floor the seat ends, drain covers and planting line up with
the T4 stair. On the upper terrace the paving turns towards T5. Use
the top and oblique views together. No extra stair or change in floor
height is implied by a change of colour in those views.
"""
from math import atan2,dist,ceil
from random import Random
import shapely
from shapely.geometry import LineString,Polygon
from .model import shift,parts,shade
from .facade import Elevation
from .court_wings import rect
from .stonework import flags
from .circulation import add_walls

# In this frame u increases towards the society rooms. Positive v is
# across the court towards the T4 building. All four beds use that frame.
def grid(f):
    return Elevation(f.w,f.at(-18.875,-18.702),f.a+.302,49.84,clip=False)


# The top edge of the retaining wall steps back *behind* the planted
# shelves. The two original map points on either side stay in place.
RECESS=((-15.477,3.441),(-15.72,.682),(-5.377,.682),(-5.377,6.614),
        (-3.388,6.614),(-3.388,9.862),(-2.122,9.862),(-2.122,12.361),
        (-8.936,12.361),(-9.968,20.201))


def inlet(f):
    g=grid(f)
    return Polygon([g.at(*v) for v in (*RECESS,(-16.,20.026),(-17.,5.437))])


# The red planting is interrupted by a lower course of dark leaves. A
# second short shelf projects from the right-hand corner of the quay.
# The heights are illustrative, relative to the existing water plane.
SHELVES=(
    (-16.147,-5.309,.613,3.648,.964,'493a31'),
    (-14.382,-5.313,3.632,4.743,.883,'554233'),
    (-12.72,-8.446,4.734,6.621,.724,'4b392b'),
    (-11.292,-3.343,6.578,8.915,.918,'853431'),
    (-10.126,-3.328,8.887,9.896,.732,'793736'),
    (-12.451,-11.238,7.987,8.896,.568,'698343'),
    (-6.141,-2.066,9.84,12.442,.759,'503b2e'),
    (-8.376,-6.137,9.89,12.384,.586,'784931'),
    (-7.854,-3.117,20.93,24.462,.861,'732c24'),
    (-3.153,1.086,22.582,26.124,.893,'482f21'),
)


def planters(w,f):
    from .trees import shrub
    rng=Random(7716)
    g=grid(f)
    w.use('Waterfront_shelves')
    # Precast ashlar edging separates soil and water. The dark line at
    # water level continues around each projecting end.
    edge=LineString([g.at(*pt)for pt in RECESS])
    for p,q in zip(edge.coords,list(edge.coords)[1:]):
        face=Elevation(w,p,atan2(q[1]-p[1],q[0]-p[0]),dist(p,q),clip=False)
        face.band(.618,.007,1.112,.124,'918d85','surface')
        face.band(.201,.039,.112,.17,'484b47','stone')
        face.band(1.207,.004,.119,.207,'c8c5bc','surface')
        for j in range(1,ceil(face.l/1.328)):
            face.box(j*1.328,.698,.073,.013,1.038,.018,'757065','metal',1)
    add_walls(w,[(edge.buffer(.126),.127,1.587)])
    for i,(a,b,c,d,h,color) in enumerate(SHELVES):
        planter=rect(g,a,b,c,d)
        # On the projecting eastern shelf clip the back against the actual
        # angle of the quay, so that the raised path remains unobstructed.
        if i>=8:planter=planter.intersection(w.lakes.buffer(.061))
        if planter.is_empty:continue
        w.slab(planter,.033,h-.095,'a19f94','stone')
        w.rim(planter,.139,.256,.075,'636c62','stone')
        w.rim(planter,h-.107,h,.124,'d5d4c9','surface')
        plants=planter.buffer(-.11,join_style=2)
        w.slab(plants,h-.108,h-.032,shade(color,.717),'surface')
        u=a+.263
        while u<b-.12:
            v=c+.215
            while v<d-.08:
                p=g.at(u+rng.uniform(-.076,.076),v+rng.uniform(-.071,.071))
                v+=.299
                if not plants.contains(shapely.Point(p)):continue
                tone=shade(color,rng.uniform(.83,1.245))
                if i in (3,4,8) and rng.random()<.21:tone=rng.choice(('aa473e','ac6753','678341'))
                shrub(w,p,rng.uniform(.23,.521),h-.042,tone,'bush',.555,0)
                if rng.random()<.23:
                    shrub(w,p,rng.uniform(.423,.647),h-.012,shade(tone,1.165),'tuft',.424,1)
            u+=.318
        add_walls(w,[(planter,.107,h+.535)])
        w.exclusion.append(planter)


def upper(w,f,band,opening,z):
    """Turn the stone coping around the chamfer, leaving both stairs open."""
    from .society_court import link
    w.use('T5')
    edge=LineString([f.at(*p)for p in ((-17.75,-34.758),(-12.181,-37.518),(11.342,-33.413))])
    # The last angled piece is carried over the society windows. A recessed
    # grey strip sits between a pale top slab and the lower projecting lip.
    for a,b in zip(edge.coords,list(edge.coords)[1:]):
        g=Elevation(w,a,atan2(b[1]-a[1],b[0]-a[0]),dist(a,b),clip=False)
        for h,d,t,breadth,col,kind in [
            (-.075,.021,.138,.421,'d6d6ce','surface'),
            (-.221,-.067,.171,.431,'949593','slate'),
            (-.369,.035,.14,.514,'cbcac2','surface'),
            (-.462,-.157,.067,.334,'747576','metal')]:
            g.band(z+h,d,t,breadth,col,kind)
        for j in range(1,ceil(g.l/1.392)):
            u=j*1.392
            g.box(u,z-.071,.237,.013,.137,.012,'959697','metal',1)
            g.box(u,z-.383,.292,.013,.118,.018,'888d8a','metal',1)
    # Parallel thresholds around the inside corner. Continue across the
    # stair head towards the LRC, tapering out under the T5 portico.
    guide=link(f,(-12.181,-37.518),(11.342,-33.413))
    gallery=edge.buffer(8.742,join_style=2,cap_style=3,single_sided=True)
    gallery=gallery.intersection(w.teaching.union(band)).difference(opening)
    gallery=gallery.intersection(Polygon([f.at(*v) for v in [
        (-24.5,-33.782),(-24.68,-40.262),(-11.892,-48.192),(14.114,-41.542),
        (15.831,-32.801),(11.172,-33.134),(-11.871,-37.321),(-17.664,-34.343)]]).buffer(0))
    for inner,outer,tone,seed in ((0,3.357,'c9c8c2',123),(3.357,8.742,'acaca9',332)):
        zone=gallery.intersection(edge.buffer(outer,join_style=2,cap_style=3))
        if inner:zone=zone.difference(edge.buffer(inner,join_style=2,cap_style=3))
        w.slab(zone,z-.012,z+.018,'a3a29b','surface')
        flags(w,zone,z+.024,guide.start,guide.a,.604,palette=lambda i,j:tone,seed=seed)
    for d,width,col in ((.18,.239,'d1cec6'),(.427,.064,'a29e99'),(.568,.098,'c0c1bb'),(3.386,.071,'adaea6')):
        line=edge.offset_curve(d,join_style=2)
        seam=line.buffer(width*.5,join_style=2,cap_style=2).intersection(gallery)
        w.slab(seam,z+.022,z+.034,col,'surface')
    w.use('T4')


def paving(w,f,apron,z):
    """Square granite units set out alongside the long lower beds.

    The outer rows fan out slightly beneath the T4 cantilever. Their
    softer runs of contrasting granite stop at the actual lake edge.
    """
    g=grid(f)
    # Some paving continues below the projecting upper storey.
    area=Polygon([g.at(*p)for p in ((-16.37,.24),(-6.68,-7.218),(-4.362,-14.477),
         (5.85,-15.032),(12.012,-15.927),(32.12,-6.381),(31.105,4.227),
         (26.82,12.719),(16.208,11.847),(12.54,23.154),(8.216,29.274),
         (-10.257,23.978),(-16.47,12.479))])
    area=area.intersection(apron)
    w.slab(area,z-.027,z-.009,'969695','surface')
    # Long courses are gently different in tone. The finest, paler
    # strips are only one stone wide and run out between the trees.
    def stone(i,j):
        if j in (-8,-7,7,8,16,17):return 'c5c4c0'
        if j in (-2,-1,0,1,2,20,21,26,27,28):return 'aeafaf'
        if j in (-16,-15,5,6,14,15,22,23):return 'cecdc9'
        if j<0:return 'b6b7b6'
        return 'bdbebb'
    fan=area.intersection(Polygon([g.at(*v)for v in [(11.283,12.14),(-10.46,23.27),
        (-10.371,31.45),(12.464,31.332),(16.71,12.243)]]))
    inner=area.difference(fan)
    flags(w,inner,z,g.start,g.a,.599,palette=stone,seed=642,dated=True)
    # Paving courses on the angled section return square to the T4 wall.
    if not fan.is_empty:
        def quay(k,j):return ('b5b6b5','bcbdba','c8c7c3','bfc1c2','b0b1b1','b2b3b4','b4b5b5','b6b7b8','c5c5c4')[j%9]
        flags(w,fan,z,f.start,f.a,.599,palette=quay,seed=662,dated=True)
    return area
