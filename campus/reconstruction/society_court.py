"""Lower society rooms, upper gallery and stair between the LRC, T4 and T5.

The teaching photo looking up the steps shows the exposed services, two
ranks of round piers, café seating and the peach window band above. The
aerial view puts the short flight *under* the first two windows. Projecting
the four planting beds down to the level of the quay determines their
stagger and the clear walking route. Dimensions remain estimates.
"""
from math import atan2,cos,dist,pi,sin
from random import Random

import shapely
from shapely.geometry import LineString,Point,Polygon
from .model import edges,parts,shift
from .facade import Elevation,WHITE
from .court_wings import rect
from .land import rail,outline
from .circulation import add_walls
from .lecture_fronts import axis,panel_windows
from .teaching_level import COURT_HIGH as HIGH, COURT_CROSSING as CROSSING, SCALE
from .landmarks import stairs

# Position on the long T4 wall, with the lake on the positive side.
STAIR=((10.324,-29.45),(19.856,-31.853),4.552)
FLOOR=.168
PIER='dedcd5'
TRIM='8c8987'
GLASS='3d5764'


def datum(w):
    return axis(w,next(g for g,b,t,n,r in w.sites['T4'][0] if r=='main_wing'))


def link(f,p,q,wid=None):
    x=f.at(*p)
    y=f.at(*q)
    a=atan2(y[1]-x[1],y[0]-x[0])
    return Elevation(f.w,x,a,wid or dist(x,y),clip=False)


def cover(f):
    """Open walks on two levels, with the actual stair cut out of both."""
    a,b,size=STAIR
    opening=LineString([f.at(*a),f.at(*b)]).buffer(size*.5,cap_style=2)
    band=Polygon([f.at(*v) for v in [(-17.75,-34.758),(-12.18,-37.518),(9.735,-32.18),
          (9.768,-31.657),(10.88,-27.243),(10.879,-14.22),
          (29.424,-14.23),(29.421,-23.49),(34.61,-27.082),(37.114,-28.443),
          (33.315,-35.611),(10.719,-39.66),(-11.297,-44.232),(-18.236,-41.333)]])
    return band.difference(opening)


def trim_solid(w,ground):
    # The lower perimeter follows the back of the activity room and leaves
    # an overhang. High paths use the projecting outline, not the inner wall.
    f=datum(w)
    side=link(f,(-12.187,-37.438),(11.669,-33.422))
    recess=rect(side,-3.677,side.l+7.377,-5.987,3.048)
    # The triangular cheek follows the stair itself. Trim off the
    # retaining wall that would otherwise hide the windows and piers.
    corner=rect(f,9.131,19.183,-38.446,-13.156)
    return ground.difference(shapely.union_all([recess,corner]))


def pier(w,q,r,b,t):
    # The painted columns have a short grey protective collar and a cap.
    w.pole(q,b,t,r,PIER,'frame')
    w.pole(q,b,b+.151,r+.023,'85847b','stone')
    w.pole(q,t-.083,t+.031,r+.029,'c1bfb5','frame')
    add_walls(w,[(Point(q).buffer(r,quad_segs=4),b,t)])


def pipe(w,p,q,z,offset=0,width=.113):
    a=atan2(q[1]-p[1],q[0]-p[0])
    length=dist(p,q)
    start=shift(p,a,0,offset)
    end=shift(q,a,0,offset)
    w.bar((*start,z),(*end,z),width,width,'9d3e32','metal',1)
    n=round(length/1.718)
    for j in range(n):
        xy=shift(start,a,(j+.5)*length/n)
        w.box(xy,z,.073,width+.057,width+.054,'6f2924',a,'metal',1)
        for s in (-1,1):
            w.pole(shift(xy,a,0,s*.081),z-.042,z+.319,.013,'76675c','metal',1)


