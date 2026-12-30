"""South gate court. Dimensions estimated from the front view in the BNBU gallery."""
import math
import random

from shapely.geometry import Point, Polygon, LineString
from .model import shift, shade, TAU, sin, cos
from .facade import WHITE, METAL
from .trees import shrub, tree


def entrance(w, p):
    w.use('Gate')
    a=-.75
    rng=random.Random(1981)
    def at(x,y):
        return shift(p,a,x,y)
    def rect(left,right,start,end):
        return Polygon([at(x,y) for x,y in ((left,start),(right,start),(right,end),(left,end))])
    def block(x,y,z,l,d,h,c,m='stone',lod=0):
        w.box(at(x,y),z,l,d,h,c,a,m,lod)
    from .avenue import avenue
    avenue(w,p,a)
    from .name_stone import masonry,basin
    masonry(w,p,a)
    basin(w,p,a)
    # Glazed lodge with green roof and low palms, just visible above the letters.
    block(0,5.73,1.413,5.39,5.49,2.568,'477983','glass')
    block(0,5.73,2.664,6.061,5.912,.168,'c9cbc2','stone')
    block(0,5.794,2.753,7.31,6.893,.216,WHITE)
    block(0,5.794,2.886,7.01,6.61,.073,'a9af43','turf')
    for k in range(-3,4):
        block(k*.869,2.969,1.409,.049,.094,2.431,'4d6b72','frame')
    for y in (2.971,8.482):
        block(0,y,2.376,5.28,.107,.054,'455a61','metal')
        block(0,y,1.296,1.984,.118,2.086,'4b7584','glass')
        for x in (-.956,0,.956):block(x,y,1.284,.053,.143,2.061,'455860','metal')
    for x in (-2.689,2.689):
        for k in range(5):
            block(x,3.187+1.282*k,1.48,.15,.084,2.498,'465f63','metal')
    for i in range(9):
        for j in range(6):
            shrub(w,at(-3.078+i*.762,3.062+j*1.045),.102,2.867,'98a432',width=1.28,lod=1)
    from .boulevard import median
    median(w,p,a)
    for s in (-1,1):
        block(s*2.81,5.91,1.42,.189,.543,2.524,WHITE)
        for k in range(3):
            pt=at((3.3+.46*k)*s,1.37+1.32*k)
            for i in range(4):
                d=i*2.4
                q=shift(pt,d,.376)
                z=rng.uniform(2.178,2.73)
                w.bar((*pt,.11),(*q,z),.075,.079,'847441','bark')
                for form,lod in (('palm',0),('pinne',2)):
                    w.item(form,q,z,2.512,2.436,2.697,rng.choice(('aabe48','88a72a','6d8d2b','8dad3a')),d,'palm',lod)
        # Vehicle barriers are behind the lodge in the comparison view.
        for y in (10.78,26.21):
            block(5.31*s,y,.773,.53,.51,1.29,'dbdace')
            block(6.37*s,y,1.196,2.25,.073,.106,WHITE)
            for k in range(4):
                block((5.59+.49*k)*s,y,1.194,.25,.083,.119,'cb4942')

    # Street-side view of the entrance. The crossing and yellow rails are
    # visible from Jin Tong Road. Retractable gates leave openings at the
    # two pedestrian lanes. Their positions vary during the day.
    w.exclusion.append(rect(-26,29,-25,2.3))
    yellow='e9b742'
    steel='c4c3b9'
    from .circulation import add_walls
    from .square import surface
    avenue=rect(-11.426,11.27,-21.134,-8.721)
    through=rect(6.11,68.7,-15.643,-8.934)
    asphalt=avenue.union(through)
    w.slab(asphalt,.12,.189,'77797b','asphalt')
    w.slab(rect(8.971,26.763,-9.283,-3.881),.143,.257,'a77766','paving')
    for x,X in [(5.117,12.69),(21.948,66.68)]:
        block((x+X)/2,-9.61,.166,X-x,.613,.119,'cbcac3','stone')
        block((x+X)/2,-10.01,.202,X-x,.119,.018,'eee6d4','mark')
    surface(w,asphalt,.19)
    for x in (-5.81,-5.601,5.96,6.16):
        block(x,-15.04,.207,.103,11.32,.018,'efcb67','mark')
    for k in range(7):
        block(18.521,-10.436-k*.803,.216,4.782,.39,.027,'e4e1d9','mark')
    for k in range(7):
        block(8.184+k*.746,-12.386,.212,.384,5.313,.021,'ebe8df','mark')
    for x in (10.15,11.562,13.219,14.963,16.789,18.571,20.396,22.235):
        q=at(x,-8.901)
        w.pole(q,.153,.708,.152,'a3a29c','stone')
        for h in (.301,.542):w.pole(q,h,h+.046,.165,'d6d6cb','metal',1)
        add_walls(w,[(Point(q).buffer(.204),.189,.711)])
    # Rounded pedestrian barriers are modeled with two short return bends.
    for x in (6.217,8.445,10.628,12.791,14.969,22.129,24.315):
        for s in (-1,1):
            q=at(x+1.073*s,-15.17)
            w.pole(q,.26,1.12,.031,yellow,'metal')
            block(x+1.073*s,-15.17,.273,.12,.687,.093,yellow,'metal')
            w.bar((*q,1.114),(*at(x+.966*s,-15.17),1.224),.061,.061,yellow,'metal')
        for h in (.344,1.224):block(x,-15.17,h,2.04,.061,.061,yellow,'metal')
        for k in range(-6,7):
            w.pole(at(x+.154*k,-15.17),.34,1.217,.017,yellow,'metal',1)
    for x in (17.44,19.71):
        block(x,-14.886,.246,.372,.372,.066,'364b55','metal')
        for k in range(8):
            w.pole(at(x,-14.886),.27+.099*k,.377+.099*k,.163-.0177*k,
                   ('1a5599','e6ede4','1d559f','e9eeee','255198','d74634','d74b33','d94627')[k],'surface')
    # Rolling gate units have silver alternating frames on dark wheeled
    # feet. They are shown partially open, leaving space for pedestrians.
    for left,n in [(9.075,8),(10.549,12),(18.069,10),(23.83,11),(-17.339,13),(-10.911,8)]:
        gap=.181 if n<=9 else .497
        y=-3.669 if left>9 else -2.119
        top=2.307 if left>9 else 1.734
        for j in range(n+1):
            x=left+j*gap
            if j==n or j%2==0:
                w.pole(at(x,y),.158,top,.03,'b2aea4','metal')
                w.pole(at(x,y),.177,.314,.098,'323437','metal')
                block(x,y,.417,.407,.442,.434,'383735','surface')
                block(x,y,.702,.197,.277,.226,'444343','surface')
            if j==n:continue
            if n<=9:
                for s in (-1,1):
                    w.bar((*at(x,y+s*.034),.436),(*at(x+gap,y+s*.034),top),.052,.04,steel,'metal')
                    w.bar((*at(x+gap,y+s*.034),.436),(*at(x,y+s*.034),top),.052,.04,steel,'metal')
            else:
                for off in (0,.168):
                    u=x+off
                    w.bar((*at(u,y),top if j%2 else .58),(*at(u+gap,y),.58 if j%2 else top),
                          .045,.045,steel,'metal')
        for z in (.748,top):
            block(left+n*gap/2,y,z,n*gap,.085,.061,'a4a6a4','metal')
        if n<=9:
            block(left,y,1.047,.38,.531,1.759,'919498','metal')
            block(left,y-.276,1.47,.333,.065,.449,'343a3d','screen')
        add_walls(w,[(rect(left-.16,left+n*gap+.086,y-.188,y+.192),.144,top)])
    for left,end in ((9.918,11.52),(17.32,22.461)):
        for h in (.299,.945):
            block((left+end)/2,-4.632,h,end-left,.087,.081,'e2bb32','metal')
        for x in [left,end]:
            block(x,-4.632,.691,.074,.079,.802,'e7bc31','metal')
            for s in (-1,1):
                w.bar((*at(x,-4.631),.633),(*at(x+s*.244,-4.634),.212),.07,.067,'3f3d35','metal')
    for x in (10.513,-11.361):
        w.pole(at(x,-3.914),.14,2.244,.034,'929c99','metal')
        block(x,-3.923,2.037,.896,.094,.398,'195da7','surface')
        w.sign(at(x,-3.987),2.101,a,'南 2 门',.548,.171,'eef4f7')
        w.sign(at(x,-3.987),1.923,a,'South Gate 2',.636,.079,'eef4f7')
    x=20.873
    for y,c,title in [(-5.113,'177452','金   同   路'),(-5.074,'2364a1','Jintong Road')]:
        h=2.467 if c=='177452' else 2.009
        block(x,y,h,1.573,.046,.427,c,'surface')
        w.sign(at(x,y-.047),h,a,title,1.213,.228 if h>2.1 else .145,'f5f3ec')
    w.pole(at(x,-5.07),.174,2.69,.04,'c3beb1','metal')
    # Green pedestrian signs, tall diagonal streetlight and shrub strip
    # beyond the university hall's front corner.
    x=23.718
    w.pole(at(x,-4.62),.169,7.26,.074,'9da2a2','metal')
    w.bar((*at(x,-4.62),7.233),(*at(x,-5.71),7.631),.092,.108,'aeb0ac','metal')
    block(x,-5.79,7.648,.563,1.14,.122,'5e666c','metal')
    block(x,-5.79,7.574,.446,1.03,.064,'fcf6da','lamp')
    for y in (-5.13,-7.68):
        block(27.79,y,.318,6.34,2.51,.24,'adab9e')
        for k in range(85):
            q=at(27.79+rng.uniform(-3,3),y+rng.uniform(-1.148,1.14))
            shrub(w,q,rng.uniform(.62,.99),.355,rng.choice(('51813e','567434','718f3b','b5362f')),width=1.056,lod=0)
