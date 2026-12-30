"""Performance Theatre, curved foyer and small upper court.

The side of the square is a curved timber backcloth below projecting
lettering. The glass doors are around its end, under the office wing.
The roof tray and narrow pond appear in the lake panorama. The lettering
and cove are visible in the theatre photo. Dimensions are estimates
referenced to the raised square.
"""
from math import atan2,ceil,cos,dist,pi,sin,tau
from random import Random
import shapely
from shapely.geometry import Polygon,Point,LineString,box
from shapely.affinity import scale
from .circulation import add_walls
from .facade import WHITE,Elevation
from .land import rail
from .model import edges,shift,shade
from .square import at,AXIS,surface
from .plaza import relief

AZ=AXIS-pi*.5+.028706
START=at(50.086,-18.593)
CANOPY=5.958
BOTTOM=7.492
TOP=13.592
EDGE=3.57


def point(x,y):
    return shift(START,AZ,x,y)


def patch(*pts):
    return Polygon([point(*p) for p in pts])


def rect(x,X,y,Y):
    return patch((x,y),(X,y),(X,Y),(x,Y))


def face(w,x,y,length,turn=0):
    return Elevation(w,point(x,y),AZ+turn,length,clip=False)


def letters(w):
    """White metal PERFORMANCE characters with open bowls and side returns."""
    def stroke(*points):
        return LineString(points).buffer(.075,cap_style=2,join_style=2,mitre_limit=4)
    def oval(x,z,a,b):
        return scale(Point(x,z).buffer(1,quad_segs=11),a,b)
    p=shapely.union_all([box(0,0,.153,1),box(.123,.501,.326,1),oval(.299,.75,.23,.25)])
    p=p.difference(box(.155,.648,.302,.862).union(oval(.296,.755,.089,.107)))
    f=shapely.union_all([box(0,0,.153,1),box(.12,.867,.481,1),box(.118,.443,.423,.576)])
    o=oval(.299,.5,.299,.506).difference(oval(.299,.5,.141,.364))
    glyphs=dict(P=p,E=f.union(box(.12,0,.487,.143)),R=p.union(stroke((.293,.561),(.497,.007))),
                F=f,O=o,M=stroke((.075,0),(.075,.96),(.354,.231),(.614,.96),(.614,0)),
                A=stroke((.066,0),(.291,.96),(.541,0)).union(box(.13,.233,.453,.371)),
                N=stroke((.073,0),(.073,.964),(.509,.032),(.509,1)),
                C=o.difference(box(.393,.312,.67,.698)))
    x=14.328
    for letter in 'PERFORMANCE':
        g=glyphs[letter].intersection(box(-.075,0,.774,1))
        g=scale(g,1.313,1.104,origin=(0,0))
        origin=point(x,-EDGE+.23)
        relief(w,origin,AZ,CANOPY+.027,g,.216,'f7f7f4','surface',side='cdd2d0')
        w.box(shift(origin,AZ,.385,.049),CANOPY+.016,.609,.387,.048,'847e75',AZ,'metal',1)
        x+=g.bounds[2]+.104


def veil(f,front=False):
    """The seams in the square mesh panels alternate by half a row."""
    count=round(f.l/1.368)
    dx=f.l/count
    h=TOP-BOTTOM
    f.band((TOP+BOTTOM)*.5,-.192,h,.286,'879196','metal')
    f.band(TOP-.061,.036,.136,.387,WHITE,'frame')
    f.band(BOTTOM+.03,.039,.147,.409,'d5d6d4','frame')
    for i in range(count):
        x=dx*(i+.5)
        y=BOTTOM
        while y<TOP-.02:
            high=min(TOP,y+(.764 if y==BOTTOM and i%2 else 1.498))
            offset=.046 if i%2 else .034
            f.box(x,(y+high)/2,offset,dx-.012,high-y-.013,.134,'d8d9dc' if i%2 else 'dddfe1','screen')
            f.box(x,high-.032,offset+.061,dx-.032,.023,.034,'b6b8b6','metal',1)
            y=high
        f.box(x-dx/2,BOTTOM+h/2,.093,.022,h,.052,'d1d4d2','frame',1)
    if not front:return
    f.box(14.115,TOP-1.308,.136,12.471,.231,.041,'a4a9ae','metal')
    for i in range(12):
        f.box(7.884+1.132*i,TOP-1.317,.151,.037,.266,.052,'dee0df','metal')
    # A static identification card in place of the changing LED programme.
    f.box(3.993,10.702,.244,6.758,4.267,.303,'4e5056','metal')
    f.box(3.993,10.702,.417,6.489,4.076,.068,'242730','surface')
    f.box(3.993,10.702,.456,4.996,4.015,.029,'8a2332','surface')
    for j in range(18):
        x=1.489+.264*j
        f.brace(x,8.822,x+.373,9.261,.482,.041,.011,'ae3542')
    f.sign('北师香港浸会大学',11.016,.491,3.415,.408,'f1ddbc',3.999)
    f.sign('演 艺 厅',10.322,.491,1.943,.372,'f0d4b5',3.999)


