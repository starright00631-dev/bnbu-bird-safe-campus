"""Walks at the activity centre, 琢乐汇 and the two Bo Ya housing wings.

Only the plan, connectivity, storey labels and the direction of the V26
stairs come from the map. The number of treads, slopes and headroom are
estimates. Use one physical section for each cut, landing and walk track.
"""
from math import atan2,dist
import shapely
from shapely.geometry import LineString,Point,Polygon
from .catalogue import WAYS
from .circulation import add_walls
from .facade import Elevation
from .grounds import grade,span
from .landmarks import stairs
from .levels import strip,slope_rail,plane,ramp,plinth
from .model import parts,shift
from .square import surface
from .teaching_level import HIGH

STREET=.134
SHOPS=3.36
DINING=3.84
BASE=7.308
CROWN=7.015
LANE='T29_SSAC_PODIUM'


def path(way):
    return [tuple(pt) for pt in WAYS[way]['xy']]


def lane(way,width):
    return LineString(path(way)).buffer(width/2,cap_style=3,join_style=2,mitre_limit=1.86)


def wall(w,p,b,t,color,material='stone'):
    if p.is_empty:return
    w.slab(p,b,t,color,material)
    add_walls(w,[(p,b,t)])


def floor(w,g,z,color='c8c4b9',depth=.255,upper=True):
    wall(w,g,z-depth,z-.044,'bdb8b0')
    w.slab(g,z-.05,z,color,'paving')
    surface(w,g,z,upper)
    w.exclusion.append(g)


class Run:
    """Stair centreline including the lengths of its flat landings."""
    def __init__(self,way,width,section):
        self.start,self.end=path(way)
        if WAYS[way]['tags'].get('incline')=='down':
            self.start,self.end=self.end,self.start
        self.a=atan2(self.end[1]-self.start[1],self.end[0]-self.start[0])
        self.l=dist(self.start,self.end)
        self.width=width
        self.section=[(self.l if x is None else x,z) for x,z in section]
    def point(self,x,d=0):
        return shift(self.start,self.a,x,d)
    def rectangle(self,start=0,end=None,extra=0):
        return strip(self.point(start),self.point(self.l if end is None else end),self.width+extra*2)
    def build(self,w):
        for index,((x,b),(y,t)) in enumerate(zip(self.section,self.section[1:])):
            start,end=self.point(x),self.point(y)
            if t>b:
                stairs(w,start,end,b,t,self.width,False,'bcb8b0',riser=.154,floating=True)
                # A full inclined soffit remains visible over the canteen passage.
                w.bar((*start,b-.147),(*end,t-.147),self.width-.085,.194,'aba8a1','stone')
            else:
                floor(w,self.rectangle(x,y),b,upper=b>STREET)
                if index in (0,len(self.section)-2):
                    continue
            # Glazed panels with a concrete shoe and continuous tubular top.
            for s in (-1,1):
                p=self.point(x,s*(self.width/2-.112))
                q=self.point(y,s*(self.width/2-.112))
                w.bar((*p,b-.038),(*q,t-.038),.214,.333,'e3e0d7','frame')
                slope_rail(w,p,q,b+.093,t+.093,True,metal='797e7b')
                p=self.point(x,s*(self.width/2-.254))
                q=self.point(y,s*(self.width/2-.254))
                w.bar((*p,b+.901),(*q,t+.901),.052,.047,'959692','metal')
                for i in range(max(1,round((y-x)/1.296))):
                    f=(i+.5)/max(1,round((y-x)/1.296))
                    w.box(self.point(x+(y-x)*f,s*(self.width/2-.182)),b+(t-b)*f+.905,
                          .032,.163,.031,'8b8c89',self.a,'metal',1)
        w.exclusion.append(self.rectangle(-.788,self.l+.629,extra=.31))


# From the street by V24, through the opening below the north wing of T29.
NORTH=Run(1091010374,5.427,[(0,STREET),(3.379,STREET),(8.818,2.525),
      (10.937,2.525),(16.376,4.917),(18.495,4.917),(23.934,BASE),(None,BASE)])
# The two numbered ways do not form a single diagonal stair up the wall.
# A right turn leads across a sheltered intermediate floor at V26.
WEST=Run(1204385167,2.298,[(0,STREET),(.946,STREET),(4.668,1.747),
      (6.072,1.747),(9.291,SHOPS),(None,SHOPS)])
RETURN=Run(1204385168,3.918,[(0,SHOPS),(.134,SHOPS),(4.312,5.551),
      (5.605,5.551),(9.775,BASE),(None,BASE)])
