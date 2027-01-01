"""Upright orange flowers in the foreground of the Alumni Hub photograph.

Model the canna-like habit, not a botanical identification. Each shoot has
two ranks of leaves around a common stalk. All colours share its transform.
Three repeatable shoots give a clump irregular tips and different leaf ages.
"""
from functools import lru_cache
from math import cos, pi, sin, tau
from random import Random

import numpy as np

from .botany import UP, radial, petal, stalk
from .model import shade, shift


def strip(surface,left,right):
    for a,b,c,d in zip(left,right,right[1:],left[1:]):
        surface.extend((a,b,c,c,d,a))


def blade(lamina,ribs,root,azimuth,reach,lift,width,twist):
    """An arching midrib and two folded half blades with swept parallel veins."""
    u=radial(azimuth)
    v=radial(azimuth+pi/2)
    axis=u*reach+UP*lift
    face=UP*reach-u*lift
    face/=np.linalg.norm(face)

    def point(t,s):
        breadth=width*(.006+sin(pi*t)**.83)*(1.14-.37*t)
        # The youngest leaves stay rolled near the stem. Mature tips
        # arch away and turn to one side under their own weight.
        centre=root+axis*t+UP*(reach*.71*t*(1.-t))+v*(twist*t*t*.051)
        folded=abs(s)*.24+s*twist*(t-.16)+.135*abs(s)*sin(pi*t)
        return centre+breadth*(v*s+face*folded)

    stations=(0.,.136,.295,.49,.71,.887,1.)
    mid=[point(t,0) for t in stations]
    strip(lamina,[point(t,-1) for t in stations],mid)
    strip(lamina,mid,[point(t,1) for t in stations])
    # One raised rib and thin, paler veins on each side. Sample the same
    # longitudinal stations as the blade so the lines cannot drift away.
    for s,d in ((0,.038),(-.4,.018),(.4,.018),(-.73,.013),(.73,.013)):
        def vein(sign):
            return [point(t,s+sign*d)+face*.0017 for t in stations]
        strip(ribs,vein(-1),vein(1))


def flowers(parts,rng,stem):
    """Irregular open orange petals, yellow lips and folded upright buds."""
    for j in range(4):
        a=j*2.38+rng.uniform(-.22,.22)
        u,v=radial(a),radial(a+pi*.5)
        p=stem(.791+.032*j)
        q=p+u*(.026 if j<3 else .012)+UP*.036
        stalk(parts['spike'],p,q,.006)
        if j==3:
            for k in (-1,1):
                petal(parts['bloom'],q,UP*.055+u*.018,v*.01,u*k*.023)
            continue
        for k in range(5):
            phi=tau*k/5+.41
            out=cos(phi)*v+sin(phi)*UP
            vector=u*rng.uniform(.023,.043)+out*.041+UP*(.022+.016*j)
            side=(UP*cos(phi)-v*sin(phi))*rng.uniform(.011,.021)
            petal(parts['bloom' if k!=3 else 'lip'],q,vector,side,u*.062)
        petal(parts['lip'],q,u*.061+UP*.005,v*.008,UP*.019)


@lru_cache(None)
def shoot(index):
    rng=Random(1421+index)
    parts={name:[] for name in ('blade','rib','stem','spike','bloom','lip')}
    lean=radial(rng.uniform(0,tau))*.042
    def stem(z):
        return (z-.5)*UP+lean*z*z
    # Use two ribbons at right angles so the stalk stays visible edge-on.
    for lo,hi in ((-.023,.31),(.31,.54),(.54,.782),(.782,.937)):
        layer=parts['stem' if lo<.54 else 'spike']
        for a in (0.,pi*.5):
            u=radial(a)*(.015 if lo<.54 else .006)
            strip(layer,[stem(lo)-u,stem(hi)-u*.85],[stem(lo)+u,stem(hi)+u*.85])
    for j in range(8):
        t=j/7
        az=pi*j+.38*j+rng.uniform(-.41,.41)
        blade(parts['blade'],parts['rib'],stem(.055+.06*j),az,
              (.275-.146*t)*rng.uniform(.78,1.096),(.238+.136*t)*rng.uniform(.83,1.09),
              rng.uniform(.067,.097)*(1.-.196*t),rng.uniform(-.634,.579))
    flowers(parts,rng,stem)
    return {k:np.asarray(v) for k,v in parts.items()}


def template(form):
    _,layer,index=form.split('_')
    return shoot(int(index))[layer]


def canna_bed(w,p,a,length,depth,soil):
    rng=Random(4428)
    w.use('Hub_flowers')
    rows,cols=3,16
    for j in range(rows):
        for i in range(cols):
            x=(i-(cols-1)/2+.37*(j%2)+rng.uniform(-.117,.117))*(length-.53)/cols
            y=(j-1+rng.uniform(-.18,.18))*(depth-.66)*.426
            q=shift(p,a,x,y)
            variant=rng.randrange(3)
            angle=a+rng.uniform(0,tau)
            # A few taller spikes break the skyline in the reference.
            blooming=(i,j) in {(0,2),(2,0),(5,1),(8,1),(11,0),(12,2),(13,1),(15,2)}
            h=rng.uniform(1.238,1.513) if blooming else rng.uniform(.866,1.328)
            diameter=rng.uniform(1.036,1.418)
            green=rng.choice(('467028','4d7826','467321','60852b','527a20','6d902b'))
            def put(layer,col,lod=0):
                w.item(f'canna_{layer}_{variant}',q,soil+h*.5,diameter,diameter*.933,h,
                       col,angle,'foliage',lod)
            put('stem','637920')
            put('blade',green)
            put('rib',shade('aec449',rng.uniform(.86,1.204)),2)
            if blooming:
                put('spike','82933a')
                put('bloom',rng.choice(('f47e18','e75816','ff8d10')))
                put('lip','ffce36')
