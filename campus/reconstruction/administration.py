"""Split profile of the administration building over the glazed theatre foyer.

The assembly uses street distance x from the gate and depth d into the
building. The photo looking back over the hall shows the lower roof over
the round terrace. Continue the steel lattice only over the high roof.
"""
from math import atan2,cos,dist,pi,sin
from random import Random

from shapely.geometry import Polygon,Point
from .circulation import add_walls
from .model import shift,shade
from .facade import Elevation,WHITE
from .civic import offices

START=(167.887,-281.852)
AZ=.83933
PLATE=15.936
SILL=6.519


def xy(x,d):
    return shift(START,AZ,x,d)


def patch(x,X,y,Y):
    return Polygon([xy(x,y),xy(X,y),xy(X,Y),xy(x,Y)])


def wall(w,x,y,length,rot=0):
    return Elevation(w,xy(x,y),AZ+rot,length,clip=False)


def pool_windows(f,count):
    """Two bright upper courses, with a narrow tan panel in alternating bays."""
    pitch=f.l/count
    for i in range(count):
        x=(i+.5)*pitch
        cream=i%3!=1
        for j in range(2):
            z=SILL+.024+j*4.521
            g=pitch*(.376 if cream else .06)
            f.box(x,z+2.234,.027,pitch-.013,4.504,.426,'454c4f','metal')
            f.glass(x+g*.5,z+2.204,.284,pitch-g-.083,4.182,2 if not cream else 1,'34525a',.058)
            for h in (.869,2.801):
                f.box(x+g*.5,z+h,.381,pitch-g-.087,.077,.085,'2d444b','metal')
            if cream:
                u=x-(pitch-g)*.5
                f.box(u,z+2.197,.411,g,4.211,.345,'c9a182','surface')
                for k in range(1,4):
                    f.box(u,z+.134+k*1.034,.594,g,.023,.046,'96826d','metal',1)
            if (i+j)%2:
                for k in range(10):
                    sx=x+g*.5+(pitch-g)*(.047+k*.099-.5)
                    f.box(sx,z+.527,.463,.018,.641,.023,'697075','metal',1)
    for i in range(count+1):
        f.box(pitch*i,10.982,.551,.146,9.102,.948,'edece6','frame')
    for z in (SILL,11.013,15.493):
        f.band(z,.496,.47,1.421,'e3e3db','frame')
        f.band(z-.224,1.12,.042,.134,'a8a59e','metal')


def back_wall(f,t):
    """Hall-side pale brick ribbons interrupted by the service core."""
    f.band(t*.5,.03,t,.379,'d3bc8e','brick')
    for j in range(5):
        z=5.816+j*(t-4.387)/5
        for x,X in ((.126,12.053),(12.633,24.171),(28.714,40.04),(43.538,53.286)):
            f.glass((x+X)/2,z,.284,X-x,1.572,round((X-x)/1.411),'375568',.061)
            f.box((x+X)/2,z-.781,.376,X-x,.069,.242,'888372','metal')
        f.glass(26.714,z+.009,.29,1.86,1.83,2,'374e54',.071)
        if j in (2,3,4):
            f.box(45.465,z+.83,.632,14.579,.211,.934,'efede6','frame')
    f.band(t-.041,.134,.196,.562,'bfb7a2','metal')
    for x in (1.334,20.,34.227,44.719):
        f.box(x,2.173,.36,.271,4.347,.738,'cbb68e','brick')


def rooftop(w,p,t):
    rng=Random(457)
    w.slab(p,t-.081,t,'958e82','roof')
    w.rim(p,t-.062,t+.651,.212,'b7b8ae','stone')
    w.rim(p,t+.627,t+.69,.292,WHITE,'metal')
    def b(x,d,z,l,r,h,col,mat='frame',lod=0):
        w.box(xy(x,d),t+z,l,r,h,col,AZ,mat,lod)
    # Ladder frame with a short return over the rear office. The open
    # spaces remain distinguishable from the shallow mechanical wells.
    for y,end in ((1.037,83.574),(8.871,83.574),(18.391,62.872)):
        b(.5*(8.417+end),y,2.032,end-8.417,.363,.349,'d9d8cf')
        b(.5*(8.417+end),y,2.226,end-8.417,.431,.069,'989996','metal')
    for j in range(12):
        x=8.761+j*6.769
        Y=18.513 if j<9 else 8.982
        b(x,(Y+.918)*.5,2.034,.392,Y-.651,.373,'e1dfd7')
        for y in (1.038,8.87,18.406):
            if y>Y:continue
            b(x,y,.985,.414,.427,2.039,'d5d2c6')
            b(x,y,.114,.575,.577,.232,'797974','stone')
    for x,X,d,D in ((12.572,27.331,3.313,7.46),(29.431,37.171,9.932,15.581),
                     (47.329,54.064,4.115,16.029),(59.585,64.104,2.493,6.944),(70.06,77.183,3.214,6.371)):
        room=patch(x,X,d,D)
        w.rim(room,t,t+.843,.184,'d3d1c6','stone')
        w.slab(room.buffer(-.191),t,t+.03,'49494a','roof')
        for i in range(3):
            b(x+.437+i*.634,(d+D)/2,rng.uniform(.151,.534),.261,D-d,.171,'97785d','metal')
    for x,y,h in ((24.91,9.776,1.69),(31.75,5.622,1.608),(35.747,5.622,1.631),
                 (40.58,6.467,1.195),(55.389,4.138,1.319),(55.389,7.129,1.328)):
        b(x,y,h*.5,3.498,2.538,h,'c2c1b4','hvac')
        b(x,y-1.258,h*.529,3.197,.098,h*.732,'727a78','screen')
        for i in (-1,1):
            for j in (-1,1):
                q=xy(x+i*.868,y+j*.613)
                w.pole(q,t+h,t+h+.095,.491,'6a6d68','metal')
                w.pole(q,t+h+.087,t+h+.169,.145,'b7b7b3','metal')
    for k in range(2):
        b(50.287,8.962+k*.324,.246,62.312,.129,.146,'ac513d','metal',1)
        b(70.08+k*.313,6.296,.331,.128,5.86,.117,'aa573f','metal',1)


