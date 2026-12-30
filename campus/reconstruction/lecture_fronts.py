"""Facades and first-floor clearances along the fan of teaching buildings.

The high view over the LRC separates three things that look like one band
from the island. A freestanding frame wraps the projecting bay, a stone
pier continues down to the path and a glazed teaching space spans several
open bays at T5. The frame at T6 sits above a dark wall with five small
windows. Dimensions and the portions behind the columns are inferred.
"""
from math import cos,pi
from random import Random
import shapely
from shapely.geometry import LineString, Polygon

from .model import parts,edges,shift
from .facade import Elevation,WHITE,METAL
from .circulation import add_walls
from .court_wings import rect
from .lecture import FLOORS,ACCENTS
from .land import outline,rail
from .lake_wing import awning_light,bands

# Starting at the western end of each long elevation, in metres.
SPLIT={'T4':46.64,'T5':46.04,'T6':44.47,'T7':45.36}
TAN={'T4':'b58f69','T5':'b99367','T6':'b79267','T7':'bc9667'}
DARK='454148'
LIGHT='9d9995'
POST='e2e1db'
GLASS='395260'

def axis(w,p):
    q,a,l=next(v for v in edges(next(parts(p.simplify(.15)))) if v[2]>58 and cos(v[1])>.4)
    return Elevation(w,q,a,l)


def recessed(w,p,t):
    """Return the same solids for the renderer and the walking surface."""
    f=axis(w,p)
    west=17.286
    end=SPLIT[w.key]-.64
    open_bays=[rect(f,-.73,west,1.8,-5.968)]
    # Do not cut through the window slots or the vertical masonry pier.
    if w.key=='T5':
        open_bays.append(rect(f,21.248,end,1.81,-6.183))
        passage=rect(f,23.098,27.389,2.12,-17.14)
    if w.key=='T6':
        passage=rect(f,12.63,16.927,2.12,-18.31)
    if w.key!='T7':
        shapely.prepare(passage)
        w.portals[w.key]=(passage,3.104)
    passage,clearance=w.portals[w.key]
    void=shapely.union_all([*open_bays,passage])
    # The stair is recessed into the classroom side of the bridge.
    left,right=pocket(w.key)
    p=p.difference(rect(f,left,right,.083,-4.752))
    lower=p.difference(void)
    # The deck in the T7 opening is a storey higher.
    solids=[(lower,0,3.104)]
    if clearance>3.11:
        solids.append((p.difference(passage),3.104,clearance))
    solids.append((p,clearance,t))
    for g in parts(p.intersection(void)):
        w.slab(g,.078,.142,'cbc5b9','paving')
        w.access.setdefault('decks',[]).append([outline(g),.142])
        w.exclusion.append(g)
    for open_bay in open_bays:
        soffit=open_bay.intersection(p).difference(passage if clearance>3.2 else Polygon())
        w.slab(soffit,3.061,3.137,'d7d6cd','frame')
    if clearance>3.2:
        w.slab(passage.intersection(p),clearance-.063,clearance+.08,'d7d6cd','frame')
    for part in parts(p.intersection(passage)):
        for q,a,l in edges(part):
            if l<6:continue
            g=Elevation(w,q,a,l,clip=False)
            g.band(clearance*.5,-.017,clearance-.061,.077,'e2ddd2','stone')
            g.band(.269,-.055,.27,.075,'696564','slate')
            for x in (1.34,4.16,7.01,9.92,12.816):
                if x>=l-1:break
                g.box(x,clearance*.5,-.087,.034,clearance,.042,'8e897c','metal',1)
                g.box(x,clearance-.1,-.31,1.56,.071,.158,'fce1ab','lamp',2)
    return solids


def pier(f,x,d,b,t,width=.534,depth=.516,color=POST):
    f.box(x,(t+b)/2,d,width,t-b,depth,color,'frame')
    f.box(x,b+.174,d,width+.026,.349,depth+.024,'888480','stone',1)
    add_walls(f.w,[(rect(f,x-width/2,x+width/2,d-depth/2,d+depth/2),b,t)])


def panel_windows(f,left,right,d,b,t,n):
    """Peach tile panels alternating with narrow shaded, silver-capped windows."""
    pitch=(right-left)/n
    h=t-b
    for j in range(n):
        x=left+(j+.5)*pitch
        f.box(x,b+h*.5,d,pitch,h,.169,'bb977e','stone')
        for z in (b+h*.328,b+h*.668):
            f.box(x,z,d+.092,pitch,.022,.021,'785b54','metal',1)
        mid=x-pitch*.153
        width=pitch*.516
        f.glass(mid,b+h*.519,d+.161,width,h-.154,1 if width<1.32 else 2,'324757',.086,True)
        for side in (-1,1):
            f.box(mid+side*(width/2+.047),b+h*.5,d+.209,.143,h-.024,.42,POST,'frame')
        f.box(mid,b+.079,d+.231,width,.132,.362,'8b827b','stone')


