"""The perforated roof screen and long entrance flight of University Hall."""
from math import cos, sin, pi
from shapely.geometry import Polygon, Point, LineString
from .facade import Elevation, WHITE, TRIM
from .model import shift,TAU,rectangle
from .land import rail,outline
from .landmarks import stairs,drum


from .circulation import add_walls
from .square import surface
from .model import edges,parts
from math import atan2

FRONT=16.044
SILL=6.991
VEIL=14.251
START=18.293


def hall(w,p,t):
    # Run along the long side from the end adjacent to the square. The
    # auditorium has an upper veil, while the glazed foyer has a thinner
    # projecting roof at a lower level and a recessed pedestrian arcade.
    q,a,l=max(edges(p),key=lambda e:e[2])
    if a>0:q=shift(q,a,l);a-=pi
    f=Elevation(w,q,a,l)
    def local(x,y):return f.at(x,-y)
    def rect(x,X,y,Y):
        return Polygon([local(x,y),local(X,y),local(X,Y),local(x,Y)])
    hall_end=p.intersection(rect(START,l+3,-1,44))
    foyer=p.difference(hall_end)
    ground=p.difference(rect(-3.01,4.193,-.11,42.163))
    w.slab(ground,.061,SILL-.29,'39494b','slate')
    w.slab(foyer,SILL-.319,FRONT-.62,'48616a','surface')
    w.slab(hall_end,SILL-.337,VEIL+.011,'574f4b','slate')
    add_walls(w,[(ground,.08,SILL-.277),(p,SILL-.279,FRONT)])
    plaza_face(w,f,local,rect,foyer)
    approach(f)
    # Only the auditorium end and the long part over its entrance
    # receive the perforated surround, which folds over the rear roof.
    side=Elevation(w,local(START,0),a,l-START)
    screen(side,t,.17,2.938,3.076)
    back=Elevation(w,local(l,0),a+pi/2+.061,37.235)
    loading(back)
    screen(back,t,2.856,2.796,2.929)
    inner=Elevation(w,local(l,37.246),a+pi,l-START)
    screen(inner,t,2.784,.027,1.296)
    roof(w,f,local,rect,t)


def plaza_face(w,side,pt,rect,foyer):
    length=40.872
    f=Elevation(w,pt(0,length),side.a-pi/2,length)
    shadow='31424b'
    # The front glass is one floor above a shaded, recessed lobby.
    # Slender bright mullions return around the corner onto the avenue.
    w.slab(rect(-.322,5.023,-.144,40.886),SILL-.52,SILL-.05,'a69f91','frame')
    w.slab(rect(-2.808,-.318,-2.253,40.74),SILL-.32,SILL+.033,'929591','metal')
    w.slab(rect(-2.40,5.244,-.52,40.87),.106,.216,'beb7a9','paving')
    for i in range(5):
        f.box(20.44,4.037+i*.62,-4.073,40.131,.091,.143,'62808b','metal')
    f.glass(20.331,3.346,-4.057,40.434,6.153,27,'294955',.076,True)
    # Three pairs of tall doors under the cantilever. A continuous
    # glazing bar crosses the line of the transoms on each side.
    for x in (15.81,20.426,25.042):
        f.glass(x,1.827,-3.912,4.486,3.134,4,'1d4650',.082)
        f.box(x,3.404,-3.877,4.51,.123,.151,'3d5358','metal')
        for s in (-1,1):
            f.box(x+s*.167,1.642,-3.769,.046,.822,.048,'aebbc2','metal')
            f.box(x+s*1.037,1.591,-3.827,2.051,.064,.037,'458fc4','mark',1)
    for x in (1.32,8.384,15.554,28.689,35.247,38.908):
        q=f.at(x,.448)
        w.pole(q,.128,SILL-.074,.344,'ebe8e0','frame')
        w.pole(q,.204,.441,.384,'968e83','metal')
        add_walls(w,[(Point(q).buffer(.357),.06,SILL)])
    for k in range(13):
        f.box(1.62+k*3.104,SILL-.561,-1.83,.193,.041,.991,'fff5d4','lamp',2)
    for x,X,n in ((1.844,27.962,17),(29.247,40.776,8)):
        a0=x+.14
        f.glass((a0+X)/2,11.293,.29,X-a0,8.395,n,'3a5059',.097)
        for j in range(n+1):
            f.box(a0+(X-a0)*j/n,11.287,.399,.076,8.43,.142,'b3bcb9','metal',1)
    for x,width in ((1.011,2.064),(28.618,1.338)):
        f.box(x,11.312,.265,width,8.604,.501,'eeeee8','frame')
        for j in range(4):f.box(x,8.693+j*1.839,.521,width,.014,.023,'a6a4a0','metal',1)
    f.band(SILL,.269,.33,.591,'a0a8ac','metal')
    f.band(15.546,.451,.117,.739,'c4c8c6','metal')
    # Thin canopy anchored above the central doors. Fritted outer apron
    # changes to clear glass at the cantilever roots.
    width=15.773
    f.box(20.615,6.646,3.68,width,.142,7.361,'90a6a8','balustrade')
    f.box(20.615,6.632,5.918,width,.178,3.173,'ebe9e2','frame')
    for j in range(13):
        f.box(12.832+j*1.305,6.742,3.671,.075,.084,7.372,'c3c8c6','metal')
    for d in (1.422,2.94,4.386,5.913,7.461):
        f.box(20.615,6.764,d,width+.019,.078,.073,'acb7b6','metal')
    f.box(20.615,6.571,7.431,width+.042,.269,.222,WHITE,'frame')
    for j in range(7):
        f.box(20.689,.221,-1.711+j*.579,width,.021,.029,'878a88','stone',1)
    # The ground view shows an unobstructed colonnade. A dark slot
    # drain runs across the two outer bays, level with the sill.
    for a,b in ((.395,12.59),(28.817,40.281)):
        x=(a+b)/2
        f.box(x,.186,1.425,b-a,.049,.389,'695f58','stone')
        f.box(x,.213,1.425,b-a,.027,.332,'494f4c','metal')
        for k in range(5):
            f.box(x,.229,1.301+k*.062,b-a,.019,.027,'959891','metal',1)
    side.glass(8.557,11.28,.134,17.052,8.255,11,'374f59',.081)
    side.glass(8.219,3.523,.129,7.82,6.381,5,'34525d',.075)
    side.box(18.164,11.434,.287,3.771,8.762,.709,'d9ceb4','stone')
    side.box(2.286,SILL-.166,1.148,7.42,.346,2.592,'949596','metal')
    # The central portion of the corner is open at ground level.
    for x in (5.021,11.774):
        w.pole(side.at(x,.463),.173,SILL,.282,'ebe9e2','frame')


