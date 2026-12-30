"""Exterior landings and the raised pedestrian route east of T1.

OSM distinguishes the upper walk, short bridge, descending stair and lower
path. Levels and widths are model estimates. Drawing a single flat surface
for all four leaves the bridge hanging over the lower walk.
"""
from math import atan2,dist
from shapely.geometry import LineString,Point
from .model import shift,parts
from .land import rail,outline
from .facade import WHITE

def landing(w,p,q,width,z,kind='paving'):
    axis=atan2(q[1]-p[1],q[0]-p[0])
    length=dist(p,q)
    start=shift(p,axis,-.28)
    pad=LineString((start,q)).buffer(width/2,cap_style=2)
    w.slab(pad,z-.394,z,'c5bfb2',kind)
    w.access.setdefault('high',[]).append([outline(pad),z])
    w.exclusion.append(pad.buffer(.55))
    w.box(shift(p,axis,length*.5),z-.378,length+.56,width+.08,.165,WHITE,axis,'frame')

def library_links(w,top):
    from .square import SQUARE
    # The T4-side stair and T5 walk share the same entrance landing.
    landing(w,(198.4,-40.461),(193.46,-46.479),5.271,SQUARE)
    from .approach import library_approach
    library_approach(w,top)