COURT=Run(1204385170,4.58,[(0,SHOPS),(6.23,SHOPS),(11.924,5.334),
      (15.296,5.334),(20.99,BASE),(None,BASE)])
CUTS=shapely.union_all([NORTH.rectangle(10.73,23.935,.152),RETURN.rectangle(1.884,9.775,.135),
                         COURT.rectangle(5.61,20.992,.137)])
V26_CUT=RETURN.rectangle(-.336,RETURN.l+1.371,.263)


def passages():
    """Return the open area on the commercial floor, not a closed extrusion."""
    walkway=lane(1551518115,4.894)
    shop=lane(1551518116,3.722)
    turn=lane(1551518117,2.97)
    aisle=lane(1204385169,3.875)
    return shapely.union_all([walkway,shop,turn,aisle,NORTH.rectangle(0,24.11,.18),
        RETURN.rectangle(-1.25,RETURN.l+.217,.295),COURT.rectangle(0,21.226,.187)])


def hole_rails(w,footprint):
    for stairs_,x,y in ((NORTH,10.73,23.934),(COURT,5.61,20.99),(RETURN,1.884,9.775)):
        # The low end of the hole is closed off where the upper walkway
        # crosses over the first landing. The high end stays open.
        d=stairs_.width/2+.207
        for i,j in (((x,-d),(x,d)),((x,d),(y,d)),((x,-d),(y,-d))):
            line=LineString([stairs_.point(*i),stairs_.point(*j)])
            for part in shapely.get_parts(line.intersection(footprint)):
                if part.length<.06:continue
                p,q=part.coords[0],part.coords[-1]
                slope_rail(w,p,q,BASE,BASE,True,True)
                w.bar((*p,BASE+.072),(*q,BASE+.072),.185,.178,'aaa69b','stone')

def crossing():
    """The map supplies two endpoints, not the intermediate curvature.

    Campus View 19 and 30 show a modest bow on the span itself. Most
    of the turn is inland on the planted roof. Preserve the lane below.
    """
    p,q=path(1091010375)
    a=atan2(q[1]-p[1],q[0]-p[0])
    start=shift(p,a,11.605)
    end=shift(q,a,.217)
    return [shift(start,a,dist(start,end)*u,2.46*u*(1-u)) for u in (i/10 for i in range(11))]


def clock_bridge(w):
    points=crossing()
    start,end=points[0],points[-1]
    a=atan2(end[1]-start[1],end[0]-start[0])
    c=plane(start,end,BASE+.049,HIGH+.065)
    def z(x,y):
        return x*c[0]+y*c[1]+c[2]
    opening=strip(shift(start,a,-2),shift(start,a,.23),6.3)
    span(w,points,4.625,z,openings=opening,pillars=False)
    line=LineString(points)
    grade(w,line.buffer(2.177,cap_style=2,join_style=2),lambda x,y:z(x,y)+.019,.025,'bc5846','paving')
    # Follow the two curved edges, including the lighting and the
    # shallow box beams. The turn into the landing is at the far bank.
    for s in (-1,1):
        beam=line.offset_curve(s*2.187,join_style=2)
        for p,q in zip(beam.coords,list(beam.coords)[1:]):
            point=tuple((x+y)/2 for x,y in zip(p,q))
            ang=atan2(q[1]-p[1],q[0]-p[0])
            w.box(point,z(*point)+.14,.198,.071,.067,'ffe4b6',ang,'lamp',2)
            w.bar((*p,z(*p)-.382),(*q,z(*q)-.382),.233,.262,'aaa69d','stone')
            w.bar((*p,z(*p)+.113),(*q,z(*q)+.113),.088,.167,'777571','metal')
    for x in (1.005,10.597,19.123):
        p,q=[line.interpolate(x+t) for t in (-.18,.18)]
        theta=atan2(q.y-p.y,q.x-p.x)
        for s in (-1,1):
            point=shift(line.interpolate(x).coords[0],theta,0,s*1.309)
            w.pole(point,.04,z(*point)-.298,.254,'b8b6af','stone')
            w.pole(point,z(*point)-.828,z(*point)-.328,.369,'d1d1c4','stone')
    end2=(14.65,49.51)
    apron=strip(shift(end,a,-.131),end2,4.642)
    w.slab(apron,HIGH+.012,HIGH+.066,'bbb7ad','paving')
    surface(w,apron,HIGH+.066,True)
    w.exclusion.append(apron)
    # The red surfacing extends a few metres past the sloping deck.
    finish=shift(end,a,5.743)
    w.slab(strip(shift(end,a,-.021),finish,4.354),HIGH+.063,HIGH+.082,'bc5846','paving')
    for s in (-1,1):
        q=shift(end,a,0,s*2.214)
        for h,b,d,col,mat in ((.16,.163,.137,'d6d3c4','stone'),(1.152,.056,.073,'898883','metal')):
            w.box(shift(q,a,2.8),HIGH+h,5.6,d,b,col,a,mat)
        for j in range(4):
            w.box(shift(q,a,1.4*(j+.5)),HIGH+.672,1.357,.032,.949,'699194',a,'balustrade')
            w.pole(shift(q,a,1.4*(j+1)),HIGH+.142,HIGH+1.162,.026,'59605d','metal')