def screen(f,t,left,right,projection):
    l=f.l
    w=f.w
    # Slender slashes inset in charcoal tile below a perforated metal veil.
    main=f.l>50
    f.band((VEIL+5.984)*.5,.105,VEIL-5.984,.238,'50545a','slate')
    n=round(l/2.455)
    for j in range(n):
        x=(j+.5)*l/n
        rise=2.11+(j*3%5)*.658
        dx=(.274-(j*3%4)*.187)*rise
        h=7.274 if j%4==1 else VEIL
        f.brace(x,h,x+dx,h+(rise if h<9 else -rise),.334,.139,.104,'a6a79f')
    if not main:
        f.band(4.569,.127,2.943,.316,'54535a','slate')
    high=VEIL
    width=l+left+right
    mid=.5*(l+right-left)
    f.box(mid,high,projection/2-.184,width,.146,projection+.465,'aaaead','metal')
    f.box(mid,high+2.277,.52,width,4.564,1.436,'989b99','metal')
    f.box(mid,high+2.247,projection-.237,width,4.412,.091,'889499','screen')
    count=round(width/1.098)
    pitch=width/count
    for j in range(count):
        x=pitch*(j+.5)-left
        for k in range(3):
            b=high+.063+k*1.461
            # The low strip is continuous. Above, the smaller slots
            # are staggered in two bands, with exposed vertical ribs.
            f.box(x,b+.721,projection,pitch-.016,1.436,.149,'d2d9db' if k else 'c8cece','surface')
            f.box(x-pitch*.5,b+.723,projection+.033,.036,1.476,.194,'aeb6b8','metal')
            if k and (j*13+3*k)%11 not in (4,9):
                h=b+.298+.147*((2*j+k)%7)
                f.box(x,h,projection+.087,pitch*.703,.106,.033,'919da1','metal')
                f.box(x,h-.049,projection+.125,pitch*.714,.024,.075,'eaeae6','frame',1)
            for u in (-.331,0,.331):
                for n in (0,1):
                    f.box(x+u,b+.204+n*.817,projection+.092,.052,.036,.014,'96a1a3','metal',1)
            f.box(x,high-.103,projection*.5,.036,.057,projection,'808a88','metal',1)
    for h in (high+.06,high+1.521,high+2.977,t-.042):
        f.box(mid,h,projection+.052,width,.057,.142,'c1cacc','metal')


