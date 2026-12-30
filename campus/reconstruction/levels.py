"""Shared horizontal and sloping floors.

A grade is a plane in the campus east/north coordinates. Its coefficients
are exported to the walker alongside the *same* outline used to make the
surface, including holes for lower paths and stairwells.
"""
from math import atan2, ceil, dist
from shapely.geometry import LineString, Polygon, box
from .model import parts,shift
from .square import surface
from .land import outline
from .circulation import add_walls
from .grounds import grade


def plane(start,end,b,t):
    dx,dy=end[0]-start[0],end[1]-start[1]
    m=(t-b)/(dx*dx+dy*dy)
    return (dx*m,dy*m,b-m*(start[0]*dx+start[1]*dy))


def strip(p,q,width):
    return LineString((p,q)).buffer(width/2,cap_style=2)


def ramp(w,g,coefficients,col='beb8a9',mat='paving',*,depth=.213,offset=0,walk=True,solid=True):
    a,b,c=coefficients
    if g.is_empty:return
    grade(w,g,lambda x,y:a*x+b*y+c+offset,depth,col,mat,solid)
    if walk:
        for p in parts(g):
            if p.area<.002:continue
            holes=[[[round(x,3),round(y,3)] for x,y in r.coords] for r in p.interiors]
            row=[outline(p),a,b,c]
            if holes:row.append(holes)
            w.access.setdefault('inclines',[]).append(row)
        w.exclusion.append(g)


def plinth(w,p,z,material='c4bfb4',*,low=.056,upper=False):
    if p.is_empty:return
    if z-low>.28:
        w.slab(p,low,z-.162,'ada79b','stone')
    w.slab(p,max(low,z-.165),z,material,'paving')
    surface(w,p,z,upper)
    w.exclusion.append(p)


def slope_rail(w,p,q,b,t,glass=False,solid=False,metal='8a8e8b',h=1.064):
    """Follow one edge in 3-D. Uprights remain plumb on a sloping deck."""
    a=atan2(q[1]-p[1],q[0]-p[0])
    length=dist(p,q)
    if length<.1:return
    n=ceil(length/1.586)
    for z in ((h,.112) if glass else (h,.692,.338,.127)):
        w.bar((*p,b+z),(*q,t+z),.065,.067 if z==h else .036,metal,'metal')
    if glass:
        def glass_end(u):
            return (*shift(p,a,u),b+(t-b)*u/length+.554)
        for i in range(n):
            w.bar(glass_end(i*length/n+.02),glass_end((i+1)*length/n-.02),
                  .046,.892,'66888e','balustrade')
    for i in range(n+1):
        z=b+i*(t-b)/n
        u=shift(p,a,length*i/n)
        w.pole(u,z-.037,z+h,.026,metal,'metal')
        w.pole(u,z-.018,z+.059,.058,'797875','metal',1)
    if solid:
        add_walls(w,[(strip(p,q,.086),min(b,t),max(b,t)+h)])


class Profile:
    """Piecewise linear in eastings, for roads running mostly east-west."""
    def __init__(self,knots):
        self.sections=[]
        for (x,z),(X,Z) in zip(knots,knots[1:]):
            if X<=x:raise ValueError("Profile stations must increase")
            m=(Z-z)/(X-x)
            self.sections.append((x,X,(m,0.,z-m*x)))

    def z(self,x):
        for a,b,(m,_,c) in self.sections:
            if a-.0001<=x<=b+.0001:return m*x+c
        raise ValueError(f"Outside profile at {x}")

    def cuts(self,g):
        if g.is_empty:return
        x,y,X,Y=g.bounds
        for left,right,abc in self.sections:
            if left>=X or right<=x:continue
            p=g.intersection(box(left,y-1,right,Y+1))
            if not p.is_empty:yield p,abc

    def cover(self,w,g,*args,**options):
        for part,c in self.cuts(g):
            ramp(w,part,c,*args,**options)
