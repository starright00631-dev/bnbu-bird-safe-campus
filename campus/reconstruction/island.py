"""Island path, landings and the arched approach to the gallery.

The water outline, footway ends and boulder have map positions. The crest
and the height of the lawn are visual estimates from the island photographs.
"""

import math
import random
import shapely
from shapely.geometry import Point, Polygon, LineString

from .model import TAU, sin, cos, shift, shade
from .catalogue import WAYS
from .land import outline

# Smooth elliptical grass berm. The viewer evaluates this same profile when
# walking from the timber deck to the stone.
BERM = (280.1, -67.9, 18.15, 16.67, .79)

# The retaining baskets support a strip of grass at the timber deck.
# Its top meets the stepping stones, then slopes towards the low lawn.
SHELF=(279.12,-85.46,-.304,8.7,5.85,.588)
def shelf_z(p):
    x,y,a,width,depth,h=SHELF
    dx=p[0]-x
    dy=p[1]-y
    u=dx*cos(a)+dy*sin(a)
    v=dy*cos(a)-dx*sin(a)
    return .095+h*min(1.,max(0.,1.78-abs(u)*1.78/width))*max(0.,1.-abs(v)/depth)**1.31

def grass_z(p):
    x,y,rx,ry,h=BERM
    mound=.095+h*max(0.,1-((p[0]-x)/rx)**2-((p[1]-y)/ry)**2)**1.6
    return max(mound,shelf_z(p))

def meadow(w):
    from .grounds import grade
    rng=random.Random(4017)
    w.use('Island')
    x,y,rx,ry,_=BERM
    w.access['berms']=[BERM]
    w.access['shelves']=[SHELF]
    def vertex(r,k):
        a=TAU*k/72
        p=x+rx*r*cos(a),y+ry*r*sin(a)
        return *p,.095+BERM[-1]*max(0.,1-r*r)**1.6
    pts=[]
    for j in range(16):
        for k in range(72):
            u,v=vertex(j/16,k),vertex(j/16,k+1)
            t,s=vertex((j+1)/16,k),vertex((j+1)/16,k+1)
            pts.extend([u,t,s])
            if j:pts.extend([u,s,v])
    w.face(pts,'668238','meadow')
    pts=[]
    cx,cy,a,width,depth,_=SHELF
    def verge(i,j):
        p=shift((cx,cy),a,i*width/27,j*depth/19)
        return *p,shelf_z(p)
    for i in range(-27,27):
        for j in range(-2,19):
            v=verge(i,j),verge(i+1,j),verge(i+1,j+1),verge(i,j+1)
            pts.extend(v[k] for k in (0,1,2,0,2,3))
    w.face(pts,'5b782f','meadow')
    w.exclusion.append(Point(x,y).buffer(20))
    # The dry island is slightly raised above the base mesh. The southern
    # lawn in the bridge view is olive and thinner than the clipped beds.
    lawn=w.islands.difference(w.island_walk.buffer(.13))
    w.slab(lawn,.092,.092,'849247','meadow')
    # Offset two staggered courses of pale split stone. A second, shorter
    # walk from the fieldstone meets the mapped path towards the boardwalk.
    points=[(279.58,-85.89),(279.71,-84.11),(279.21,-82.18),(277.19,-77.44),
            (276.21,-73.96),(275.72,-67.98),(275.48,-62.42),(273.12,-54.35),(272.77,-50.9)]
    branch=LineString([(275.86,-67.53),(273.47,-65.94),(272.48,-65.64)])
    curves=(LineString(points),branch)
    w.island_stones=shapely.union_all(curves).buffer(.614)
    def route_center(line,s):
        q=line.interpolate(s)
        u,v=line.interpolate(max(0,s-.24)),line.interpolate(s+.24)
        return q.coords[0],math.atan2(v.y-u.y,v.x-u.x)
    for part,line in enumerate(curves):
        for index in range(2):
            s=.24+.19*index
            while s<line.length-.18:
                d=rng.uniform(.377,.648)
                q,a=route_center(line,s)
                f=rng.uniform(.43,.61)
                u=(1 if index else -1)*(.47 if part else .544)
                p=Polygon([shift(q,a,j*d,k*u) for j,k in
                           ((-.47,.036),(-f,.65),(-.45,.985),(.455,.976),(.479,.74),(.468,.038))])
                grade(w,p,lambda x,y:grass_z((x,y))+.042,.089,
                      rng.choice(('cbc7ba','cccbc6','bac0c4','c0bbb1')),'stone')
                s+=d+.034
    # In the close view the footpath passes through taller plants at the
    # edge of the boardwalk. The centre of the mound is open grass.
    grass(w,curves)
    gabions(w)
    for x,y,style,h in [(270.6,-72.63,'slim',3.36),(284.97,-69.66,'slim',7.45),
                       (287.14,-77.31,'palm',6.25),(283.38,-56.84,'broad',4.52),
                       (291.14,-54.48,'broad',3.77),(257.53,-77.54,'slim',3.1)]:
        from .trees import tree
        p=(x,y)
        if w.island_walk.distance(Point(p))<1.04:continue
        tree(w,p,h,grass_z(p),style,'Island_grove')
        w.use('Island')
        for j in range(4):
            q=shift(p,TAU*j/4+.67,.85)
            w.bar((*q,grass_z(q)),(*p,grass_z(p)+1.59),.064,.067,'897459','timber',1)

