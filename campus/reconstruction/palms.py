"""Feather palms on the island and along the approaches.

Model a leaf as a bending rachis bearing two ranks of drooping leaflets.
The oldest leaves hang below the crown and the spear is almost vertical.
Rotation, lean and proportions vary independently of the tree placement.
"""
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin
from random import Random

import numpy as np
import shapely

from .botany import GOLDEN, UP, radial
from .model import shift, shade


def quad(mesh,a,b,c,d):
    mesh.extend((a,b,c,c,d,a))


def blade(mesh,p,direction,side,length,width,age):
    """Anchor one folded, tapering leaflet directly on the rachis."""
    v=direction*length
    arc=UP*length*(.359+.37*age)
    mid=p+.53*v-.23*arc
    end=p+v-arc
    ribbon=width*side
    ridge=mid+UP*width*.41
    for s in (-1,1):
        edge=mid+ribbon*s*.72
        quad(mesh,p+ribbon*s*.55,p,ridge,edge)
        mesh.extend((edge,ridge,end))


@lru_cache(None)
def crown():
    layers={'palm':[],'pinne':[],'palm_skirt':[]}
    for j in range(22):
        rng=Random(1129+j)
        age=(j+.17)/22
        angle=GOLDEN*j+rng.uniform(-.132,.134)
        out=radial(angle)
        side=radial(angle+pi/2)
        curl=rng.uniform(-.122,.122)
        length=(.337+.264*sin(pi*age)**.66)*rng.uniform(.926,1.099)
        start=1.52-1.476*age
        turn=.43+1.59*age
        layer=layers['palm_skirt' if j>=19 else 'palm']

        def spine(t):
            # Integrate the tangent of a circular arc, then add lateral
            # sweep. The older fronds bend through the horizontal plane.
            rise=(cos(start-turn*t)-cos(start))/turn
            run=(sin(start)-sin(start-turn*t))/turn
            return length*(out*run+UP*rise+side*curl*t*t)

        previous=spine(0)
        for i in range(1,15):
            t=i/14
            p=spine(t)
            width=side*(.0072-.0061*t)
            quad(layer,previous-width,previous+width,p+width,p-width)
            previous=p
        # Each alternate leaflet persists at distance. The fine leaves
        # interleave without a second overlapping copy of the whole frond.
        count=19+int(6*sin(pi*age))
        for i in range(count):
            for s in (-1,1):
                t=.083+.897*(i+.31+s*.167+rng.uniform(-.08,.08))/count
                p=spine(t)
                sweep=out*cos(start-turn*t)+UP*sin(start-turn*t)
                r=(.028+.073*sin(pi*t)**.61)*(1.-.214*age)*rng.uniform(.83,1.132)
                tangent=side*s*.825+sweep*rng.uniform(.462,.923)+UP*rng.uniform(-.16,.24)
                blade(layer if i%2==0 else layers['pinne'],p,tangent,sweep,r,
                      rng.uniform(.0066,.0113),age)
    return {k:np.asarray(v) for k,v in layers.items()}


def palm(w,p,h,base,a,width,depth,bark,leaf):
    """Tapered, ring-scarred trunk. The crown grows from its actual tip."""
    rng=Random(round(p[0]*271+p[1]*189))
    island=shapely.contains_xy(w.islands,*p)
    z=h*.794
    angle=a+1.315
    drift=rng.uniform(.018,.067)*h
    if p in ((311,-84),(317,-87)):
        # The pair nearest the water lean apart in the bridge view.
        drift=.167*h
        angle=3.42 if p[0]==311 else .126
    radius=min(.187,max(.092,.0128*h))

    def centre(t):
        return shift(p,angle,drift*t*(1.774-.774*t))

    def segment(t0,t1,r,col,lod=0):
        mid=(t0+t1)*.5
        run=drift*(t1-t0)*(1.774-1.548*mid)
        rise=z*(t1-t0)
        w.item('round',centre(mid),base+z*mid,2*r,2*r,hypot(run,rise)+.009,col,
               angle,'bark',lod,-atan2(run,rise))

    rings=max(17,round(z/.302))
    collar=round(1.18/z*rings) if island else 0
    segment(-.138/z,.094,radius*1.15,'d9d8c9' if collar else bark)
    for i in range(rings):
        t=i/rings
        r=radius*(1.086-.316*t+.139*t**9+.101*(1-t)**13)
        colour='d8d8ca' if i<collar else '78824b' if t>.88 else bark
        segment(t,(i+1)/rings,r,shade(colour,rng.uniform(.955,1.071)))
        if i and t<.914:
            segment(t-.011/z,t+.012/z,r*1.051,'bebcae' if i<collar else '675948',1)
    top=centre(1.)
    for form,col,lod in [('palm',leaf,0),('pinne',shade(leaf,1.203),2),
                         ('palm_skirt',rng.choice(('83803a','6a7434','858044')),1)]:
        w.item(form,top,base+z,width,depth,h*.564,col,a,'palm',lod)