def table(w,centre,a):
    """Outdoor café set with curved backs, individual steel legs and slats."""
    w.pole(centre,FLOOR+.004,FLOOR+.072,.267,'86857a','metal')
    w.pole(centre,FLOOR+.052,FLOOR+.741,.048,'a7a8a0','metal')
    w.pole(centre,FLOOR+.699,FLOOR+.741,.382,'b3b5ac','metal')
    w.pole(centre,FLOOR+.742,FLOOR+.773,.454,'dedbd0','frame')
    for i in range(3):
        r=a+i*2.0943951
        q=shift(centre,r,.774)
        w.box(q,FLOOR+.464,.426,.417,.055,'cecdc3',r,'frame')
        for j in (-1,1):
            for s in (-1,1):
                start=shift(q,r,j*.238,s*.207)
                end=shift(q,r,j*.165,s*.189)
                w.bar((*start,FLOOR),(*end,FLOOR+.466),.029,.028,'c8c7bf','metal',1)
            w.bar((*shift(q,r,.177,j*.181),FLOOR+.439),(*shift(q,r,.257,j*.223),FLOOR+.875),.032,.032,'cecfc4','metal')
            w.bar((*shift(q,r,-.132,j*.191),FLOOR+.447),(*shift(q,r,-.134,j*.214),FLOOR+.667),.027,.027,'cacbbe','metal',1)
            w.bar((*shift(q,r,-.134,j*.214),FLOOR+.667),(*shift(q,r,.186,j*.222),FLOOR+.686),.027,.025,'cacbbe','metal',1)
        for j in range(4):
            w.box(shift(q,r,.19+.021*j),FLOOR+.638+j*.078,.032,.423,.046,'e6e4db',r,'metal',1)
    add_walls(w,[(Point(centre).buffer(.456,quad_segs=3),FLOOR,FLOOR+.779)])


def society(w,f):
    """The shadowed level facing the trees, set back 4.4 m from the rail."""
    g=link(f,(-12.187,-37.438),(11.669,-33.422))
    length=g.l
    roof=rect(g,-.044,length-.611,-4.616,.012)
    w.slab(roof,3.557,3.961,'d2d0c6','frame')
    floor=roof.buffer(.277,join_style=2)
    w.slab(floor,.118,FLOOR,'c4c3bc','paving')
    w.access['decks'].append([outline(floor),FLOOR])
    back=Elevation(w,g.at(-.374,-4.258),g.a,length+.887,clip=False)
    back.band(1.863,.022,3.409,.16,'313c43','stone')
    n=19
    pitch=back.l/n
    for i in range(n):
        x=(i+.5)*pitch
        back.glass(x,1.867,.166,pitch,3.277,1,GLASS,.083)
        back.box(x,2.594,.243,pitch,.096,.126,'2e3a3d','metal')
        if i in (3,4,9,10,15,16):
            for j in (-1,1):
                back.box(x+j*.054,1.312,.277,.033,.636,.099,'bac0bd','metal',1)
            if i in (4,10,16):
                back.box(x-pitch*.5,2.742,.275,3.353,.538,.074,'204574','metal')
                # The centre sign can be read in the university gallery.
                if i==10:
                    back.sign('Society Activity Room 2',2.862,.326,2.87,.158,'edece5',x-pitch*.5)
                    back.sign('社团活动室 2',2.639,.326,1.931,.228,'f8f7ed',x-pitch*.5)
        else:
            for j in range(6):
                back.box(x,1.991+.083*j,.241,pitch-.096,.051,.046,'9a9278','metal',1)
    for u in (.257,5.653,10.786,16.664,21.864):
        pier(w,g.at(u,-.562),.236,FLOOR,3.57)
    # A short return opens into the dark recess beside the lowest tread.
    # The overhead platform continues above the recess to the stair rail.
    alcove=Elevation(w,g.at(length-.184,-5.647),g.a,7.321,clip=False)
    alcove.band(1.91,.033,3.496,.231,'474238','slate')
    alcove.glass(3.539,1.873,.164,6.665,3.26,6,'202f36',.079)
    alcove.band(2.761,.238,.082,.128,'272e30','metal')
    alcove.band(3.454,.153,.388,.29,'313736','screen')
    for x in (1.216,4.489):
        alcove.box(x,1.342,.309,.047,.637,.097,'acaa9f','metal',1)
    g.box(length+3.075,.138,-2.39,7.856,.071,6.212,'b3afa8','paving')
    for x,d in ((23.257,-.965),(26.789,-2.312),(29.72,-3.348)):
        pier(w,g.at(x,d),.244,FLOOR,HIGH-.291)
        w.pole(g.at(x+.277,d),FLOOR,HIGH-.16,.045,'c8c8bf','metal')
    soffit=rect(g,length-.48,length+6.507,-5.672,.736)
    run=LineString([f.at(*v) for v in STAIR[:2]]).buffer(STAIR[2]/2+.036,cap_style=2)
    w.slab(soffit.difference(run),HIGH-.55,HIGH-.193,'dcd7cd','frame')
    for j in range(31):
        d=-5.38+j*.171
        stripe=LineString([g.at(length-.482,d),g.at(length+6.29,d)])
        for r in shapely.get_parts(stripe.difference(run)):
            if r.length>.197:
                w.box(r.interpolate(.5,normalized=True).coords[0],HIGH-.59,r.length,.041,.088,'9d998d',g.a,'metal',1)
    # Short access lip in front of the glazing.
    g.box(length*.431,.125,.265,length*.863,.124,.442,'d4d1c7','stone')
    g.band(3.66,.024,.322,.341,'e1ded3','frame')
    g.band(3.846,.138,.259,.192,TRIM,'slate')
    for j in range(26):
        g.box(length*.5,3.488,-.258-j*.157,length-.442,.146,.043,'89887d','metal',1)
    for u in (2.81,8.484,12.925,18.431):
        g.box(u,3.388,-2.183,.947,.044,.133,'ffeece','lamp',2)
    for i,u in enumerate((2.193,6.87,13.561,18.072)):
        table(w,g.at(u,-1.826),g.a+i*.441)
    # Glass rail follows the angled turn above, with its brackets pointing down.
    for start,end in [((-17.75,-34.758),(-12.181,-37.518)),
                      ((-12.181,-37.518),(11.342,-33.413)),((11.342,-33.413),(16.249,-32.67))]:
        side=link(f,start,end)
        rail(w,side.at(0,-.057),side.a,side.l,HIGH+.162,1.028,True)
        side.band(HIGH+.057,.001,.316,.217,'d2d2ca','stone')
        side.band(HIGH+.188,.016,.051,.254,'999990','metal')
        for j in range(max(1,round(side.l/4.162))):
            side.box(j*4.162+.183,3.64,.197,.207,.471,.143,'e8e8e1','frame')