def approach(f):
    w=f.w
    a=57.924
    b=43.933
    end=10.248
    offset=3.568
    width=5.196
    low=.139
    high=3.874
    stairs(w,f.at(a,offset),f.at(b,offset),low,high,width,False,'988e80')
    def rect(x,X,d,D):return Polygon([f.at(x,d),f.at(x,D),f.at(X,D),f.at(X,d)])
    deck=rect(end,b,.954,6.282)
    # Thick stone cheek with a sloping top wall and planted base.
    w.slab(deck,.124,high-.113,'bbb8b1','stone')
    w.slab(deck,high-.117,high,'bdb7ab','paving')
    for j in range(48):
        f.box(end+.382+j*.687,high+.006,3.592,.019,.013,5.247,'908f88','metal',1)
    w.access.setdefault('decks',[]).append([outline(deck),high])
    w.exclusion.append(rect(4.,f.l,.031,8.013))
    # Treads have a line of reflective full height panes on the inner side.
    for j in range(22):
        x=b+(a-b)*(j+.5)/22
        z=low+(high-low)*(a-x)/(a-b)
        top=5.876+(a-x)*.103
        f.glass(x,(z+top)/2,.815,(a-b)/22,top-z,1,'203c49',.038)
        f.box(x,(z+top)/2,.889,.044,top-z,.071,'243c42','metal',1)
        if z<1.47:f.box(x,1.513,.911,(a-b)/22,.046,.016,'26569c','mark',1)
    # Two landing joints interrupt the run of grey risers.
    for x in [b+3.91,b+9.508]:
        h=low+(high-low)*(a-x)/(a-b)
        f.box(x,h+.036,3.541,.074,.067,5.172,'878c8d','metal',1)
    f.glass(64.074,2.578,.585,12.235,4.782,11,'2c4d59',.051)
    f.box(64.071,1.494,.664,12.23,.047,.018,'285c98','mark')
    f.glass((end+b)/2,6.672,.889,b-end,5.557,23,'34535f',.08,True)
    f.door(31.316,high,.993,6.123)
    f.door(19.318,high,1.167,5.303)
    stairs(w,f.at(3.045,offset),f.at(end,offset),low,high,width,False,'b2a797')
    rail(w,f.at(end+.03,6.167),f.a,b-end-.086,high,1.108,True)
    f.box((end+b)*.5,3.57,6.209,b-end,.589,.306,'cfccc2','stone')
    # Sloping cream surround leaves the glazed stair visible below.
    x1=18.425
    x2=f.l-.407
    f.brace(x1,11.287,x2,4.354,1.94,3.262,2.356,'e0dacc')
    f.brace(x1,9.592,x2,2.669,1.719,.287,3.327,'81868d')
    f.brace(x1,12.937,x2,6.017,1.885,.093,2.462,'bebbb5')
    for k in (-.548,.557):
        f.brace(x1,11.281+k,x2,4.353+k,3.131,.023,.044,'9a9b9a')
    for j in range(33):
        m=(j+.5)/33
        z=11.284-6.926*m
        f.box(x1+(x2-x1)*m,z,3.139,.019,3.12,.026,'aaa9a2','metal',1)
    f.sign('大学会堂    UNIVERSITY HALL',9.961,3.216,10.312,.562,'555455',28.029)
    for x in (58.536,69.34):
        f.box(x,2.164,1.153,.875,4.288,1.973,'646264','slate')
    f.door(65.672,.102,.822,4.38)
    # The rake dies into a solid return at the end of the dark wall.
    # Close the gap at ankle height and carry the return into the corner.
    jamb=rect(x2-.713,x2+.483,-.097,3.087)
    w.slab(jamb,.093,5.813,'d3cdbf','stone')
    add_walls(w,[(jamb,.092,5.812)])
    for j in range(7):
        h=.171+j*.758
        f.box(x2-.114,h,3.098,1.207,.019,.036,'99978e','metal',1)
        f.box(x2+.491,h,1.53,.03,.02,3.132,'969591','metal',1)
    f.box(x2-.114,.229,1.54,1.228,.237,3.173,'a19e93','stone')
    f.box(x2-.115,5.887,1.545,1.237,.163,3.226,'ccc7b9','stone')
    f.box(71.656,1.54,.278,2.958,2.89,.49,'696667','slate')
    f.box(71.632,1.594,.551,1.281,2.654,.117,'79746e','metal')
    f.box(71.641,1.541,.625,1.049,2.348,.047,'64625d','screen')
    f.box(72.109,1.492,.683,.058,.498,.073,'bec3c0','metal',1)


def loading(f):
    # Sunken service face towards the street with a stepped side entrance.
    f.band(1.87,.046,3.79,.197,'8e8882','stone')
    f.box(8.136,4.4,1.936,12.14,.286,4.222,'c9c3bb','stone')
    for j in range(5):
        x=2.286+j*2.901
        f.box(x,2.244,3.441,.532,4.407,.582,'b5afa4','stone')
        if j<4:f.box(x+1.453,1.801,.218,2.48,3.293,.216,'797772','screen')
    f.door(29.242,.086,.355,2.89)
    f.box(31.264,3.22,1.146,5.711,.21,2.595,'787873','metal')
    for x in (16.81,18.24,19.67):
        f.box(x,2.287,.319,.894,.974,.521,'bab8ad','hvac')
        f.box(x,2.341,.586,.769,.712,.086,'3b4750','screen')


