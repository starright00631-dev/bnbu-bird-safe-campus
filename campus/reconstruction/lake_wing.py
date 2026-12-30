"""Lake-facing elevation of T4 from the 2023 photograph and teaching gallery."""

from math import cos,sin
from .catalogue import FRONTAGES
from .facade import WHITE, METAL
from .model import shift, shade

COTTA = 'b28a64'
SLATE = '827f80'
SILVER = 'aab1b5'

def awning_light(f,x,z,d,width,h):
    """A glass sash hinged at the top with two short side arms."""
    a=f.a
    u=width/2
    def corner(dx,bottom):
        return *f.at(x+dx,d+(.167 if bottom else .01)),z+(-.5 if bottom else .5)*h
    lo,ro,ri,li=corner(-u,True),corner(u,True),corner(u,False),corner(-u,False)
    f.w.face([lo,ro,ri,li],'54748a','glass',1)
    for p,q in ((lo,li),(ro,ri),(lo,ro)):
        f.w.bar(p,q,.034,.038,'415060','metal',1)
    for q in (lo,ro):
        f.w.bar(q,(*shift(q,a,0,.17),z-.14*h),.026,.022,SILVER,'metal',1)


def bands(f,top):
    from .lecture_fronts import TAN
    # The folded header arrangement repeats on the angled wings. The T4
    # photo supports the count, the panorama supports the repeated pattern.
    info=FRONTAGES['T4_island']
    n=info['lights']
    length=f.l
    key=f.w.key
    tile=TAN[key]
    margin=info['margin_left'] if key=='T4' else 1.981
    pitch=(length-margin-info['margin_right'])/n
    f.band((6.35+top)/2,.091,top-6.35,.221,tile,'brick')
    # Header ends coincide with the dark verticals picked along the four
    # image lines. Runs are indexed from the corner under the T4 lettering.
    for row,(z,headers) in enumerate(zip((18.33,14.82,11.26,7.84),info['headers_top_down'],strict=True)):
        for i in range(n):
            center=margin+(i+.5)*pitch
            drop=.33 if (row==1 and 15<=i<51 or row==2 and 15<=i<33) else 0.
            drop+=.24 if row==3 and 26<=i<53 else 0.
            drop+=.29 if row==0 and i>=60 else 0.
            height=1.287+drop
            mid=z-drop*.5
            f.glass(center,mid,.244,pitch,height,1,'45677c',.04)
            f.box(center,z+.68,.33,pitch,.074,.175,'28363e','metal')
            f.box(center,mid-height/2,.345,pitch,.061,.28,'565251','metal')
            if i%9 in (3,4) or row==3 and 13<=i<=18:
                f.box(center,z+.27,.313,pitch,.045,.067,METAL,'metal',1)
                if (i+row*3)%7 in (1,2,4):awning_light(f,center,mid-.224,.315,pitch-.073,.864)
        for left,right,return_index in headers:
            f.box(margin+(left+right)*pitch/2,z+.779,.582,(right-left)*pitch+.208,.188,.827,WHITE,'frame')
            f.box(margin+return_index*pitch,z+.003,.582,.261,1.726,.827,WHITE,'frame')
        # Narrow movement joints separating courses of ochre tile.
        f.band(z+.91,.215,.025,.012,'785e51','metal',1)
    # An open beam rack rises behind the wall. Only the pale coping
    # touches the wall itself. No solid parapet over the exposed plant.
    f.band(top-.029,.133,.072,.337,'bda785','stone')
    for j in range(1,7):
        f.box(length*j/7,20.44,.205,.025,2.58,.023,'8b6f5a','metal',1)


def recessed(w,p,t):
    """The corner tables sit under the slab, in front of the café glazing.

    Keep the through-stair at the other end. Split the solid at the underside
    of the balcony so the same recess is present in the walk and the mesh.
    """
    from .circulation import volumes
    from .lecture_fronts import axis
    from .court_wings import rect
    f=axis(w,p)
    lobby=rect(f,-4.12,11.621,-6.159,4.32)
    return [
        *volumes(w,p.difference(lobby),0,3.157,'main_wing'),
        *volumes(w,p,3.157,t,'main_wing')
    ]


PEACH='c79981'
CAP='eae6dc'
FRAME='37434b'