def room(w,f):
    """Window strip across the stair, two levels above the water."""
    front=link(f,(14.862,-34.286),(15.616,-14.279))
    l=front.l
    b,t=CROSSING,round((6.635+3.55)*SCALE,4)
    g=rect(front,-.12,l+.093,-6.928,.314)
    w.slab(g.buffer(-.273,join_style=2),b-.068,t-.284,'ac8d71','stone')
    w.slab(g,b-.374,b+.033,'878381','slate')
    w.slab(g,t-.315,t+.086,'8d8984','slate')
    w.slab(g.buffer(-.125,join_style=2),t+.082,t+.203,'21492a','turf')
    w.rim(g,t+.022,t+.231,.164,'aaa9a4','metal')
    add_walls(w,[(g,b-.336,t+.237)])
    for q,a,length in edges(next(parts(g))):
        wall=Elevation(w,q,a,length,clip=False)
        bank=11 if length>10 else 4
        glazing(wall,b+.029,t-.314,bank)
        for z in (b-.168,t-.126):
            wall.band(z,.12,.424,.326,'908d87','slate')
            wall.band(z-.205,.116,.037,.342,'cac8c2','metal')
            wall.band(z+.211,.127,.043,.343,'deded7','metal')
    # Leave the whole depth of the flight and the landing clear.
    for u,v in [(15.347,-33.881),(18.684,-34.864),(22.768,-35.214),
                (16.193,-26.893),(21.317,-28.396),(16.589,-21.128),(20.42,-21.16),
                (16.573,-15.968),(20.93,-15.973)]:
        pier(w,f.at(u,v),.239,HIGH,b-.352)
    w.slab(g.buffer(-.144),b-.495,b-.334,'dfddd3','stone')
    # Two parallel beams, slimmer crosspipes on drop rods and a
    # larger return into a riser beyond the last step.
    for u in (15.956,18.46,21.131):
        pipe(w,f.at(u,-33.993),f.at(u,-14.487),b-.682,0,.081)
        f.box(u+.293,b-.487,-24.13,.347,.257,19.541,'e5e2da','frame')
    for v in (-32.113,-29.343,-25.793,-22.57,-18.19,-15.742):
        pipe(w,f.at(15.122,v),f.at(22.472,v),b-.799,0,.063)
        f.box(18.793,b-.471,v+.32,6.918,.162,.105,'f4f3df','frame')
        f.box(18.793,b-.612,v+.32,1.273,.053,.093,'ffdfa6','lamp',2)
    pipe(w,f.at(21.144,-33.624),f.at(21.144,-27.812),b-.857,0,.144)
    w.pole(f.at(21.144,-33.624),HIGH+.033,b-.849,.079,'853626','metal')