def administration(w,p,t):
    wing=p.intersection(patch(63.141,92.33,9.175,22.545))
    main=p.difference(wing)
    recess=patch(-.147,24.081,-.182,2.646).union(patch(-.186,2.978,-.17,10.41))
    base=main.difference(recess)
    w.slab(base,.061,3.916,'a48e68','stone')
    w.slab(main,3.914,t-.012,'cfb580','brick')
    w.slab(wing,.044,PLATE-.032,'ab9c88','stone')
    add_walls(w,[(base,.031,3.913),(main,3.914,t),(wing,.031,PLATE)])
    offices(wall(w,0,0,84.009),t,True)
    offices(wall(w,-.046,10.238,10.247,-pi/2),t,False)
    corner(w)
    service(w)
    street(w)
    end=wall(w,83.98,-.035,9.317,pi/2+.023)
    end.band(t/2,.118,t,.395,'d5bd89','brick')
    end.box(2.971,t*.5,.529,5.821,t,1.075,'9a9691','slate')
    end.box(6.034,t*.5,.447,.171,t,1.008,'69685f','metal')
    for i in range(2):
        w.pole(end.at(1.722+i*2.429,-1.272),t,t+1.41,.736,'a3baba','metal')
    side=wall(w,83.824,9.281,20.772,pi+.001)
    side.band(t*.5,.034,t,.213,'d1bb8e','brick')
    back_wall(wall(w,63.042,20.926,54.884,pi+.014),t)
    # Closing returns of the gate-side L.
    return_face=wall(w,8.431,20.037,9.804,-pi/2)
    inner_return=wall(w,8.442,10.231,8.511,pi)
    for g in (return_face,inner_return):
        g.band(t/2,.091,t,.249,'d5c29b','brick')
        for j in range(5):
            g.glass(g.l/2,5.91+(t-4.321)*j/5,.287,g.l-.993,2.677,5,'495962',.067,True)
    for f,n in [(wall(w,89.976,21.323,26.739,pi+.015),13),
                (wall(w,90.201,9.665,11.65,pi/2+.022),6)]:
        f.glass(f.l*.5,3.211,.154,f.l,6.207,n,'294652',.091,True)
        pool_windows(f,n)
    w.slab(wing,PLATE-.071,PLATE,'9a9289','roof')
    w.rim(wing,PLATE,PLATE+.352,.211,'a49f95','stone')
    w.rim(wing,PLATE+.347,PLATE+.415,.269,'dfdfd8','frame')
    rooftop(w,main,t)


def corner(w):
    """The glazed office grid overhangs a recessed wall on two sides."""
    soffit=patch(-1.773,24.118,-1.785,3.063).union(patch(-1.775,3.085,2.917,10.235))
    w.slab(soffit,3.838,4.008,'cdc6b6','frame')
    for x,d in [(.047,.19),(.047,8.627),(8.191,.186),(16.127,.186),(23.341,.184)]:
        pier=patch(x-.352,x+.352,d-.387,d+.387)
        w.slab(pier,.064,3.908,'d2c8b6','stone')
        w.rim(pier.buffer(.086,join_style=2),.133,.46,.099,'a29d94','metal')
        add_walls(w,[(pier,.066,3.91)])
    front=wall(w,2.969,2.646,21.142)
    front.band(2.023,.062,3.876,.167,'c4a977','brick')
    for j in range(5):
        x=2.263+4.178*j
        front.box(x,3.181,.183,2.972,.524,.114,'363532','metal')
        for i in range(9):
            front.box(x,2.964+i*.053,.262,2.943,.019,.061,'55504b','metal',1)
        if j in (1,4):
            front.box(x,1.412,.159,1.094,2.57,.118,'675549','metal')
            front.box(x,1.41,.239,.942,2.414,.054,'a9997c','metal')
            front.box(x+.387,1.112,.294,.043,.389,.068,'b3ad9c','metal',1)
    side=wall(w,2.96,10.223,7.593,-pi/2)
    side.glass(3.769,1.968,.137,7.356,3.567,6,'374041',.064,True)
    side.door(4.242,.114,.309,2.847)
    w.slab(patch(-2.047,3.062,-2.01,10.396),.082,.153,'c7bdae','paving')
    for x in (2.462,6.274,10.086,13.898,17.71,21.522):
        w.box(xy(x,.11),3.815,.594,.108,.055,'ffe4b4',AZ,'lamp',1)