def roof(w,f,pt,rect,t):
    from .model import shade
    # The low, flat roof of the foyer is exposed to weather. It ends
    # beneath the lip of the white U, leaving an open service area.
    front=rect(-1.667,18.551,-1.985,40.928)
    w.slab(front,FRONT-.724,FRONT-.082,'efeeea','frame')
    w.slab(front.buffer(-.219,join_style=2),FRONT-.101,FRONT,'998f85','roof')
    w.rim(front,FRONT-.182,FRONT+.143,.287,'e5e5e3','frame')
    roof=rect(START,76.318,-3.067,38.761)
    inner=rect(18.163,54.316,2.717,35.721)
    w.slab(roof,VEIL-.054,FRONT-.283,'aeafa7','stone')
    w.slab(roof.difference(inner),FRONT-.319,t-.097,'e5e5e1','frame')
    w.slab(roof.intersection(inner),FRONT-.319,FRONT-.096,'998f87','roof')
    w.rim(roof.difference(inner),t-.131,t+.004,.219,'edf0ea','frame')
    # Individual standing seams on the bright outer roof.
    for k in range(94):
        y=-2.94+k*.446
        start=54.079 if 2.722<y<35.718 else START
        if y>38.709:break
        w.box(pt((76.212+start)*.5,y),t-.081,76.212-start,.024,.051,'c7cccc',f.a,'metal',1)
    # The central opening reads as two shallow rings of blue glazing
    # and a solid white drum. Its dark top has a warm mineral finish.
    c=pt(13.923,18.874)
    for r,b,h,col,finish in [
        (10.183,-.21,.237,'d6dad8','frame'),(9.973,.236,.295,'6c8a91','metal'),
        (9.131,.291,.536,'aeb5af','stone'),(8.978,.524,.683,'eaebe7','frame'),
        (8.458,.67,.699,'698486','metal'),(7.624,.69,1.436,'eeece7','frame'),
        (7.268,1.429,1.451,'958c7e','roof')]:
        drum(w,c,r,FRONT+b,FRONT+h,col,finish)
    for r,h in ((9.982,.326),(8.448,.732),(7.494,1.482)):
        w.rim(Point(c).buffer(r,quad_segs=32),FRONT+h-.036,FRONT+h,.073,'d8dad6','frame')
    for j in range(56):
        a=j*TAU/56
        for r,h in ((9.066,.304),(7.627,.719)):
            w.bar((*shift(c,a,r),FRONT+h),(*shift(c,a,r+.823),FRONT+h),.024,.033,'becacb','metal',1)
    # Supply and return ducts between four short banks of blue and
    # grey plant, plus the red pipe routing visible from the square.
    for s in (-1,1):
        for x in (34.719,46.722):
            y=18.943+10.889*s
            for j,col in enumerate(('38819f','a2acae','d1cfcb')):
                q=pt(x,y+s*(j-1)*2.286)
                w.box(q,FRONT+.773,3.495,2.114,1.706,col,f.a,'hvac')
                w.box(q,FRONT+1.638,3.433,2.066,.126,shade(col,1.169),f.a,'metal')
                w.box(shift(q,f.a,1.768),FRONT+.756,.092,1.795,1.128,'647070',f.a,'screen')
                w.pole(q,FRONT+1.674,FRONT+1.744,.69,'585e60','metal')
        w.box(pt(40.891,18.949+6.826*s),FRONT+.687,26.471,.346,.369,'dadcd9',f.a,'metal')
    for j in range(9):
        q=pt(25.216,4.354+j*3.541)
        w.box(q,FRONT+.497,2.851,3.186,1.114,'bfbfb7',f.a,'hvac')
        w.pole(q,FRONT+1.063,FRONT+1.169,1.039,'545956','metal')
    for s in (0,.337,.639):
        for u,v in (((27.48+s,4.58),(27.48+s,34.391)),((27.48+s,29.34+s),(48.212,29.34+s)),
                    ((27.48+s,33.894),(19.452,33.894+s))):
            w.bar((*pt(*u),FRONT+1.423),(*pt(*v),FRONT+1.423),.249,.279,'ac6050','metal')
    # Short light link to the administration block on the inward side.
    w.slab(rect(15.83,26.585,35.813,41.413),FRONT-.174,FRONT+.024,'59717b','metal')
    for j in range(7):
        w.box(pt(16.31+1.631*j,38.69),FRONT+.059,.072,5.487,.087,'788991',f.a,'metal')