def glazing(g,b,t,n):
    """Alternating one- and two-light bays with bronze side panels."""
    h=t-b
    pitch=g.l/n
    mid=(t+b)/2
    g.band(mid,-.062,h,.17,'b89475','stone')
    for j in range(n):
        x0=pitch*j
        # The peach panel changes side at the second narrow window.
        blank=j%4 in (0,2)
        side=-1 if j%4==0 else 1
        sw=pitch*(.447 if blank else .878)
        x=x0+pitch*(.5-side*.214 if blank else .5)
        g.box(x0+pitch*.5,mid,.022,pitch-.021,h-.035,.077,'c9a180','stone')
        for r in (1,2):
            g.box(x0+pitch*.5,b+r*h/3,.066,pitch,.024,.045,'705048','metal',1)
        g.glass(x,mid,.117,sw,h-.094,1,'354d5b',.068)
        for r in (.333,.702):
            g.box(x,b+h*r,.185,sw,.074,.091,'333d41','metal')
        if not blank:
            g.box(x,mid,.189,.071,h*.387,.092,'29343a','metal')
            for s in (-1,1):
                g.box(x+s*sw*.248,b+h*.342,.227,sw*.497,.038,.071,'91a1a1','metal',1)
        elif j%4==0:
            g.box(x,b+h*.208,.183,sw*.72,.039,.064,'a4a6a2','metal',1)
        g.box(x0+.044,mid,.169,.137,h+.039,.419,'eeebe5','frame')
    g.box(g.l-.016,mid,.174,.137,h+.041,.411,'eeebe5','frame')