def roof(w):
    # The theatre roof stops well short of the office elevation.
    x,X=.17,22.716
    y,Y=1.427,41.941
    base=rect(x,X,y,Y)
    inside=rect(6.103,X-1.339,y+1.874,Y-1.733)
    w.slab(base,BOTTOM,TOP-1.376,'bdbfbc','metal')
    w.slab(inside,TOP-1.394,TOP-1.327,'a39a8f','roof')
    w.slab(base.difference(inside),TOP-1.378,TOP-.073,'edeeeb','frame')
    w.rim(base,TOP-.164,TOP,.196,'ebede9','frame')
    for j in range(18):
        u=1.521+j*.213
        w.box(point(u,29.869),TOP-.027,.137,20.361,.105,'74787c',AZ,'metal')
        w.box(point(u,29.869),TOP+.041,.092,20.372,.051,'ced1cc',AZ,'frame',1)
    for j in range(28):
        w.box(point(3.319,19.749+.746*j),TOP+.079,3.976,.036,.045,'dee1e0',AZ,'frame',1)
    w.box(point(X-1.517,7.371),TOP-.619,.089,7.453,.484,'6b8b85',AZ,'metal')
    veil(face(w,x,y,X-x),True)
    veil(face(w,X,y,Y-y,pi/2))
    veil(face(w,X,Y,X-x,pi))
    veil(face(w,x,Y,Y-y,-pi/2))
    for j in range(4):
        p=point(x+(.141 if j%2==0 else X-x-.141),y+(.14 if j<2 else Y-y-.14))
        w.pole(p,TOP-.088,TOP+.682,.018,'73787b','metal',1)
    add_walls(w,[(base,BOTTOM,TOP)])


