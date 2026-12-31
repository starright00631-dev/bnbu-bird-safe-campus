"""Instanced plant parts, oriented Z up and sized by the planting plan.

These are growth habits seen in campus photographs. The names describe
shapes, not a species survey. Do not seed these forms from the district
generator: changing a leaf must never move the next tree or bench.
"""
from functools import lru_cache
from math import cos, sin, tau, sqrt
from random import Random

import numpy as np

UP = np.array([0., 0., 1.])
GOLDEN = 2.399963229728653


def radial(angle):
    return np.array([cos(angle), sin(angle), 0.])


def stem(surface, thorny):
    """Flared root collar, bent axis and taper. Both ends meet branch wood."""
    rings = []
    for z, r, shift in [(-.5, .85, 0.), (-.406, .544, 0.), (-.19, .47, -.07),
                        (.187, .42, .064), (.50, .37, 0.)]:
        ring = []
        for j in range(9):
            a = j*tau/9
            rib = (.88 if z < -.45 else .976) if j % 2 else 1.
            ring.append(radial(a)*r*rib + [shift, -.37*shift, z])
        if rings:
            below = rings[-1]
            for j in range(9):
                surface.extend([below[j-1], below[j], ring[j], ring[j], ring[j-1], below[j-1]])
        rings.append(ring)
    # The lowest ring is buried. Cap only the fork to prevent a hollow tube.
    for j in range(9):
        surface.extend([rings[-1][j-1], rings[-1][j], .5*UP])
    if thorny:
        rng = Random(128)
        for j in range(112):
            a, z = j*GOLDEN, rng.uniform(-.36, .451)
            offset = np.interp(z, [-.406, -.19, .187, .50], [0., -.07, .064, 0.])
            r = np.interp(z, [-.406, -.19, .187, .50], [.544, .47, .42, .37])
            v = radial(a)
            c = v*(r-.039) + [offset, -.37*offset, z]
            size = rng.uniform(.051, .101)
            side = radial(a+tau/4)*size
            tip = c + v*size*1.67 + UP*.004
            for u, w in [(side, UP*size*.143), (UP*size*.143, -side),
                         (-side, -UP*size*.143), (-UP*size*.143, side)]:
                surface.extend([c+u, c+w, tip])


def petal(surface, p, axis, side, normal):
    """Fold across a midrib, then cup the free end of each petal."""
    centre = p + .57*axis+.07*normal
    ring = [p]
    for f,w in [(.49,-.82),(.78,-.96),(.961,-.646),(1.,-.21),
                (.979,.33),(.873,.87),(.622,.934),(.27,.381)]:
        ring.append(p+f*axis+w*side+(.14*f*f+.133*w*w)*normal)
    for a,b in zip(ring,ring[1:]+ring[:1]):
        surface.extend([centre, a, b])


def stalk(surface, p, q, width):
    d = q-p
    v = np.cross(d,UP if abs(d[2])<.75*np.linalg.norm(d) else [1,0,0])
    w = v*width/max(1e-7,np.linalg.norm(v))
    surface.extend([p-w,p+w,q+w*.41,q+w*.41,q-w*.41,p-w])


def blade(surface, root, vector, wide):
    # A drooping blade with a ridge, widening and tapering along its length.
    left,mid,right = root,root,root
    for t,span in [(.312,.81),(.615,1.),(.87,.519),(1.,.044)]:
        center = root+t*vector+UP*(.254*t*(1.-t))
        tip = center+UP*span*.014
        lo,hi = center-wide*span,center+wide*span
        surface.extend([mid,tip,lo,mid,hi,tip])
        if t>.32:
            surface.extend([left,mid,lo,right,hi,mid])
        left,mid,right = lo,tip,hi


def flowers(surface, style):
    """Short sprays of open corollas. The smaller bedding heads use fewer faces."""
    rng = Random(88 + len(style))
    dense = style == 'petals'
    for i in range(5 if dense else 7):
        angle = GOLDEN*i
        d = sqrt(i/7)*.41
        up = rng.uniform(.46, 1.15)
        n = radial(angle)*cos(up) + UP*sin(up)
        v = radial(angle + tau/4)
        u = np.cross(v, n)
        root = d*radial(angle) + UP*(.192 - d*.68 + rng.uniform(-.17,.17))
        length = rng.uniform(.113, .192) if dense else rng.uniform(.09, .155)
        if not dense:
            stalk(surface, -.133*UP, root, .008)
        count = 5 if style != 'daisy' else 8
        for k in range(count):
            a = tau*k/count + angle + rng.uniform(-.089, .089)
            axis = (u*cos(a) + v*sin(a) + n*rng.uniform(.14,.38))*length
            side = (v*cos(a) - u*sin(a))*length*(.37 if count == 5 else .236)
            if dense:
                m = root + .68*axis
                surface.extend([root, m-side, m+side, m-side, root+axis+n*.026, m+side])
            else:
                petal(surface, root, axis, side, n*length)
        if not dense:
            # A few longer stamens break the symmetry of orchid and floss flowers.
            for k in (-1, 0, 1):
                surface.extend([root-v*.006, root+v*.006, root+n*length*.85+u*length*.27+v*k*.037])