def lower(w):
    f=datum(w)
    w.use('T5')
    band=cover(f)
    w.slab(band,HIGH-.249,HIGH-.009,'c1bbb1','paving')
    for part in parts(band):
        w.access.setdefault('high',[]).append([outline(part),HIGH,None,rings(part)])
    w.exclusion.append(band)
    society(w,f)
    from .court_stone import upper
    slot=LineString([f.at(*v)for v in STAIR[:2]]).buffer(STAIR[2]*.5,cap_style=2)
    upper(w,f,band,slot,HIGH)
    w.use('T4')
    room(w,f)
    start,end,width=STAIR
    step=link(f,start,end)
    # Thirty-three nosings are discernible in the full-resolution view,
    # including the ones in deep shade beyond the columns.
    n=33
    stairs(w,step.at(0),step.at(step.l),FLOOR,HIGH,width,False,'a09e96',riser=(HIGH-FLOOR)/n)
    edge=-width/2+.07
    p,q=step.at(0,edge),step.at(step.l,edge)
    w.bar((*p,FLOOR-.051),(*q,HIGH-.052),.158,.244,'d8d6cb','stone')
    w.bar((*p,FLOOR+1.061),(*q,HIGH+1.06),.061,.064,'716e60','metal')
    w.bar((*p,FLOOR+.616),(*q,HIGH+.616),.034,.994,'91a09b','balustrade')
    for j in range(8):
        u=step.l*j/7
        z=FLOOR+(HIGH-FLOOR)*j/7
        w.pole(step.at(u,edge),z,z+1.078,.027,'797771','metal')
    step.box(step.l*.5,(FLOOR+HIGH)*.5,width*.5+.089,step.l,HIGH-FLOOR,.174,'987d68','slate')
    for j in range(n):
        u=step.l*(j+.083)/n
        z=FLOOR+(HIGH-FLOOR)*(j+1)/n
        step.box(u,z+.006,0,.023,.011,width-.12,'63605f','metal',1)
        if j%3==1:
            for side in (-1,1):
                step.box(u-.034,z-.057,side*1.053,.039,.061,.153,'66655f','metal',1)
                step.box(u-.058,z-.041,side*1.053,.016,.014,.109,'f0d599','lamp',2)
    inner=link(f,(11.121,-27.292),(11.121,-14.323))
    wall=rect(inner,-.041,inner.l+.022,-4.831,.143)
    w.slab(wall,.041,HIGH-.376,'b0957f','stone')
    add_walls(w,[(wall,.061,HIGH-.349)])
    glazing(inner,FLOOR,HIGH-.391,7)
    inner.box(.53,1.841,.277,.833,3.147,.182,'c3a080','stone')
    for z in (1.28,2.457):
        inner.box(.532,z,.369,.827,.027,.021,'755747','metal')
    for j in range(29):
        inner.box(3.12,.204+.072*j,.291,.877,.043,.123,'c1bba8','metal',1)
    edge=link(f,(10.876,-27.242),(10.876,-14.212))
    edge.band(HIGH-.227,.021,.441,.427,TRIM,'slate')
    edge.band(HIGH-.051,.009,.096,.446,'c9c4ba','stone')
    rail(w,edge.at(0,-.04),edge.a,edge.l,HIGH,1.084,True)
    for v in (-22.841,-15.221):
        f.box(10.738,1.975,v,.732,3.729,.762,PIER,'frame')
        add_walls(w,[(rect(f,10.372,11.104,v-.381,v+.381),.068,HIGH-.2)])


def rings(p):
    return [[[round(x,3),round(y,3)] for x,y in ring.coords] for ring in p.interiors]


def library_steps(w,f):
    """Open flight beside the north corner of the Learning Resource Centre.

    The aerial view shows one flat landing. Both runs have paired inset
    lights and a glazed side. The dusk view shows through below the
    upper steps to the pier at the head of the stair.
    """
    start=(210.164,-45.086)
    end=(200.462,-41.46)
    a=atan2(end[1]-start[1],end[0]-start[0])
    length=dist(start,end)
    width=5.241
    half=(length-1.121)*.5
    mid=(FLOOR+HIGH)*.5
    def pt(x,d=0):return shift(start,a,x,d)
    for j,(x,y,b,t) in enumerate([(0,half,FLOOR,mid),(length-half,length,mid,HIGH)]):
        left=pt(x)
        right=pt(y)
        n=17
        stairs(w,left,right,b,t,width,False,'b9b7af',(t-b)/n,True)
        w.bar((*left,b-.234),(*right,t-.234),width+.041,.232,'d0cdc5','stone')
        for i in range(n):
            h=b+(t-b)*(i+1)/n
            u=x+(y-x)*i/n
            w.box(pt(u+.065),h+.003,.021,width-.046,.009,'918f88',a,'metal',1)
            w.box(pt(u+.103),h+.004,.011,width-.046,.009,'8c8884',a,'metal',1)
            for s in (-1,1):
                # The two rows continue across nearly every riser.
                if i%2==0:
                    w.box(pt(u-.008,s*1.347),h-.064,.014,.274,.101,'6e6960',a,'metal')
                    w.box(pt(u-.017,s*1.347),h-.064,.01,.209,.071,'fff7ce',a,'lamp')
                w.box(pt(u+.133,s*.762),h+.003,.259,.009,.008,'8d867a',a,'metal',1)
        for side in (-1,1):
            d=side*(width*.5-.061)
            p=pt(x,d)
            q=pt(y,d)
            w.bar((*p,b-.081),(*q,t-.081),.182,.554,'e7e6df','frame')
            w.bar((*p,b+.157),(*q,t+.157),.131,.082,'8f8c86','metal')
            w.bar((*p,b+1.114),(*q,t+1.114),.072,.065,'898a81','metal')
            for k in range(5):
                h=b+(t-b)*k/4
                r=pt(x+k*half/4,d)
                w.pole(r,h+.116,h+1.141,.029,'828985','metal')
                if k<4:
                    R=pt(x+(k+1)*half/4,d)
                    w.bar((*r,h+.634),(*R,h+(t-b)/4+.634),.034,.92,'849795','balustrade')
            add_walls(w,[(LineString([p,q]).buffer(.084),FLOOR,t+1.127)])
    # An open shaded space under the waist slab, carried by paired
    # white piers. The full-width top deck turns into the T5 walkway.
    for x,y,z in ((half-.021,length-half+.021,mid),(length-.04,length+4.471,HIGH)):
        p=LineString([pt(x),pt(y)]).buffer(width*.5+.026,cap_style=2)
        w.slab(p,z-.381,z-.03,'dfdcd0','frame')
        w.slab(p,z-.032,z,'c2beb5','paving')
        w.access.setdefault('high',[]).append([outline(p),z])
        for side in (-1,1):
            p0=pt(x+.227,side*(width*.5-.245))
            w.box(p0,(FLOOR+z-.361)/2,.573,.414,z-.361-FLOOR,'e6e4dc',a,'frame')
            add_walls(w,[(Point(p0).buffer(.323),FLOOR,z-.346)])
            rail_length=(y-x if z==mid else .435 if side>0 else 0)
            if rail_length:
                rail(w,pt(x,side*(width*.5-.051)),a,rail_length,z+.082,1.035,True)
    w.exclusion.append(LineString([start,end]).buffer(width*.52,cap_style=3))
    return LineString([start,end]).buffer(width*.503,cap_style=2)