def tiles(g,lights,b,t,*,fins=.244,doors=()):
    """Full-height window pattern. Limits are along the face of each return.

    Some lights have an opening panel in the middle, and an unbroken
    spandrel below. Keep the ceramic tile courses behind the fins only.
    """
    h=t-b
    middle=(b+t)/2
    left=0
    for index,(u,v) in enumerate((*lights,(g.l,g.l))):
        if u-left>.02:
            x=(u+left)*.5
            g.box(x,middle,.029,u-left+.015,h,.151,shade(PEACH,(1.04,.99,1.02)[index%3]),'stone')
            for k in (1,2):
                g.box(x,b+k*h/3,.109,u-left,.022,.018,'754f49','metal',1)
            g.box(x,b+.109,.118,u-left,.204,.036,'826c62' if b<1 else PEACH,'stone',1)
        left=v
        if u==v:continue
        x=(u+v)*.5
        width=v-u
        door=index in doors
        g.box(x,middle,.006,width,h,.174,'2e3941','metal')
        g.glass(x,middle,.115,width-.061,h-.083,2 if door else 1,'375261',.054)
        for pos in ((.721,) if door else (.312,.691)):
            g.box(x,b+pos*h,.186,width,.078,.091,FRAME,'metal')
            g.box(x,b+pos*h-.038,.211,width,.016,.074,'778583','metal',1)
        if door:
            for side in (-1,1):
                g.box(x+side*.118,b+1.071,.312,.031,.603,.057,'bfc4c0','metal',1)
                for z in (.794,1.348):
                    g.box(x+side*.118,b+z,.264,.03,.033,.111,'adb8b8','metal',1)
            g.box(x,b+.126,.186,width,.166,.121,'828e93','metal')
        elif width>1.215:
            g.box(x,b+h*.501,.188,.066,h*.371,.089,FRAME,'metal')
            if index%3==1:
                awning_light(g,x+.243*width,middle,.223,width*.452,h*.341)
            if b>2:
                for k in range(1,11):
                    g.box(u+k*width/11,b+.284,.209,.016,.561,.018,'596768','metal',1)
                g.box(x,b+.582,.215,width,.039,.033,'687174','metal',1)
        for side in (-1,1):
            g.box(x+side*(width*.5+.049),middle,fins*.5+.085,.131,h+.027,fins+.102,CAP,'frame')


def cafe(f):
    from .lecture_fronts import pier
    from .society_court import link,table,pipe
    from .court_wings import rect
    from .land import outline
    w=f.w
    # The lower glazed corner recedes almost six metres from the lake.
    # The inner return stops at the pair of swing doors under the canopy.
    back=link(f,(-.023,-6.131),(11.631,-6.131))
    tiles(back,[(.286,2.103),(3.182,5.176),(6.318,8.017),(9.035,11.067)],.153,3.162,doors=(1,3))
    side=link(f,(.021,-12.528),(.021,-6.101))
    tiles(side,[(.315,2.361),(3.451,5.68)],.153,3.162,doors=(0,))
    right=link(f,(11.601,-6.121),(11.601,0))
    tiles(right,[(.537,2.579),(3.638,5.519)],.153,3.162,doors=(0,))
    # Columns and downpipes under the cantilever. A collar protects the
    # base of each column where it meets the paving.
    for k,(x,d) in enumerate([(-2.346,.224),(-2.293,-7.852),(-2.251,-12.424),(4.427,.271),(10.722,.314)]):
        pier(f,x,d,.138,3.198,.692,.722,'e6e4de')
        if k in (0,1,3):
            p=f.at(x+.405,d-.196)
            w.pole(p,.169,3.162,.067,'d7d7cd','frame')
            for z in (.37,1.793,2.876):
                w.pole(p,z,z+.031,.079,'a7a7a1','metal',1)
            w.pole(p,.129,.321,.105,'8b8b83','metal',1)
    for j,v in enumerate((-1.442,-3.712,-6.22)):
        for k,u in enumerate((-.431,2.618,5.727,8.617)):
            if j==2 or (k==3 and j==1):continue
            table(w,f.at(u,v),f.a+.183+k*.193-j*.31)
    ceiling=rect(f,-3.451,11.683,-13.21,1.195).difference(rect(f,-.033,11.82,-13.59,-6.246))
    w.slab(ceiling,3.149,3.27,'cec9bb','frame')
    for x in (-2.391,1.031,4.427,7.613,10.722):
        f.box(x,3.061,-2.432,.274,.218,7.041,'d8d4ca','frame')
    for d in (-12.391,-9.391,-7.731,-5.718,-3.215,-.338):
        length=3.418 if d<-6 else 14.938
        f.box(-3.33+length*.5,3.084,d,length,.174,.28,'c6c5be','frame')
    for j in range(2):
        pipe(w,f.at(-2.947,-.619-.184*j),f.at(11.829,-.619-.184*j),2.903,.007,.098-.041*j)
    pipe(w,f.at(-1.706,-12.932),f.at(-1.706,-.602),2.891,0,.091)
    pipe(w,f.at(-1.714,-5.235),f.at(11.732,-5.235),2.912,0,.081)
    for u,d in [(-1.24,-10.518),(-1.24,-6.376),(-1.112,-2.097),(2.51,-2.097),(5.946,-2.18),(9.36,-2.18),(7.329,-4.349)]:
        f.box(u,3.067,d,1.127,.171,.229,'999990','metal',1)
        f.box(u,2.976,d,1.073,.035,.183,'fff4d1','lamp')
    for d in (-7.833,.187):
        f.box(-3.163,2.981,d,.527,.132,.173,'939083','metal',1)
        f.box(-3.403,2.873,d,.223,.132,.185,'ece9dd','frame',1)
        f.box(-3.521,2.873,d,.016,.108,.14,'3b4048','metal',1)
    for j in range(4):
        w.box(f.at(-1.217,-6.615-j*.157),.163,2.513,.117,.024,'928e85',f.a,'metal',1)
    floor=rect(f,-3.707,11.664,-13.338,1.622)
    w.slab(floor,.103,.168,'c4c0b5','paving')
    w.access.setdefault('decks',[]).append([outline(floor),.168])
    w.exclusion.append(floor)