def sprays(surface, style):
    """Leaf sprays for the exposed flowering trees, viewable from both sides."""
    rng = Random(791)
    for i in range(8):
        a = i*GOLDEN
        side = radial(a+tau/4)
        axis = radial(a)
        q = axis*rng.uniform(.01,.26) + UP*rng.uniform(-.204,.238)
        stalk(surface, np.zeros(3), q, .009)
        if style == 'palmate':
            # Five narrow leaflets radiating from a common petiole.
            for k in (-2,-1,0,1,2):
                b = a+.515*k
                v = radial(b)*rng.uniform(.152,.298)
                v[2] = rng.uniform(-.28,-.07)
                e = radial(b+tau/4)*.027
                blade(surface, q, v, e)
        else:
            # Paired lobes with a cleft on the end opposite the stalk.
            t = axis*rng.uniform(.163,.283)+UP*rng.uniform(-.2,.18)
            for sign in (-1, 1):
                v = sign*side
                ring = [q, q+t*.13+v*.104, q+t*.58+v*.128, q+t*.94+v*.085,
                        q+t+v*.049, q+t*.687]
                mid = q+t*.51+v*.049+UP*.033
                for b,c in zip(ring, ring[1:]+ring[:1]):
                    surface.extend([b,c,mid])


def blades(surface, style):
    """Sample interlocking roots, with a common breeze and tips bent by gravity."""
    rng = Random(331+len(style))
    bunch = style == 'tuft'
    for i in range(20 if bunch else 16 if style=='sward' else 27):
        a = GOLDEN*i + rng.random()*.48
        u, v = radial(a), radial(a+tau/4)
        radius = rng.uniform(.02,.104) if bunch else .439*sqrt(rng.random())
        root = u*radius-UP*.53
        h = rng.uniform(.56,1.06)
        width = v*rng.uniform(.018,.039)
        reach = rng.uniform(.16,.46) if bunch else rng.uniform(.06,.226)
        bend = u*reach + [.062,.023,0.]
        center = root + UP*h*.658 + bend*.253
        tip = root + bend + UP*(h - .78*reach**2)
        if style=='sward':
            surface.extend([root-width*.66, root+width*.66, tip])
            continue
        surface.extend([root-width*.59, root+width*.59, center+width,
                        center+width, center-width, root-width*.59,
                        center-width, center+width, tip])


def shrub_leaves(surface, style):
    """Paired leaves, rolled slightly along the midrib, on diverging shoots.

    The upright herbs form narrow borders at the water. The broader
    leaves break the outline of clipped shrubs above their shaded core.
    """
    herb = style == 'herb'
    rng = Random(137 if herb else 409)
    count = 9 if herb else 7
    for i in range(count):
        a = i*GOLDEN
        out = radial(a)
        off = sqrt(i/count)
        if herb:
            p = out*(.32*off) - .518*UP
            q = out*(.395*off) + UP*rng.uniform(.199,.399)
        else:
            p = out*(.267*off) - .115*UP
            q = out*(.462*off) + UP*(.426-.271*off**2+rng.uniform(-.049,.069))
        stalk(surface,p,q,.009)
        for j in range(3):
            base = p + (q-p)*(.37+.297*j)
            angle = a + j*1.57 + rng.uniform(-.31,.34)
            across = radial(angle+tau/4)
            for sign in (-1,1):
                length = rng.uniform(.143,.229) if herb else rng.uniform(.071,.13)
                stem = sign*radial(angle)*length
                height = length*(rng.uniform(.37,1.38) if herb else rng.uniform(-.36,.58))
                mid = base+stem*.53+UP*(height*.63+.026)
                tip = base+stem+UP*height
                side = across*length*(.103 if herb else .312)
                left,right = mid-side,mid+side
                ridge = mid+UP*(.009 if herb else .012)
                surface.extend([base,ridge,left, base,right,ridge,
                                left,ridge,tip, ridge,right,tip])


def shrub_sprouts(surface):
    """Fine real leaf textures on shoots rising out of clipped shrubs."""
    rng = Random(539)
    for i in range(23):
        a = GOLDEN*i
        r = .361*sqrt(i/23)
        u, v = radial(a), radial(a+tau/4)
        p = u*r + UP*(.142 - 1.21*r*r + rng.uniform(-.058,.035))
        tip = p + u*rng.uniform(.068,.187) + UP*rng.uniform(.155,.332)
        width = (v+u*rng.uniform(-.61,.61))*rng.uniform(.088,.176)
        surface.extend([p-width, p+width, tip+width, tip+width, tip-width, p-width])


@lru_cache(None)
def template(style):
    surface = []
    if style in ('stem','prickles'):
        stem(surface, style=='prickles')
    elif style == 'twig':
        # X points along the branch. Slight overlap at both collars
        # keeps the tapered segments joined even at oblique forks.
        for j in range(6):
            a,b = tau*j/6, tau*(j+1)/6
            p = np.array([-.519,cos(a)*.5,sin(a)*.5])
            q = np.array([-.519,cos(b)*.5,sin(b)*.5])
            r = np.array([.522,cos(b)*.31,sin(b)*.31])
            t = np.array([.522,cos(a)*.31,sin(a)*.31])
            surface.extend([p,q,r,r,t,p,t,r,[.522,0.,0.]])
    elif style in ('petals','floret','daisy'):
        flowers(surface, style)
    elif style in ('palmate','bilobed'):
        sprays(surface, style)
    elif style in ('grass','tuft','sward'):
        blades(surface, style)
    elif style in ('hedge','herb'):
        shrub_leaves(surface, style)
    elif style == 'flush':
        shrub_sprouts(surface)
    else:
        raise KeyError(style)
    return np.asarray(surface)