def walks(w,p):
    for run in (NORTH,WEST,RETURN,COURT):run.build(w)
    clear=p.difference(shapely.union_all([w.sites[k][2]for k in ('T29','V26','V25')]))
    hole_rails(w,clear)
    # The rising approach through the gap between V25 and V26 reaches
    # both the sheltered commercial street and the open stair to the roof.
    end,junction,start=path(1204385171)
    a=atan2(junction[1]-start[1],junction[0]-start[0])
    fore=shift(junction,a,-1.956)
    # The map line starts in the middle of the cross street. Keep its
    # first few metres flat and begin the handrails behind the kerb.
    foot=shift(start,a,4.216)
    plinth(w,strip(start,foot,4.478),STREET,'a6a198')
    start=foot
    approach=strip(start,fore,4.478)
    ramp(w,approach,plane(start,fore,STREET,SHOPS),'b9b6ac')
    for side in (-1,1):
        edge=side*2.086
        slope_rail(w,shift(start,a,0,edge),shift(fore,a,0,edge),STREET,SHOPS,True)
    path_in=LineString(path(1551518115)[:2]).buffer(2.442,cap_style=2)
    entry=strip(fore,end,4.478).union(Point(junction).buffer(2.236))
    entry=entry.union(Point(end).buffer(2.248))
    landing=entry.union(path_in.difference(p)).union(COURT.rectangle(0,6.23))
    plinth(w,landing,SHOPS,'bdb9ad')
    left=lane(1204385169,3.847).union(Point(WEST.end).buffer(1.807))
    return_walk=LineString(path(1551518115)[-3:]).buffer(1.919,join_style=2)
    plaza=left.union(return_walk).difference(WEST.rectangle(0,9.281,.101))
    floor(w,plaza,SHOPS)
    # A short step at the turn into the dining wing. Keep the headroom
    # below the other stair clear and carry the floor on into the hall.
    end,beg,corner=path(1551518117)
    # The two mapped branches almost overlap at the inside of the bend.
    # Keep the higher threshold on the hall side of the lower shop aisle.
    entry_axis=atan2(end[1]-beg[1],end[0]-beg[0])
    stairs(w,shift(beg,entry_axis,0,.681),shift(end,entry_axis,0,.681),SHOPS,DINING,2.157,False,'b7aea0',riser=.159)
    approach=lane(1551518116,3.68).difference(strip(shift(beg,entry_axis,-.72),end,4.12))
    approach=approach.difference(strip(shift(beg,entry_axis,-1.63,-1.899),shift(end,entry_axis,3,-1.899),2.891))
    floor(w,approach,DINING,'cec5af',depth=DINING-SHOPS+.07)
    w.slab(LineString([beg,corner]).buffer(.674),SHOPS-.013,SHOPS+.017,'bfb9ad','paving')
    # Street approach to the north arcade, and the lower apron at V26.
    for run in (NORTH,WEST):
        apron=run.rectangle(-1.073,run.section[1][0],.242)
        plinth(w,apron,STREET,'b8b4ab',low=.071)
    # Middle landing walls and lights are outside the walking strip.
    for run,x,y in ((NORTH,8.818,23.934),(COURT,6.23,20.99),(RETURN,3.82,9.775)):
        for s in (-1,1):
            width=run.width/2+.08
            w.bar((*run.point(x,s*width),BASE-.352),(*run.point(y,s*width),BASE-.352),
                  .21,.594,'dbd5c5','stone')
    w.slab(lane(1204385166,3.47).intersection(clear).difference(CUTS),BASE,BASE+.063,'c1bcae','paving')
    clock_bridge(w)