def high_bay(f):
    """Box projecting to the west. The deep trim is open between the ribs."""
    left,right=3.539,17.64
    length=right-left
    x=(right+left)*.5
    z1,z2=FLOORS[1:3]
    panel_windows(f,1.387,17.265,.068,z1,z2,7)
    # A full-depth cheek at the right, where this bay meets the dark wall.
    f.box(17.553,(z1+z2)*.5,1.227,.363,z2-z1+.05,2.857,LIGHT,'slate')
    f.box(.169,(z1+z2)*.5,1.09,.321,z2-z1+.02,2.641,'cecdca','slate')
    for z,h in ((z1-.08,.368),(z2-.071,.514)):
        f.box(x,z,2.496,length,h,.358,LIGHT,'slate')
        f.box(x,z-.026,.074,length,h-.066,.363,'ccc9bf','stone')
        f.box(x,z+.5*h,2.496,length+.057,.039,.379,'dddace','metal',1)
        # The lower and upper beams are deliberately staggered.
        for j in range(6 if z>5 else 5):
            u=left+.14+j*(length-.283)/(5 if z>5 else 4)
            f.box(u,z,.991,.313,h-.048,2.886,'d9d6ce','frame')
    f.box(left*.5,z2-.075,2.502,left,.522,.337,LIGHT,'slate')
    f.box(left*.5,z2-.089,1.194,left,.297,2.438,'dedbd2','stone')
    f.box(left+.131,4.924,2.502,.249,3.168,.333,'e7e3dc','frame')
    f.box(x,z1-.026,.143,length,.257,.362,POST,'frame')
    for i in (0,1,2,3):
        u=(.547,4.058,9.229,16.956)[i]
        pier(f,u,-.158,.052,3.103)
    # Back of the sheltered walk is well inside the outline.
    f.box(8.606,1.617,-5.964,17.318,2.966,.131,'bfbab2','stone')
    f.glass(7.18,1.61,-5.833,9.967,2.716,9,'2d4450',.073,True)
    for u in (2.171,6.91,11.589,15.514):
        f.box(u,2.98,-2.642,2.19,.079,.142,'ffe4ad','lamp',2)
    f.box(17.251,1.594,-2.907,.132,3.003,6.119,'cac4b8','stone')


def screen(f,start,stop,d,n,light=False):
    """Dark stone box with three separate heights of light in each bay."""
    x=(start+stop)*.5
    l=stop-start
    col=LIGHT if light else DARK
    for z,h in ((3.382,.409),(6.292,.401)):
        f.box(x,z,d*.5,l+.037,h,d+.296,col,'slate')
    for u in (start+.152,stop-.149):
        f.box(u,4.85,d*.5,.309,3.123,d+.316,col,'slate')
    # The second reveal is canted. Its further end returns behind the pier.
    gap=1.365 if light else .335
    first=start+.397
    run=l-gap-.397
    depth=d-.482
    f.glass(first+run/2,4.861,depth,run,2.591,n,GLASS,.076)
    for z in (3.619,4.329,5.527,6.133):
        f.box(first+run/2,z,depth+.067,run,.081,.13,'485058','metal',1)
    for j in range(n):
        u=first+(j+.5)*run/n
        if j in (1,2,6,9):
            awning_light(f,u,4.921,depth+.111,run/n-.097,1.061)
    if light:
        f.box(stop-.778,4.902,d*.5,1.416,2.671,d+.283,col,'slate')
        f.sign(f.w.key,5.624,d+.189,.697,.483,'faf9f3',stop-.803)
    for q in (first,first+run):
        f.box(q,4.87,depth+.195,.093,2.692,.494,'a9a9a3','metal')