def backcloth(w):
    """The wall rounds forward, then runs flat along the canopy soffit."""
    f=face(w,0,0,26.496)
    b=.669
    l,r=4.014,25.63
    f.box(13.11,(b+5.129)*.5,-.261,26.22,5.129-b,.684,'744636','timber')
    f.box(3.014,2.093,.087,1.973,2.961,.268,'4f4037','metal')
    for s in (-1,1):
        f.box(3.03+s*.419,2.071,.231,.802,2.823,.054,'685345','timber')
        f.box(3.021+s*.113,1.877,.302,.037,.441,.069,'b8a991','metal',1)
    f.box(3.014,3.617,.717,2.181,.575,1.88,'d6b89f','frame')
    # Copper-coloured panels roll out over the stage in a quarter circle.
    # Each panel has shared vertex normals through the bend. Using tilted
    # boxes here left black gaps where the flat backs met the cove.
    curve=[(.274,b),(.274,3.483)]
    for k in range(1,29):
        angle=k*pi/56
        curve.append((.274+1.796*(1-cos(angle)),3.483+1.796*sin(angle)))
    curve.append((EDGE-.091,5.279))
    count=18
    for i in range(count):
        x=l+(r-l)*i/count
        X=l+(r-l)*(i+1)/count
        tint=shade('cc896b',1+sin(i*2.311)*.01)
        for j,((p,h),(q,H)) in enumerate(zip(curve,curve[1:])):
            w.face([(*f.at(x,p),h),(*f.at(X,p),h),(*f.at(X,q),H),(*f.at(x,q),H)],tint,'veneer')
            if i:
                w.bar((*f.at(x,p+.004),h-.004),(*f.at(x,q+.004),H-.004),.022,.013,'784733','metal',1)
        for index in (1,29):
            p,h=curve[index]
            f.box((x+X)*.5,h,p+.006,X-x,.025,.027,'7e4937','metal',1)
    for i in range(4):
        for j in range(3):
            f.box(26.19+1.104*i,.952+1.713*j,.069,1.093,1.701,.319,'c0a18a','stone')
    f.box(25.706,2.821,.277,.139,5.358,.383,'ad866d','stone')
    f.box(25.048,3.469,.422,.096,.108,.414,'cfcabe','metal',1)
    f.box(25.033,3.427,.61,.179,.144,.269,'e8e2da','frame',1)
    f.box(25.036,3.438,.752,.096,.085,.027,'48535a','glass',1)
    for u in (5.225,23.407):
        w.pole(f.at(u,3.252),5.231,5.298,.091,'fff1d4','lamp')
    # Raised stage with pale flank and three narrow access steps.
    deck=rect(-1.918,25.95,-5.467,.351)
    w.slab(deck,.078,b-.121,'c9bba6','stone')
    w.slab(deck,b-.123,b,'ded7c8','paving')
    surface(w,deck,b)
    for j in range(3):
        x=-3.091+.391*j
        z=.119+(j+1)*(b-.119)/3
        w.box(point(x+.199,-4.235),z*.5,.403,2.389,z,'d4cabc',AZ,'stone')
        surface(w,rect(x,x+.398,-5.425,-3.04),z)
    # Cream portal returns with a horizontal seam through the panels.
    f.box(-1.784,3.022,1.834,.366,4.723,3.478,'d5c0ac','stone')
    for i in range(3):
        for j in range(3):
            f.box(-1.121+1.221*i,1.527+1.543*j,.239,1.196,1.532,.104,'d3b59e','stone')
    add_walls(w,[(rect(-1.973,-1.51,-EDGE+.124,.054),b,5.63)])


def foyer(w):
    """Reflective curved end of the canopy beside the upright blue sign."""
    from .landmarks import drum
    # Break the curve into pane widths. The entrance replaces three bays.
    # The aluminium portal is to the right of the centre of the curve.
    pts=[point(34.674+9.228*cos(a),7.833+9.228*sin(a))
         for a in (-2.456,-2.279,-2.103,-1.927,-1.751,-1.575,-1.145,-.968,-.791,-.614)]
    room=Polygon([point(25.667,0),*pts,point(42.672,4.764),point(42.683,17.84),point(25.179,17.673)])
    w.slab(room,.023,CANOPY-.316,'2b4042','slate')
    add_walls(w,[(room,.04,CANOPY-.322)])
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        length=dist(p,q)
        g=Elevation(w,p,atan2(q[1]-p[1],q[0]-p[0]),length,clip=False)
        g.glass(length*.5,2.911,.129,length,5.486,4 if i==5 else 1,'234854',.058)
        g.band(1.088,.211,.084,.064,'365181','mark')
        g.band(5.031,.221,.819,.308,'dad6d1','metal')
        g.band(.264,.16,.258,.188,'4b4e50','metal')
        g.box(.02,2.696,.22,.075,5.572,.127,'435256','metal')
        if i==5:
            g.glass(length*.5,1.629,.393,length-.277,2.89,4,'253b42',.093)
            g.band(3.172,.396,.291,.38,'a2a19e','metal')
            for sign in (-1,1):
                g.box(length*.5+sign*1.83,1.656,.393,.311,3.068,.392,'aaa8a1','metal')
                g.box(length*.5+sign*.288,1.542,.55,.048,.816,.091,'979894','metal')
                g.box(length*.5+sign*1.001,1.642,.552,1.844,.081,.091,'686969','metal')
            g.box(length+.788,1.029,.742,.847,1.721,.282,'203874','metal')
            g.box(length+.788,1.701,.895,.738,.034,.038,'6b9ac7','metal')
            g.sign('演艺厅',1.218,.906,.621,.169,'efefec',length+.788)
            g.sign('PERFORMANCE',.997,.907,.7,.089,'e1edff',length+.788)
            g.sign('‹‹‹',.659,.907,.492,.21,WHITE,length+.788)
            g.box(length+.774,.209,.729,.962,.126,.424,'323d59','metal')
        if i==1:
            g.box(.673,4.314,.557,.102,.08,.686,'adaea8','metal')
            g.box(.663,4.287,.796,.147,.16,.295,'ebebe7','frame')
            g.box(.66,4.281,.951,.069,.064,.073,'3e4547','metal')
    # Side return running back from the curved glass to the administration.
    g=face(w,42.709,2.523,14.212,pi/2)
    g.glass(g.l*.5,2.628,.172,g.l,5.02,10,'315264',.067,True)
    for i in range(4):
        p=g.at(1.23+i*4.213,.337)
        drum(w,p,.266,.069,5.488,'c7c9c3')
        add_walls(w,[(Point(p).buffer(.266),.07,5.428)])