def grass(w,curves):
    from .trees import shrub
    rng=random.Random(10144)
    edges=w.island_walk.union(w.lakes)
    keep=edges.buffer(.04)
    shapely.prepare(keep)
    path=curves[0].union(curves[1])
    verge=path.buffer(1.81)
    gap=path.buffer(.55)
    for g in (gap,verge):shapely.prepare(g)
    # Local patches change colour together. Farther away the same slope is
    # carried by the textured ground under the blades.
    colors=['426126','566f23','6a842b','739138','7e962e','8d9b4e']
    for j in range(91):
        for i in range(102):
            x=261+i*.32+rng.uniform(-.143,.143)
            y=-87.59+j*.32+rng.uniform(-.15,.15)
            if shapely.contains_xy(keep,x,y) or shapely.contains_xy(gap,x,y):continue
            p=x,y
            if math.dist(p,(271.76,-64.91))<.93:continue
            near=shapely.contains_xy(verge,x,y)
            if not near and y>-75 and rng.random()<.53:continue
            if grass_z(p)<.14 and not near and rng.random()<.55:continue
            tone=sin(x*.32+y*1.14)+cos(x*.94-y*.45)+rng.uniform(-1.33,1.33)
            col=colors[max(0,min(5,round(2.46+tone)))]
            h=rng.uniform(.081,.202)+.052*(sin(x*.85+y*.49)+.85)
            if near:h*=.66
            if y<-82:h*=1.26
            d=rng.uniform(.36,.72)
            w.item('grass',p,grass_z(p)+h*.405,d,d,h,col,rng.uniform(-1,1),'foliage',2)
    for u,v,r,step in [(274.4,-71.3,.661,12),(270.06,-66.53,.72,20),(286.7,-75.43,1.12,19),
                       (263.3,-71.9,.76,20),(281.1,-84.12,.47,28),(276.4,-84.19,.43,25)]:
        for j in range(step):
            p=shift((u,v),j*2.4,rng.uniform(.1,r))
            if gap.contains(Point(p)) or keep.contains(Point(p)):continue
            high=rng.uniform(.39,1.52)*r
            if r>.5:
                w.item('blossoms',p,grass_z(p)+high*.51,high*.85,high*.92,high,
                       rng.choice(('4c771e','45621a','577535','335d23')),j*.7,'leaves',1)
            else:
                shrub(w,p,high,grass_z(p),rng.choice(('496510','52652b','375920')),'lily',.28,2)

def gabions(w):
    """Wire-faced stone baskets and ribbed bollards at the path opening."""
    p=SHELF[:2]
    a=SHELF[2]
    rng=random.Random(204)
    for left,right in ((-5.43,-.368),(1.19,4.58)):
        length=right-left
        mid=shift(p,a,(left+right)*.5,.23)
        w.box(mid,.39,length,.69,.59,'4a5140',a,'stone')
        for j in range(round(length*13)):
            q=shift(p,a,rng.uniform(left,right),rng.uniform(-.082,.532))
            w.item('rock',q,.67,.213,.246,.192,rng.choice(('696353','585349','8b8978')),j,'stone',1)
        for z in (.573,.65,.755):
            for offset in (-.12,.08,.28,.48):
                w.box(shift(p,a,(left+right)*.5,offset),z,length,.008,.008,'929285',a,'metal',2)
        for j in range(round(length*9)):
            q=shift(p,a,left+j/9,.182)
            w.box(q,.755,.009,.62,.008,'a4a093',a,'metal',2)
        q=shift(p,a,right-.14 if left<0 else left+.135,-.346)
        w.pole(q,.69,1.076,.049,'969792','metal')
        w.pole(q,1.016,1.17,.065,'cdb985','lamp')
        for j in range(4):
            w.pole(q,1.014+j*.049,1.029+j*.049,.086,'7c7766','metal')
        w.pole(q,1.19,1.22,.099,'a1a196','metal')