def undercroft(f):
    k=f.w.key
    end=f.l
    high_bay(f)
    middle=31.58
    # Projecting vertical pier stops at the opening at T7.
    f.box(19.251,3.23,.357,3.487,6.411,.837,DARK,'slate')
    f.box(24.239,4.914,.133,13.377,3.166,.32,DARK,'slate')
    f.box(20.997,3.223,.79,.258,6.278,.12,DARK,'slate')
    screen(f,20.908,middle,.966,11)
    screen(f,middle,end-.028,1.189,13,True)
    if k=='T5':
        for u in (25.64,30.855,36.522,42.027,45.62):
            pier(f,u,.19,.049,3.263,.548,.74)
        f.box(33.304,1.622,-6.13,24.073,2.991,.177,'dedace','stone')
        f.glass(36.537,1.579,-5.998,17.439,2.789,15,'2e4755',.084,True)
        f.door(34.671,.145,-5.711,3.875)
        for u in (22.319,28.136,31.672,37.396,43.718):
            f.box(u,3.006,-3.107,2.019,.068,.117,'ffe2ac','lamp',2)
        f.box(33.382,3.111,.225,24.455,.34,1.218,'d0cec6','stone')
        f.box(21.213,1.603,-2.849,.064,3.021,6.103,'817b71','slate')
        f.box(end-.615,1.606,-2.995,.155,3.061,6.256,'9e9c93','stone')
    else:
        f.box((end+17.451)*.5,1.64,.243,end-17.451,3.224,.549,DARK,'slate')
        for j,u in enumerate((22.524,24.754,28.051,33.597,37.556,41.607)):
            f.glass(u,1.524,.573,.772,2.414,1,'2e4651',.079,True)
            f.box(u,1.39,.651,.818,.086,.128,METAL,'metal')
            f.box(u,2.744,.66,.931,.117,.336,'333539','metal')
            if j in (1,5):awning_light(f,u,1.811,.651,.661,.813)
        f.box((end+17.554)*.5,.202,.51,end-17.554,.347,.184,'3c3a3a','slate')
    f.box(end-.243,3.232,.448,.519,6.437,.98,'8e8b84','slate')


def main_wall(f,t):
    stop=SPLIT[f.w.key]
    face=Elevation(f.w,f.start,f.a,stop)
    undercroft(face)
    bands(face,t)
    galleries(Elevation(f.w,f.at(stop),f.a,f.l-stop))