def service(w):
    """Stair in the gap by University Hall, visible from across Jintong Road."""
    from .landmarks import stairs
    from .square import surface
    # The upper few steps and door threshold are hidden by the office
    # corner in the photograph. Run the landing to the hall's inner face.
    a=10.282
    b=1.473
    top=4.363
    low=.142
    center=22.473
    stairs(w,xy(a,center),xy(b,center),low,top,3.052,False,'aca599')
    deck=patch(-1.283,b+.018,20.826,24.367)
    w.slab(deck,.08,top-.072,'989286','stone')
    w.slab(deck,top-.087,top,'bdb7ad','paving')
    surface(w,deck,top,False)
    for d in (20.888,24.054):
        f=wall(w,b,d,a-b)
        f.brace(0,top+.039,a-b,low+.039,0,.209,.196,'d9d5c6')
        for k in range(27):
            x=(a-b)*(k+.5)/27
            z=low+(top-low)*(1-k/27)
            f.box(x,z*.5,0,(a-b)/27+.012,z,.179,'a4a199','stone')
        for h in (.998,.338):
            f.brace(0,top+h,a-b,low+h,0,.052,.048,'777569')
        for i in range(8):
            x=(a-b)*i/7
            z=low+(top-low)*(1-i/7)
            f.box(x,z+.482,0,.052,1.03,.063,'65675f','metal')
        if d<21:
            for x in (1.824,3.938,6.052):
                f.box(x,top-.653-.478*x,.128,.242,.129,.085,'e1ded1','lamp',1)
    f=wall(w,-1.28,24.34,2.734)
    f.box(1.323,top+1.354,.329,2.123,2.672,.652,'625c56','metal')
    f.box(1.326,top+1.343,.682,1.971,2.523,.101,'9a948a','metal')
    f.box(1.325,top+1.32,.736,.042,2.551,.026,'6f6a64','metal')
    f.box(1.33,top+2.738,.697,2.38,.126,1.348,'ddd7c9','stone')
    f.box(1.335,top+.412,3.512,2.821,.886,.179,'a8a397','stone')
    f.box(.058,top+.412,1.914,.211,.917,3.139,'a6a39b','stone')
    f.box(1.335,top+.864,3.512,2.812,.083,.254,'d5d2c7','frame')
    f.box(.058,top+.877,1.914,.255,.077,3.14,'d3d1c9','frame')


def street(w):
    from .trees import shrub
    rng=Random(53656)
    # Tapering, kerbed verge with a break for each leaf and a return
    # beside the passage leading up to the hall.
    for x,X,d,D in [(2.873,23.131,-4.947,-1.14),(24.03,29.151,-3.689,-1.017),
                    (31.76,37.369,-3.617,-1.016),(41.59,44.534,-3.497,-1.012),
                    (47.014,56.174,-3.494,-1.137),(67.682,71.336,-3.523,-1.012),
                    (3.997,7.985,11.04,19.881)]:
        p=patch(x,X,d,D).buffer(-.343).buffer(.343,quad_segs=4)
        w.slab(p,.097,.367,'a7a395','stone')
        w.slab(p.buffer(-.145),.363,.389,'645744','meadow')
        w.rim(p,.359,.432,.173,'d4cfc0','stone')
        count=max(2,round((X-x)/1.112))
        for j in range(count):
            u=x+.598+(X-x-1.22)*(j+.26)/count
            for v in (d+.811,D-.82):
                shrub(w,xy(u,v),rng.uniform(.812,1.553),.336,rng.choice(('3f5b2d','455b37','55672e')),width=1.27)
        if x<24:
            for i in range(round((X-x)/4.63)):
                q=xy(x+1.81+4.943*i,(d+D)/2)
                w.streetProps.append(('tree',q,.361,rng.uniform(5.73,8.711)))
    for x in (1.882,12.952,24.102,33.741,48.997,64.937,82.556):
        d=-7.27
        w.pole(xy(x,d),.144,4.854,.087,'b6b7b4','metal')
        w.bar((*xy(x,d),4.834),(*xy(x,d-.537),5.017),.079,.109,'bfc2b9','metal')
        w.box(xy(x,d-.793),4.996,.331,.694,.12,'c6c8c1',AZ,'metal')
        w.box(xy(x,d-.824),4.924,.247,.501,.065,'fff4d9',AZ,'lamp',1)