def stone(w,p):
    """Datong. A flat inscription against a broken, rust-coloured back."""
    w.use('Datong')
    a=-.622
    z=grass_z(p)
    w.exclusion.append(Point(p).buffer(2.5))
    rng=random.Random(1057)
    def local(x,d,h):return *shift(p,a,x,d),h+z
    # Horizontal layers define the top notch, shoulder, shoe and bevels.
    # The visible front stays flatter than the sides for the carved letters.
    layers=[(-.16,.83,.72,-.07),(.24,.87,.7,-.06),(.67,.94,.76,-.015),
            (1.15,.867,.81,.03),(1.43,.92,.74,.03),(1.92,.86,.77,.025),
            (2.33,.845,.8,.029),(2.65,.814,.73,.0),(2.92,.682,.618,-.085),
            (3.15,.579,.55,-.136),(3.32,.401,.397,-.225),(3.45,.264,.16,-.244)]
    ring=[]
    for h,r,d,c in layers:
        pts=[]
        for j in range(30):
            ang=j*TAU/30
            polished=18<=j<=27 and .26<h<2.91
            bump=rng.uniform(.91,1.11) if not polished else 1.
            x=r*cos(ang)*bump+c
            y=d*sin(ang)*bump
            if polished:y=-.694+abs(x)*.045
            pts.append(local(x,y,h+rng.uniform(-.047,.044)))
        if ring:
            for j in range(30):
                col='ad7c49' if 18<=j<27 else '8d5731'
                for face in ((ring[j-1],ring[j],pts[j]),(pts[j],pts[j-1],ring[j-1])):
                    w.face(face,shade(col,rng.uniform(.91,1.064)),'sandstone')
        ring=pts
    for j in range(30):w.face([ring[j-1],ring[j],local(-.205,.0,3.49)],'bb8250','sandstone')
    w.sign(shift(p,a,0,-.754),1.694+z,a,'大同',.905,2.076,'861b10')
    # Small interpretation board on the approach, seen in the island view.
    q=shift(p,a,-1.71,-1.04)
    b=grass_z(q)
    w.pole(q,b,b+.688,.041,'294955','metal')
    w.item('box',q,b+.698,.67,.405,.056,'305670',a,'metal',1,.0)
    w.box(q,b+.733,.589,.35,.029,'9bb4bc',a,'stone',1)

def arch(w,line):
    """Bend the bridge towards the lawn as well as arching above the water.

    The map gives two ends. The bow in plan and the crown above the
    abutments are separate estimates. Measure runs across the chord so
    every cross-section stays level and the end boards meet the landings.
    """
    from .gallery_landing import WIDTH as width, BOW, HEIGHT
    from .grounds import grade
    from .circulation import add_walls
    a,b=line.coords[0],line.coords[-1]
    length=math.dist(a,b)
    ang=math.atan2(b[1]-a[1],b[0]-a[0])
    def coord(u,v=0):
        t=u/length
        return shift(a,ang,u,v+BOW*4*t*(1-t))
    def level(x,y):
        d=max(0.,min(1.,((x-a[0])*cos(ang)+(y-a[1])*sin(ang))/length))
        return HEIGHT+1.374*4*d*(1-d)
    def pt(u,v,h=0):
        p=coord(u,v)
        return (*p,h+level(*p))
    w.use('Lake_walk')
    n=24
    side=width/2-.074
    stations=[i*length/n for i in range(n+1)]
    centre=LineString([coord(u) for u in stations])
    w.exclusion.append(centre.buffer(width/2,cap_style=2))
    for s in (-1,1):
        # The rails follow the same curve. Block the pane on both sides
        # even through the shallow overlaps between short ramp segments.
        rim=LineString([coord(u,s*side) for u in stations])
        add_walls(w,[(rim.buffer(.044,cap_style=2),HEIGHT,HEIGHT+2.5)])
    for j in range(n):
        l,r=j*length/n,(j+1)*length/n
        w.access.setdefault('ramps',[]).append([coord(l),coord(r),pt(l,0)[2],pt(r,0)[2],width])
        p=Polygon([coord(u,v*width/2) for u,v in ((l,-1),(r,-1),(r,1),(l,1))])
        grade(w,p,level,.247,'b47259','timber')
        # Narrow seams cross the direction of travel.
        for k in range(7):
            u=l+(k+.5)*(r-l)/7
            w.box(coord(u),pt(u,0)[2]-.002,.007,width-.03,.012,'784f42',ang,'timber',1)
        for s in (-1,1):
            v=side*s
            w.bar(pt(l,v,-.172),pt(r,v,-.172),.215,.312,'e2e2db','stone')
            w.bar(pt(l,v,.061),pt(r,v,.061),.134,.09,'586868','metal')
            w.bar(pt(l,v+s*.141,-.187),pt(r,v+s*.141,-.187),.037,.066,'fff0c8','lamp')
            w.bar(pt(l,v,1.096),pt(r,v,1.096),.059,.058,'888d89','metal')
            w.bar(pt(l+.043,v,.559),pt(r-.043,v,.559),.033,.968,'77a2a2','balustrade')
            w.pole(coord(l,v),pt(l,v)[2],pt(l,v)[2]+1.106,.031,'727c7c','metal')
            for k in (.32,.71):
                w.bar(pt(l,k*v,-.41),pt(r,k*v,-.41),.24,.37,'8e999a','metal')
    for i in (0,4,8,12,16,20,24):
        u=i*length/n
        z=pt(u,0)[2]
        w.box(coord(u),z-.67,.61,width-.17,.48,'b2b6b3',ang,'stone')
        for s in (-1,1):
            p=coord(u,s*.963)
            w.pole(p,-.31,z-.41,.196,'adafaa','stone')
            w.pole(p,-.31,.29,.37,'6f7874','stone')
    for s in (-1,1):
        w.pole(coord(length,s*side),.71,1.812,.031,'727c7c','metal')