def canopy(w):
    # At the garden end the thin roof becomes a terrace over the foyer.
    ledge=patch((-1.976,-EDGE),(40.06,-EDGE),(44.005,-1.428),(50.461,.407),
                (50.21,17.584),(26.051,17.483),(24.68,4.028),(-1.976,4.006))
    w.slab(ledge,CANOPY-.611,CANOPY-.147,'dad7d1','frame')
    w.slab(ledge,CANOPY-.152,CANOPY,'d4d0c9','paving')
    surface(w,ledge,CANOPY,True)
    w.rim(ledge,CANOPY-.758,CANOPY+.025,.193,'e8e4dc','surface')
    for j in range(38):
        x=-1.94+j*1.107
        w.box(point(x,-EDGE-.004),CANOPY-.351,.012,.011,.702,'b4b1ac',AZ,'metal',1)
        for k in range(5):
            y=-EDGE+.211+k*1.399
            w.box(point(x,y+.672),CANOPY+.008,.016,1.355,.018,'989d9b',AZ,'metal',1)
    for k in range(5):
        w.box(point(19.037,-EDGE+.211+k*1.399),CANOPY+.009,41.924,.017,.021,'999d9c',AZ,'metal',1)
    # Return at the lake end, rising above the first step.
    w.slab(rect(-1.961,-1.759,-EDGE,.149),.101,CANOPY-.311,'ddd4ca','stone')
    glass=[(23.37,-EDGE+.176),(39.977,-EDGE+.176),(43.932,-1.264),(50.207,.556)]
    for a,b in zip(glass,glass[1:]):
        p,q=point(*a),point(*b)
        rail(w,p,atan2(q[1]-p[1],q[0]-p[0]),dist(p,q),CANOPY,1.113,True)
        add_walls(w,[(LineString((p,q)).buffer(.041),CANOPY,CANOPY+1.102)])
    for i in range(8):
        x=27.28+i*2.178
        w.box(point(x,-2.991),CANOPY-.644,.391,.128,.046,'ffecd1',AZ,'lamp')
    letters(w)