def galleries(f,rear=False):
    """Long stepped floor edges with no rail across the mouths of bridges."""
    k=f.w.key
    w=f.w
    accent={'T4':'d1ab29',**ACCENTS}[k]
    depth=4.284 if rear else 2.852
    walk=rect(f,.001,f.l,-.009,depth)
    edge=LineString([f.at(0,depth-.071),f.at(f.l,depth-.071)])
    bridge_key=k if rear else 'T'+str(int(k[1])-1)
    interlock=[g.buffer(.139) for g,b,t,n,r in w.sites[bridge_key][0] if r=='overhang_wing']
    if k=='T4' and not rear:interlock=[]
    if k=='T4':interlock.append(w.portals[k][0].buffer(.113))
    clear=edge.difference(shapely.union_all(interlock))
    stair=k!='T4' and not rear
    spans=[(.0,f.l)]
    if stair:
        left,right=pocket(k)
        left-=SPLIT[k]
        right-=SPLIT[k]
        spans=[(0,left),(right,f.l)]
        stairwell(f,left,right)
    for u,v in spans:
        f.box((u+v)*.5,10.32,.046,v-u,20.56,.134,'dfdccf','stone')
    floors=FLOORS
    if k=='T4':
        from .teaching_level import DELTA
        floors=(FLOORS[0],*(z+DELTA for z in FLOORS[:-1]))
    for i,(low,high) in enumerate(zip(floors,floors[1:])):
        h=high-low
        middle=low+h*.5
        f.band(low-.138,depth*.48,.316,depth*1.059,'dbd9cf','stone')
        joined=i>=2 or (k=='T5' and i==1)
        # At bridge mouths the raised edge has a flush threshold instead
        # of a kerb. Keep the nosing and its joints only on the open side.
        if joined:f.band(low-.144,depth,.275,.151,WHITE,'frame')
        for line in shapely.get_parts(clear if joined else edge):
            if line.length<.074:continue
            lip=Elevation(w,line.coords[0],f.a,line.length)
            lip.band(low+.038,.071,.458,.162,WHITE,'frame')
            lip.band(low+.252,.071,.146,.161,'e9e8e1','frame')
            for j in range(4):
                lip.band(low-.139+.11*j,.158,.012,.019,'bcbbb8','metal',1)
        if i>=1:
            if i>=2 or stair:
                opening=clear if i>=2 or k=='T5' else edge
                for line in shapely.get_parts(opening):
                    if line.length>.1:rail(w,line.coords[0],f.a,line.length,low+.243,.962,True)
                for part in parts(walk.difference(w.portals['T4'][0]) if k=='T4' and i==2 else walk):
                    w.access.setdefault('high',[]).append([outline(part),low])
            else:
                for line in shapely.get_parts(edge.difference(w.portals['T4'][0]) if k=='T4' else edge):
                    if line.length>.1:rail(w,line.coords[0],f.a,line.length,low+.243,.958,True)
        # A single large colored bay is visible beyond the grey glass.
        # Its position stays the same on successive floors.
        if i>=2 and not rear:
            pos=f.l-(7.536 if k=='T6' else 7.924)
            width=6.236
            f.box(pos,middle,.122,width,h-.182,.108,accent,'stone')
            f.box(pos-.317,middle,.237,.356,.174,.124,'5f5840','metal',1)
            for side in (-1,1):
                x=pos+side*(width*.5+.874)
                f.box(x,middle,.164,1.54,h-.224,.141,'bfa785','timber')
                for dx in (-.34,.34):
                    f.box(x+dx,low+1.29,.282,.646,2.487,.104,'e7d6ac','timber')
                    f.glass(x+dx,low+1.601,.357,.17,1.22,1,'34434b',.029)
                    f.box(x+dx*.299,low+1.035,.407,.035,.322,.087,'a9aba7','metal',1)
                f.box(x,low+2.868,.306,1.491,.44,.052,'5b665e','screen')
            length=pos-5.325
        else:
            length=f.l-.839
        for start,end in spans:
            size=min(end-.366,length+.354)-(start+.354)
            if size>.514:
                x=start+.354+size*.5
                f.glass(x,middle-.054,.225,size,h-.657,max(1,round(size/1.344)),
                        '334c59',.079,True)
                f.box(x,low+.273,.331,size,.132,.346,'b5b4a6','stone')
        if i==0 and not rear and k!='T4':
            f.door(f.l-8.012,.157,.432,4.161)
        f.band(high-.344,depth*.515,.114,depth-.143,'cfcdc3','metal')
        f.band(high-.441,depth*.642,.087,.069,'f1d9a3','lamp',2)
        for j in range(10):
            f.band(high-.402,.442+j*(depth-.581)/10,.088,.041,'e1dfd8','metal',1)
    # The coast side of the gallery has an overhanging roof with piers
    # one bay back from the rail. Most of it is shadow, even at noon.
    f.band(20.507,depth*.481,.304,depth*1.031,'c5c3ba','stone')
    f.band(20.545,depth,.517,.221,'e6e5df','frame')
    f.band(21.49,.164,1.731,.424,'554f46','screen')
    f.band(21.875,depth*.447,.374,depth*1.178,'cecbbf','frame')
    f.band(21.62,depth-.14,.714,.198,TAN[k] if not rear else WHITE,'brick' if not rear else 'frame')
    if not rear:
        f.box(.065,13.314,depth*.5,.194,13.99,depth,TAN[k],'brick')
        f.box(f.l-.124,11.761,depth*.489,.293,20.802,depth+.021,'9a9892','slate')
    for j in range(max(2,round(f.l/5.92))+1):
        count=max(2,round(f.l/5.92))
        u=.72+(f.l-1.416)*j/count
        if stair and left-.61<u<right+.546:
            u=left-.367 if u<(left+right)*.5 else right+.367
        if k=='T4' and w.portals[k][0].distance(shapely.Point(f.at(u,depth*.498)))<.342:
            f.box(u,15.71,depth*.485,.388,12.064,.443,POST,'frame')
        else:
            pier(f,u,depth*.485,.118,21.865,.413,.449)
        f.box(u,21.365,depth-.162,.166,1.284,.184,WHITE,'metal')
    if k=='T4' and rear:
        # The top tread projects to the far side of the covered path.
        # A small landing merges into the upper gallery on either side.
        patch=w.portals[k][0].intersection(rect(f,-.116,f.l+.116,2.982,6.317))
        w.slab(patch,6.637,6.94,'c9c3b8','paving')
        for part in parts(patch):
            w.access.setdefault('high',[]).append([outline(part),6.94])