def boardwalk_garden(w,axis):
    """The timber-edged bank in the view toward the LRC and T4.

    Follow the mapped curve. The opening in the taller bed is the start
    of the stepping stones. The entrance to the bridge remains open.
    """
    from .groundcover import border, DEEP
    from .trees import waterfront_tree
    from .circulation import add_walls
    w.use('Island_border')
    def at(s,d):
        v=axis.interpolate(s)
        u=axis.interpolate(s+.017)
        return shift((v.x,v.y),math.atan2(u.y-v.y,u.x-v.x),0,d)
    def band(start,end,inside,outside):
        n=math.ceil((end-start)/.43)
        steps=[start+(end-start)*i/n for i in range(n+1)]
        return Polygon([at(i,inside) for i in steps]+[at(i,outside) for i in steps[::-1]]).buffer(0)

    # Low violet flowers and narrow leaves between the deck and the
    # lake. Heights follow the boardwalk, independent of the island berm.
    edge=band(3.68,31.85,-2.121,-3.67).difference(w.lakes)
    w.slab(edge,.04,.628,'6b7841','meadow')
    w.rim(edge,.48,.676,.076,'7f705b','stone')
    # The low strip is fine, bright foliage with occasional violet flowers.
    # Its upper layer is a continuous row of narrow paired leaves.
    border(w,edge,.619,763,('496f25','5c8033','588134','43752c'),.39)
    rng=random.Random(671)
    for i in range(183):
        s=3.86+i*.153
        for j in range(4):
            p=at(s+rng.uniform(-.054,.054),-2.31-j*.313+rng.uniform(-.085,.085))
            if not edge.contains(Point(p)):continue
            angle=rng.random()*TAU
            h=rng.uniform(.394,.642)
            d=rng.uniform(.443,.614)
            col=rng.choice(('417328','68952a','82a63c','577f27','7b9d32'))
            w.item('herb',p,.623+h*.5,d,d,h,col,angle,'foliage',1)
            if rng.random()<.128:
                size=rng.uniform(.143,.241)
                w.item('floret',p,.623+h*.921,size,size,size*.974,
                       rng.choice(('b352c6','cd6fdf','9554c7')),angle,'foliage',1)
    for s in (5.078,13.33,21.41,29.66):
        p=at(s,-2.748)
        w.pole(p,.477,1.472,.049,'898877','metal',1)
        for j in range(4):
            b=1.228+.079*j
            w.pole(p,b,b+.051,.073,'f6e7c0','lamp',1)
            w.pole(p,b+.05,b+.071,.11,'777565','metal',1)
    # Narrow vertical boards with a projecting coping. The bed ends
    # before the stone path at 272.77, -50.9.
    timber=band(3.26,17.47,2.13,4.44)
    w.slab(timber,.071,1.182,'90523d','timber')
    w.rim(timber,1.177,1.267,.202,'a26249','timber')
    soil=timber.buffer(-.117)
    w.slab(soil,1.181,1.212,'533f31','surface')
    for s in range(95):
        p=at(3.31+s*.149,2.118)
        w.pole(p,.706,1.175,.007,'62372c','timber',2)
    add_walls(w,[(timber,.07,1.267)])
    border(w,soil,1.209,981,DEEP,1.066)
    # The raised side has a clipped lip below taller woody growth.
    for j in range(76):
        p=at(3.524+.181*j,2.392)
        d=rng.uniform(.49,.602)
        h=rng.uniform(.275,.375)
        w.item('herb',p,1.204+h*.5,d,d,h,rng.choice(('4f7d29','5b832e','3d6724')),
               rng.random()*TAU,'foliage',1)
        p=at(3.524+.181*j,2.998)
        h=rng.uniform(.882,1.447)
        w.item('hedge',p,1.209+h*.532,.961,.938,h,rng.choice(DEEP),rng.random()*TAU,'foliage',1)
    for s,h,seed in ((8.361,4.521,369),(15.66,4.715,815)):
        p=at(s,3.213)
        waterfront_tree(w,p,1.209,h,True,seed)
    w.exclusion.extend([edge,timber])