def pool(w):
    from .trees import shrub
    from .landmarks import drum
    rng=Random(4913)
    centre=point(36.831,11.716)
    disk=Point(centre).buffer(6.499,quad_segs=36)
    w.slab(disk,CANOPY-.009,CANOPY+.236,'e2d7c3','stone')
    w.slab(disk.buffer(-.157),CANOPY+.235,CANOPY+.283,'d6b69b','paving')
    w.rim(disk,CANOPY+.238,CANOPY+.319,.224,'ece5da','stone')
    surface(w,disk,CANOPY+.275,True)
    for i in range(35):
        angle=AZ-i*tau/35
        p=shift(centre,angle,6.231)
        q=shift(centre,angle-tau/35,6.231)
        if 5<=i<=14 or i>24:
            rail(w,p,atan2(q[1]-p[1],q[0]-p[0]),dist(p,q),CANOPY+.32,.989,True)
        w.bar((*shift(centre,angle,2.734),CANOPY+.281),(*p,CANOPY+.281),.009,.008,'a18f7c','metal',1)
    drum(w,centre,2.992,CANOPY+.254,CANOPY+.804,'65655c','stone')
    drum(w,centre,2.926,CANOPY+.798,CANOPY+.903,'416822','meadow')
    drum(w,centre,2.419,CANOPY+.868,CANOPY+1.008,'7e7666','stone')
    drum(w,centre,2.295,CANOPY+1.003,CANOPY+1.022,'427284','glass')
    for j in range(51):
        angle=j*tau/51
        shrub(w,shift(centre,angle,2.658),.423,CANOPY+.827,
              rng.choice(('456735','365d22','597e32')),width=.592,lod=1)
    add_walls(w,[(Point(centre).buffer(3.041),CANOPY,CANOPY+1.226)])
    for u,v in ((34.596,7.556),(40.841,10.337)):
        p=point(u,v)
        drum(w,p,.061,CANOPY+.269,CANOPY+.91,'594b42','metal')
        drum(w,p,.342,CANOPY+.898,CANOPY+.964,'6e5142','timber')
        for i in range(3):
            angle=AZ+i*tau/3
            q=shift(p,angle,.672)
            w.box(q,CANOPY+.714,.396,.377,.068,'58453c',angle,'timber')
            w.box(shift(q,angle,.188),CANOPY+.911,.048,.402,.491,'614941',angle,'timber')
            for j in (-1,1):
                w.box(shift(q,angle,0,j*.164),CANOPY+.49,.239,.042,.433,'413c38',angle,'metal')


def side_wall(w):
    # Stepped slate courses on the lake side terminate below the
    # perforated white box. The height increases towards the road.
    rng=Random(1478)
    f=face(w,-.416,42.186,37.023,-pi*.5)
    n=28
    side=rect(-.444,.946,5.161,42.226)
    w.slab(side,.071,4.457,'686966','slate')
    add_walls(w,[(side,.073,4.476)])
    def crown(x):
        return 6.12+1.627*cos(pi*x/f.l)
    for i in range(n):
        dx=f.l/n
        x=dx*(i+.5)
        left=x-dx/2
        right=x+dx/2
        z=crown(x)
        z0=crown(left)
        z1=crown(right)
        # A shallow continuous cement cap slopes over the rectangular tile.
        f.brace(left,z0,right,z1,.039,.17,.588,'c2bfb1')
        f.brace(left,z0-.102,right,z1-.102,.081,.042,.438,'706d66')
        f.box(x,(z-.144)*.5,-.111,dx+.01,z-.144,.328,'595f62','slate')
        for j in range(ceil(z/.813)):
            b=.086+j*.813
            h=min(z-.134-b,.796)
            if h<=.035:continue
            color=shade('777a7c',rng.uniform(.93,1.069))
            if h<.796 or b+.813>z-.137:
                upper0=min(z0-.103,b+.801)
                upper1=min(z1-.103,b+.801)
                if min(upper0,upper1)>b:
                    w.face([(*f.at(left+.006,.197),b),(*f.at(right-.006,.197),b),
                            (*f.at(right-.006,.197),upper1),(*f.at(left+.006,.197),upper0)],color,'stone')
            else:
                f.box(x,b+.395,.121,dx-.012,.792,.148,color,'stone')
    for x in (10.24,26.726):
        f.box(x,1.458,.199,1.882,2.632,.184,'454b4a','metal')
        f.box(x,1.439,.249,1.635,2.57,.132,'706d67','metal')
        f.box(x,2.888,.869,2.416,.167,1.544,'e4ded3','stone')
        f.box(x,2.784,.921,2.289,.036,1.532,'ae9f8f','metal')
        for s in (-1,1):
            f.box(x+s*.101,1.331,.363,.032,.483,.094,'baad9e','metal',1)
    service_stair(w)


