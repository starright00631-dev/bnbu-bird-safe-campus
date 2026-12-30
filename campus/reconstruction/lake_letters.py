"""The coloured freestanding dates shown in the lake photographs.

The gallery records 2005 and 2026. These describe the installation in the
reference, so the last numeral must not be computed from the system clock.
"""
from math import pi,cos,sin,atan2,dist,tau
from random import Random
from shapely.geometry import Point,Polygon,box,LineString
from shapely.affinity import scale
import shapely
from .plaza import relief
from .model import shift
from .trees import shrub
from .circulation import add_walls
from .quayside import LOW,corner


def loop(x,z,w,h):
    return scale(Point(x,z).buffer(1,quad_segs=15),w,h)


def curve(a,b,c,d):
    return [tuple(x*(1-t)**3+3*y*t*(1-t)**2+3*z*t*t*(1-t)+r*t**3
                  for x,y,z,r in zip(a,b,c,d)) for t in (i/18 for i in range(19))]


def numerals():
    zero=loop(0,.716,.541,.716).difference(loop(0,.716,.196,.572))
    two=Polygon([*curve((-.478,.138),(-.521,.635),(.109,.682),(.111,1.096)),
                 *curve((.111,1.096),(.128,1.391),(-.258,1.382),(-.263,1.185)),
                 *curve((-.263,1.185),(-.053,1.177),(-.016,.837),(-.299,.809)),
                 *curve((-.299,.809),(-.7,.818),(-.553,1.453),(-.023,1.437)),
                 *curve((-.023,1.437),(.659,1.474),(.589,.793),(.167,.639)),
                 *curve((.167,.639),(-.123,.485),(-.239,.489),(-.273,.316)),
                 *curve((-.273,.316),(-.049,.442),(.297,.071),(.359,.403)),
                 (.481,.403),*curve((.481,.403),(.501,-.292),(-.311,.147),(-.388,.002)),(-.476,.001)]).buffer(0)
    five=Polygon([(-.416,.677),(-.378,1.418),*curve((-.378,1.418),(-.047,1.301),(.26,1.47),(.417,1.431)),
                  *curve((.417,1.431),(.352,1.091),(.102,1.02),(-.236,1.159)),(-.247,.817),
                  *curve((-.247,.817),(.12,1.066),(.54,.829),(.512,.452)),
                  *curve((.512,.452),(.49,-.237),(-.507,-.093),(-.515,.311)),
                  *curve((-.515,.311),(-.508,.639),(-.052,.659),(-.144,.326)),
                  (-.245,.266),*curve((-.245,.266),(-.23,.122),(.112,-.041),(.112,.478)),
                  *curve((.112,.478),(.112,.911),(-.182,.757),(-.29,.628))]).buffer(0)
    six=Polygon([*curve((.479,1.121),(.483,1.552),(-.548,1.703),(-.536,.662)),
                 *curve((-.536,.662),(-.52,-.249),(.55,-.163),(.53,.461)),
                 *curve((.53,.461),(.506,.86),(.147,1.012),(-.119,.761)),
                 *curve((-.119,.761),(-.176,1.296),(.144,1.434),(.212,1.225)),
                 *curve((.212,1.225),(-.051,.876),(.468,.756),(.479,1.121))
                 ]).buffer(0).difference(loop(.005,.432,.164,.289))
    return {'0':zero,'2':two,'5':five,'6':six}


def saucer(w,p,a,z):
    rng=Random(7034)
    w.pole(p,z,z+.058,.177,'525045','stone')
    for i in range(8):
        w.pole(p,z+.054+i*.041,z+.101+i*.041,.193+.139*sin((i+1)*.18),'746956','stone')
    w.pole(p,z+.345,z+.403,.346,'999283','stone')
    w.pole(p,z+.403,z+.412,.317,'423327','surface')
    for j in range(14):
        t=tau*j/14
        q=shift(p,t,rng.uniform(.276,.538))
        top=z+rng.uniform(.692,1.175)
        w.bar((*p,z+.408),(*q,top),.013,.018,'694a39','bark',1)
        shrub(w,q,.216,top-.061,'657a3b','bush',.331,1)
        if j%2==0:shrub(w,q,.179,top+.023,'cb628f','bush',.255,1)


def dates(w):
    glyph=numerals()
    colors=(('c85698','139bab'),('19a39e','ad61b1'),('0798a8','984d9d'),('e87c43','8651ba'),
            ('9554c0','215891'),('f39344','9e55ac'),('268ed3','fa9346'),('d66445','894db4'))
    for k,((s,t),(S,T)) in enumerate((((14.809,-13.488),(9.237,-15.892)),((5.691,-14.921),(.119,-14.014)))):
        p,q=corner(s,t),corner(S,T)
        a=atan2(q[1]-p[1],q[0]-p[0])
        for j in range(4):
            m=j+4*k
            r=shift(p,a,dist(p,q)*j/3)
            col,side=colors[m]
            w.box(r,LOW+.269,1.366,.606,.533,'292831',a,'metal')
            w.box(r,LOW+.521,1.381,.627,.059,'3d3e43',a,'metal')
            relief(w,r,a,LOW+.544,glyph['20052026'[m]],.427,col,'surface',side=side)
            wall=Polygon([shift(r,a,x,y)for x,y in [(-.69,-.316),(.69,-.316),(.69,.316),(-.69,.316)]])
            add_walls(w,[(wall,LOW,LOW+1.987)])
    for s,t in ((10.63,-17.661),(2.512,-16.763),(-2.582,-14.503)):
        saucer(w,corner(s,t),0,LOW)