def quay(w):
    """Upper surface of the stone embankment continued under the portico."""
    from .teaching_level import BANK
    from .grounds import grade
    # Sloping transition to the road behind Chunhui Yuan at the end of
    # the embankment. No abrupt change below the classrooms or the café.
    crest=BANK+.133
    edge=Polygon([(186.762,-53.47),(207.617,-69.11),(233.29,-72.835),
          (286.702,-36.421),(308.213,-21.007),(340.621,-14.621),(344.912,40.206),
          (271.164,45.464),(252.265,39.23),(240.88,38.498),(193.151,-31.592)])
    from .grounds import bridge_opening
    from .library_terrace import landing_plan
    # Retain the low landing at its own level where the two outlines meet.
    apron=edge.difference(w.lakes).difference(w.islands).difference(bridge_opening()).difference(landing_plan())
    w.slab(apron,.052,crest-.023,'b6ae9d','stone')
    w.slab(apron,crest-.024,crest,'bdbbb3','paving')
    w.exclusion.append(apron)
    for part in parts(apron):
        w.access.setdefault('decks',[]).append([outline(part),crest,rings(part)])
    from .waters import shoreline
    shoreline(w,apron,crest)
    from .court_stone import planters
    planters(w,datum(w))
    # The covered street now carries this level to the end of the
    # activity centre. Limit the descent to the lawn beyond its east end.
    from .levels import ramp,plane
    p,q=(336.156,42.301),(336.156,52.969)
    slope=Polygon([(318.55,42.231),(344.898,40.204),(343.859,53.437),(318.55,52.989)])
    ramp(w,slope,plane(p,q,crest,.127),'c1beb4')
    return apron


# Start and end along the paving datum, transverse offset, width and
# tree stations measured from each start. The two outer beds are shorter.
BEDS=(
    (7.54,16.62,-9.42,2.417,(1.904,5.778),'3c592e'),
    (7.862,22.892,-4.752,2.874,(2.228,5.571,9.574,12.983),'425e34'),
    (5.361,25.591,4.296,3.207,(4.993,8.157,11.872,15.648,18.107),'547237'),
    (11.921,25.452,8.958,2.493,(2.571,5.883,9.046,11.647),'3b592f')
)