def service_stair(w):
    """The outside flight at the street end is separate from the stage steps."""
    from .landmarks import stairs
    f=face(w,24.634,42.813,25.027,pi)
    f.band(3.367,.048,6.708,.272,'4b4f58','slate')
    f.band(6.717,.047,.226,.594,'81807a','metal')
    f.band(3.352,.174,.026,.063,'8b8982','metal')
    for j in range(15):
        f.box(.193+j*1.683,3.432,.204,.019,6.44,.026,'84827b','metal',1)
    f.box(3.174,2.158,.31,5.381,4.12,.37,'464342','metal')
    for j in range(42):
        f.box(3.174,.252+.09*j,.527,5.13,.069,.061,'6f6e69','metal',1)
    f.box(3.299,4.384,1.145,6.616,.367,2.866,'dbd8ca','stone')
    rail(w,f.at(0,2.432),f.a,6.579,4.559,1.058,True)
    for base in (.133,3.991):
        f.box(9.837,base+1.349,.328,1.966,2.698,.287,'3b3834','metal')
        for s in (-1,1):
            f.box(9.837+.442*s,base+1.322,.511,.842,2.531,.102,'817b71','metal')
            f.box(9.837+.444*s,base+1.727,.572,.491,.988,.07,'324054','glass')
            f.box(9.837+.097*s,base+1.174,.634,.04,.453,.066,'cfcac0','metal',1)
    # White returning landing, straight-flight treads with a short pause
    # halfway, slender dark handrails and a solid concrete stringer.
    def patch(x,X,d,D):return Polygon([f.at(x,d),f.at(X,d),f.at(X,D),f.at(x,D)])
    for left,right,top in ((8.629,11.044,3.991),(14.886,16.292,2.071)):
        p=patch(left,right,.471,2.742)
        w.slab(p,top-.336,top,'e1dbcb','stone')
        surface(w,p,top,True)
        f.box(.5*(left+right),top-.388,2.741,right-left,.733,.162,'e8e1d4','frame')
        rail(w,f.at(left,2.624),f.a,right-left,top,1.039)
        if left<10:rail(w,f.at(left,.613),f.a-pi/2,2.077,top,1.039)
    for left,right,h,H in ((11.044,14.886,3.991,2.071),(16.292,20.137,2.071,.139)):
        stairs(w,f.at(right,1.593),f.at(left,1.593),H,h,2.202,False,'c3bcad',.161,True)
        for d in (.553,2.704):
            f.brace(left,h-.246,right,H-.246,d,.607,.17,'e9e2d6')
            for z in (.493,1.062):
                f.brace(left,h+z,right,H+z,d,.044,.044,'393e3d')
            for k in range(13):
                x=left+k*(right-left)/12
                z=h+k*(H-h)/12
                f.box(x,z+.49,d,.034,1.13,.035,'414443','metal',1)
    f.box(15.421,.931,1.582,.367,1.873,2.052,'cbc7b8','stone')
    f.box(11.149,.887,.693,1.013,1.514,.772,'c7c7bc','hvac')
    for u in (10.917,11.369):
        w.pole(f.at(u,1.099),.374,1.506,.128,'8d8780','metal')
    # A low stone enclosure turns back around the air handling well.
    p=patch(21.941,25.012,.076,3.064)
    w.rim(p,.079,4.293,.231,'8b8d88','stone')
    w.rim(p,4.289,4.399,.279,'b6b3ac','stone')
    f.box(23.464,1.389,3.09,1.183,2.572,.112,'6c6b66','metal')
    for j in range(20):
        f.box(23.466,.304+.112*j,3.166,1.093,.041,.073,'857f77','metal',1)
    add_walls(w,[(p,.062,4.399),(patch(15.231,15.603,.56,2.61),.092,1.819)])


def theatre(w,p,t):
    # Maintain the mapped joins at the offices, but do not carry the
    # upper auditorium or its opaque walls across the forecourt.
    hall=p.intersection(rect(.018,25.988,-.043,42.213))
    w.slab(hall,.014,CANOPY-.362,'544c44','slate')
    w.slab(p.intersection(rect(24.578,34.974,17.73,44.83)),.033,BOTTOM,'b0a78f','stone')
    upper=rect(1.256,22.335,2.83,41.761)
    w.slab(upper,4.277,BOTTOM+.024,'50505a','slate')
    add_walls(w,[(hall,.023,CANOPY-.301),(upper,4.277,BOTTOM)])
    roof(w)
    side_wall(w)
    backcloth(w)
    foyer(w)
    canopy(w)
    pool(w)