def west_wall(f,t):
    """Returns of the classroom balconies, set against a tall tiled blade."""
    l=f.l
    span=l*.392
    f.band((t+6.41)*.5,.056,t-6.41,.149,TAN[f.w.key],'brick')
    f.box((l+span)*.5,14.784,.225,l-span,16.874,.496,'868382','slate')
    f.band(21.976,.253,2.484,.541,'84817d','slate')
    f.band(23.273,.25,.123,.643,'b9b7ad','metal')
    f.box(l-.031,14.801,.304,.217,16.913,.621,'93918c','slate')
    for j,z in enumerate(FLOORS[2:6]):
        f.box((l+span)*.5,z-.259,.482,l-span,.033,.039,'535051','metal',1)
        f.glass(span*.5,z+1.551,.166,span-.572,2.669,4,'354452',.083,True)
        f.box(span*.5,z-.147,1.253,span+.426,.342,2.847,'d8d5ca','stone')
        for h in (.221,.892):
            f.box(span*.5,z+h,2.57,span+.432,.559,.214,WHITE,'frame')
            for u in (-.102,span+.116):
                f.box(u,z+h,1.344,.206,.562,2.456,WHITE,'frame')
        for u in (.214,span-.236):
            f.box(u,z+1.581,.517,.368,3.156,.479,POST,'frame')
    for j,z in enumerate(FLOORS[3:6]):
        u=l-2.531
        f.box(u,z+1.584,.489,.89,2.83,.135,'373940','metal')
        for m in (-1,0,1):
            f.glass(u,z+1.581+m*.904,.572,.764,.84,1,'3a5769',.058)
    f.sign(f.w.key,7.83,.524,1.35,.91,'dededb',l*.632)
    panel_windows(f,0,l-5.954,.054,.178,3.084,3)
    panel_windows(f,0,l,.07,3.23,6.179,6)
    for z in (3.236,6.383):
        f.band(z,.373,.304,.939,LIGHT,'slate')


def east_wall(f,t):
    """Narrow end at the road with a dark stair and inset strip windows."""
    width=f.l
    f.band(t*.5,.055,t,.143,'c4c1bd','stone')
    f.box(width*.763,t*.495,.189,width*.475,t*.997,.353,'615f5b','slate')
    for i,z in enumerate(FLOORS[:6]):
        f.glass(width*.745,z+1.633,.443,.912,2.698,1,'37525c',.079,True)
        f.box(width*.743,z+1.487,.535,1.026,.075,.179,'444750','metal')
        f.glass(width*.194,z+1.986,.197,width*.282,.539,5,'293e4d',.055)
        f.band(z+.017,.373,.061,.045,'7e7e76','metal',1)
    f.band(t,.164,.147,.55,'d0cfc8','frame')


def pocket(key):
    # Visible at the end of the colored bay in the upper gallery photographs.
    start={'T5':57.137,'T6':54.836,'T7':59.272}[key]
    return start,start+4.079


def stairwell(f,left,right):
    """Stair return inside the deep red-painted reveal beside the bridge."""
    from .landmarks import stairs
    w=f.w
    step_width=1.677
    middle=.5*(left+right)
    f.box(middle,10.413,-4.71,right-left,20.737,.134,'885442','stone')
    for x in (left,right):
        f.box(x,10.361,-2.274,.116,20.644,4.689,'c89a81','stone')
        f.box(x,10.371,.047,.248,20.603,.263,WHITE,'frame')
    f.box(middle,20.507,-2.433,right-left,.375,4.844,'c9c5b6','stone')
    for i,(base,cap) in enumerate(zip(FLOORS,FLOORS[1:])):
        f.box(left+.372,base+1.745,-3.624,.554,.88,.169,'e4c5a3','stone')
        f.sign(str(i+2),base+1.733,-3.51,.425,.673,'463d3a',left+.372)
        f.box(right-.034,base+2.763,.348,.302,.132,.249,'dce2dd','lamp',2)
        if i==len(FLOORS)-2:continue
        low_x=middle+.889
        high_x=middle-.889
        mid=(base+cap)*.5
        landing=rect(f,left+.043,right-.043,-4.655,-2.914)
        w.slab(landing,mid-.218,mid,'bcb6aa','paving')
        w.access.setdefault('high',[]).append([outline(landing),mid])
        start=.093
        far=-3.009
        for u,d0,d1,b,t in ((low_x,start,far,base,mid),(high_x,far,start,mid,cap)):
            p,q=f.at(u,d0),f.at(u,d1)
            stairs(w,p,q,b,t,step_width,False,stone='b9b4aa',riser=.157,floating=True)
            w.bar((*p,b-.188),(*q,t-.196),step_width,.252,'dad6c8','frame')
            x=middle+(.084 if u>middle else -.084)
            p,q=f.at(x,d0),f.at(x,d1)
            for h in (.482,.993):
                w.bar((*p,b+h),(*q,t+h),.054,.056,'77766d','metal')
            for j in range(7):
                z=b+(t-b)*j/6
                w.pole(f.at(x,d0+(d1-d0)*j/6),z,z+.992,.024,'787874','metal',1)