def base(f):
    """A planted wedge, a stone pier and a separate oriel over the lower walk."""
    from .society_court import link
    from .court_wings import rect
    from .circulation import add_walls
    from shapely.geometry import Polygon
    w=f.w
    cafe(f)
    turn=link(f,(-1.597,-9.49),(-1.597,.128))
    turn.box(turn.l/2,5.032,-.745,turn.l,3.065,1.514,'bc9277','stone')
    tiles(turn,[(.377,1.521),(2.117,3.923),(4.953,5.661),(6.762,7.476)],3.543,6.461)
    # The terrace is canted relative to the face above. Its edge moves
    # outwards by about three metres across the seven window openings.
    fan=link(f,(-1.644,.096),(17.914,.453))
    fan.band(5.077,-.227,3.015,.537,'c5937b','stone')
    windows=[(.219,1.251),(3.078,4.927),(6.401,8.202),(9.108,9.964),
             (11.673,13.446),(14.321,15.081),(16.756,18.357)]
    tiles(fan,windows,3.557,6.47,fins=.343)
    for x in (-.148,1.649):
        fan.box(x,5.009,.476,.247,2.921,.892,CAP,'frame')
    def plan(points):
        return Polygon([f.at(u,d)for u,d in points])
    slab=plan([(-3.424,-13.243),(-3.424,1.049),(17.962,4.413),(18.512,1.988),
        (21.513,2.031),(21.518,-.282),(-.046,-.303),(-.046,-13.243)])
    w.slab(slab,3.146,3.537,'d3d0c8','frame')
    w.rim(slab,3.121,3.736,.153,'94918f','slate')
    w.rim(slab,3.721,3.773,.193,'b0ada7','stone')
    planted=rect(f,-3.245,-1.96,-8.359,.273)
    w.slab(planted,3.541,3.734,'473b34','stone')
    for j in range(41):
        x=-2.603+.407*sin(j*7.531)
        f.box(x,3.747,-j*.2,.362,.134+.098*cos(j*3.),.285,'546033','turf',1)
    wedge=plan([(-1.819,-.441),(-1.817,.993),(17.966,4.404),(17.968,-.431)])
    w.slab(wedge,6.394,6.791,'a39d95','slate')
    w.slab(wedge,6.353,6.408,'e0ddd2','frame')
    w.rim(wedge,6.787,6.956,.097,'c9c4b6','frame')
    w.slab(wedge.buffer(-.111,join_style=2),6.788,6.844,'245630','turf')
    for j in range(1,7):
        x=17.954-2.747*j
        depth=.537+(x+1.81)*.172
        f.box(x,6.845,depth*.5+.316,.042,.01,depth,'193d26','turf',1)
    # Tall tiled cheek visible at the end of the sloping white soffit.
    wall=plan([(17.858,-.244),(17.856,4.4),(18.293,4.37),(18.358,1.619),
               (20.997,1.641),(21.06,-.281)])
    w.slab(wall,3.392,6.877,'736f6b','slate')
    f.box(20.031,5.05,1.549,3.347,3.54,.446,'574d4d','slate')
    # Six rooftop planters occupy the narrow ledge over the glass bay.
    stone=link(f,(20.711,2.619),(42.405,1.592))
    stone.band(4.912,-1.361,3.168,2.586,'716c6c','slate')
    stone.band(5.027,-.401,2.807,.246,'393e44','metal')
    c=stone.l*.501
    width=stone.l-2.147
    for h in (3.506,6.612):
        stone.band(h,-1.303,.526,2.907,'9d9b99','slate')
        stone.band(h-.264,-1.218,.032,2.67,'dcd9cc','frame')
    for u in (.363,stone.l-.342):
        stone.box(u,5.065,-.446,.743,3.646,1.193,'918e8d','slate')
    stone.glass(c,5.071,-.182,width,2.603,17,'44606e',.086)
    for j in range(18):
        x=c-width*.5+width*j/17
        stone.box(x,5.051,-.101,.079,2.763,.149,'323d44','metal')
        if j in (4,5,7,13):
            awning_light(stone,x+width/34,5.042,-.047,width/17-.114,.867)
    for h in (4.528,5.572):
        stone.box(c,h,-.072,width,.089,.141,'505652','metal')
    stone.band(6.906,-.589,.133,1.268,'cfccc0','frame')
    for j in range(6):
        x=(j+.5)*stone.l/6
        stone.box(x,6.976,-.641,stone.l/6-.223,.056,1.149,'7b8058' if j in (0,2,5) else '646345','turf')
    # Ground panels and a setback entrance under the projecting bay.
    lower=link(f,(11.603,.041),(46.615,.041))
    lights=[(.38,1.992),(3.543,5.424),(6.255,7.09),(8.231,9.31),
            (10.879,12.419),(13.138,14.847),(16.251,18.234),
            (19.172,20.841),(22.817,24.63),(25.78,26.65),
            (27.85,29.587),(30.737,31.576),(32.839,34.003)]
    tiles(lower,lights,.163,3.376,fins=1.183,doors=(6,))
    lower.box(lower.l/2,3.182,.526,lower.l,.261,1.046,'dcd7cc','frame')
    lower.box(21.898,2.021,.181,1.417,.507,.124,'275b95','metal')
    lower.sign('T4',2.054,.246,.436,.221,'fbf6ea',21.905)
    lower.box(21.898,1.863,.249,1.218,.024,.022,'dadeda','metal',1)
    for x in (5.901,6.232):
        p=lower.at(x,1.41)
        w.pole(p,.164,1.064,.113,'b22219','metal')
        w.pole(p,1.014,1.172,.043,'b43828','metal')
        lower.box(x,1.18,1.414,.251,.059,.068,'bc2019','metal')
    f.box(44.521,4.872,.032,4.42,3.511,.399,'524f50','slate')
    add_walls(w,[(rect(f,-1.683,18.15,-9.446,.106),3.558,6.736),
                 (rect(f,11.619,46.614,.059,1.27),.117,3.146)])