def bank(w):
    """Street-level gallery view across the timber landing towards T4.

    The thin trees grow on the bank. The low curb, slatted decks, pale
    stepping stones and fieldstone stay clear even on the wider landings.
    Positions fit the relative spacing and heights in the photographs.
    """
    from .groundcover import sward, roots
    from .trees import tree, waterfront_tree, twig
    from shapely.geometry import box

    dry=w.islands.difference(w.lakes).difference(w.island_walk.buffer(.25))
    dry=dry.difference(w.island_stones).difference(w.paving.buffer(.08))
    dry=dry.difference(w.base).intersection(box(277,-98,335,-53))
    rng=random.Random(40972)
    w.use('Island_bank')
    sward(w,dry.difference(box(260,-88,293,-58)),grass_z,4805,1.82,
          palette=('747a38','8c9142','8c8c3f','888644','536c2b','99934c'))
    # A flecked edge above the retaining stones and a band of taller
    # leaves in front of the upright shrubs. Leave the central turf open.
    fringe=dry.intersection(w.islands.boundary.buffer(3.37)).difference(w.islands.boundary.buffer(.61))
    for q in roots(fringe,rng,110,.37):
        h=rng.uniform(.162,.42)
        d=rng.uniform(.32,.88)
        w.item('herb',q,grass_z(q)+.48*h,d,d*.77,h,rng.choice(('737a30','61712e','858235','4f702e')),
               rng.uniform(0,TAU),'foliage',2)

    for i,(x,y,h) in enumerate(((285.64,-79.62,1.818),(289.82,-81.43,1.763),
            (292.86,-83.20,1.972),(296.45,-83.99,2.272),
            (301.22,-84.09,2.647),(306.73,-82.61,2.83))):
        p=x,y
        if not dry.covers(Point(p).buffer(.591)):continue
        z=grass_z(p)
        # Narrow at the tip, bare at the roots. Ring radius and the
        # inclination of the shoots follow the same tapered envelope.
        twig(w,(*p,z-.045),(*p,z+h*.927),.064,'604431')
        for j in range(26):
            a=j*2.39996+i
            u=(j+.5)/26
            r=(.186+.361*sin(math.pi*u)**.66)*(1.-.594*u)*rng.uniform(.765,1.29)
            q=shift(p,a,r)
            bottom=z+h*(.083+.736*u)
            joint=(*q,bottom+.123*h)
            twig(w,(*p,bottom),joint,.022,'74573d')
            tint=rng.choice(('384f27','4a602d','435526','5c6c31','39622e'))
            w.item('hedge',q,joint[2],.49,.476,h*.36,shade(tint,.885+.32*u),a,'foliage',1)
        w.item('clipped',p,z+.514*h,.689,.754,h*.804,'3c572c',i,'leaves')

    def open_root(p):
        return dry.covers(Point(p).buffer(1.05)) and all(math.dist(p,q[:2])>2.83 for q in w.trees)
    for x,y,h in ((291.35,-75.91,14.63),(288.77,-59.73,16.11),
                  (279.1,-61.21,9.18),(298.87,-69.69,10.74),(312.77,-62.59,10.137)):
        p=(x,y)
        if open_root(p):tree(w,p,h,grass_z(p),'palm','Island_bank',rng=rng)
    for i,(p,h,pink) in enumerate((((290.9,-57.66),5.536,False),
                                   ((304.31,-78.18),7.126,False),
                                   ((307.16,-69.48),5.87,False),
                                   ((318.82,-66.11),6.56,True),
                                   ((301.69,-64.36),6.418,False))):
        if open_root(p):
            waterfront_tree(w,p,grass_z(p),h,pink,2261+i,
                            clear=lambda q:dry.contains(Point(q)))