def green_edge(w,bed,i,width,trees,color,rng):
    from .green import hedge
    from .trees import tree
    # Three segments on the long bed. The nosing of the seating blocks
    # is a little wider than the planted borders either side.
    widths=[(0,bed.l,-width/2,width/2)]
    if i==2:
        widths=[(-1.484,2.822,-1.33,-.415),(2.822,13.872,-1.635,1.49),(13.872,bed.l,-1.632,.748)]
    if i==3:
        widths=[(0,2.193,-.932,.42),(2.193,bed.l,-width/2,width/2)]
    box=shapely.union_all([rect(bed,*v) for v in widths])
    w.slab(box,FLOOR-.038,FLOOR+.074,'a7a69d','surface')
    w.rim(box,FLOOR+.058,FLOOR+.142,.113,'d5d1c9','surface')
    hedge(w,box.buffer(-.106,join_style=2),color,.388 if i!=2 else .435,rng)
    w.exclusion.append(box)
    add_walls(w,[(box.buffer(-.055,join_style=2),FLOOR,.791)])
    for j,u in enumerate(trees):
        q=bed.at(u,rng.uniform(-.263,.142))
        h=rng.uniform(3.69,5.58)+(i==2)*.53
        tree(w,q,h,.264,group='T4_garden')
        # Timber props tied into a collar at the fork of the tree.
        for k in range(3):
            a=bed.a+j*.721+k*pi*2/3
            foot=shift(q,a,min(.981,width*.381))
            top=shift(q,a,.05)
            w.bar((*foot,.224),(*top,2.644),.047,.049,'8f7d58','timber',1)
        for z in (2.337,2.401):
            w.pole(q,z,z+.035,.132,'525043','metal',1)
    side=1 if i<2 else -1
    for start,end in (((1.804,7.44),) if i==0 else
                     ((.198,5.97),(7.726,11.033)) if i==1 else
                     ((3.161,8.887),(10.224,14.755)) if i==2 else ((2.394,8.147),)):
        v=side*(width*.5+.103)
        mid=(start+end)/2
        length=end-start
        bed.box(mid,FLOOR+.211,v,length,.421,.501,'bcbab3','stone')
        bed.box(mid,FLOOR+.349,v,length+.031,.062,.522,'b4b1a9','stone')
        for x in (start+.447,end-.447):
            bed.box(x,FLOOR+.418,v,.892,.124,.531,'d3d0c8','stone')
        for k in range(6):
            bed.box(mid,FLOOR+.445,v+(k-2.5)*.086,length-1.792,.069,.081,'b87a50','timber',1)
        for k in range(1,5):
            x=start+.89+(length-1.78)*k/5
            bed.box(x,FLOOR+.478,v,.011,.006,.52,'6b462e','timber',1)
        add_walls(w,[(rect(bed,start,end,v-.252,v+.252),FLOOR,.643)])


def paving(w,apron):
    """The lower floor remains open through the centre of the court."""
    from .court_stone import grid,paving as stones
    f=datum(w)
    w.use('T4_garden')
    rng=Random(174)
    aisle=grid(f)
    plaza=stones(w,f,apron,FLOOR)
    w.exclusion.append(plaza)
    for part in parts(plaza):
        w.access['decks'].append([outline(part),FLOOR,rings(part)])
    for u,v in [(-14.12,-31.34),(-9.1,-13.66),(-13.198,-16.174),(-5.771,-12.68),
                (-18.4,-14.437),(9.43,-25.29),(7.423,-22.19)]:
        w.box(f.at(u,v),FLOOR+.002,.447,.438,.008,'3f4543',aisle.a,'metal')
        for j in range(8):
            w.box(shift(f.at(u,v),aisle.a,(j-3.5)*.051),FLOOR+.009,.021,.387,.011,'65665e',aisle.a,'metal',1)
    w.use('T4_garden')
    for i,(a,b,d,width,trees,color) in enumerate(BEDS):
        bed=Elevation(w,aisle.at(a,d),aisle.a,b-a,clip=False)
        green_edge(w,bed,i,width,trees,color,rng)
    w.use('Waterfront')