def end_wall(f,top):
    """Dark grey staggered tiles with three narrow, triple-light slots."""
    x0=f.l*.405
    length=f.l-x0
    f.band((top+6.35)/2,.095,top-6.35,.253,'956f53','brick')
    # The deep wall and the thin south return make a sharp overhanging edge
    # at the lake corner. A pale soffit separates it from the lower columns.
    f.box(x0+length*.5,14.774,.883,length-.011,16.79,1.72,'827f7b','slate')
    f.band(21.78,.884,2.798,1.72,'827f7b','slate')
    f.band(23.218,.886,.093,1.813,'c3c1ba','metal')
    f.box(f.l-.168,14.795,.951,.336,16.936,2.09,'9a9794','slate')
    for j in range(3):
        x=f.l-2.314
        z=11.638+j*3.426
        f.box(x,z,1.791,.884,2.962,.132,'35363c','metal')
        for m in range(3):
            f.glass(x,z+(m-1)*.921,1.878,.709,.832,1,'426071',.061)
        for i in (-1,1):
            f.box(x+i*.418,z,1.887,.069,2.966,.193,'626467','metal')
        f.box(x0+length*.5,z-1.726,1.757,length,.042,.022,'464244','metal')
    f.sign('T4',7.793,1.839,1.484,1.031,'dedad2',x0+.417*length)
    for j in range(4):
        z=6.38+3.473*j
        x=x0*.5-.471
        f.glass(x0*.54,z+1.631,.313,3.94,2.752,3,'395363',.078)
        f.box(x,z,1.614,x0+1.164,.323,3.423,'d2cec5','stone')
        f.box(x,z-.188,3.25,x0+1.189,.163,.21,'dfdfd5','frame')
        for h in (.329,1.015):
            f.box(x,z+h,3.243,x0+1.164,.586,.199,WHITE,'frame')
            for side in (-1,1):
                f.box(x+side*(x0*.5+.484),z+h,1.674,.213,.586,3.254,WHITE,'frame')
        for s in (-1,1):
            f.box(x+s*(x0*.5-.551),z+1.721,.86,.348,3.489,.36,'e5dfd3','stone')
    f.box(2.62,23.237,-.574,4.745,.117,.626,'4a5058','metal',1)
    for j in range(3):
        f.box(2.62,23.32,-.074-j*.71,4.643,.074,.64,'364258','solar',1)
    for k in range(14):
        f.box(.38+k*(f.l-.62)/14,23.416,1.746,.021,.422,.021,SILVER,'metal',1)
    f.band(23.614,1.746,.032,.027,SILVER,'metal',1)
    f.box(f.l-.25,23.616,1.685,.02,.922,.027,SILVER,'metal',1)
