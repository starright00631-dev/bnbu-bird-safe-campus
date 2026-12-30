"""Low-contrast paving joints clipped to a terrace, including all openings.

The squares and parallel bands share a setting-out line on each court.
Only the regular joint lines are close detail, so wider views retain the
shape and colour of the paved landings without showing a dark wire grid.
"""
from math import ceil, floor, cos, sin, hypot
from shapely.geometry import LineString
import shapely
from .model import shift


def joints(w,g,z,origin,a,xstep=.61,ystep=.61,col='948f86',*,width=.013,lod=1):
    if g.is_empty:return
    x,y,X,Y=g.bounds
    c,s=cos(a),sin(a)
    limits=[((u-origin[0])*c+(v-origin[1])*s,(v-origin[1])*c-(u-origin[0])*s)
            for u in (x,X) for v in (y,Y)]
    u,v=zip(*limits)
    lines=[]
    for i,j,k,inc in [(u,v,False,xstep),(v,u,True,ystep)]:
        for n in range(floor(min(i)/inc),ceil(max(i)/inc)+1):
            dis=n*inc
            p,q=min(j)-.117,max(j)+.117
            lines.append(LineString([shift(origin,a,t,dis) if k else shift(origin,a,dis,t) for t in (p,q)]))
    for cut in shapely.intersection(lines,g):
        for segment in shapely.get_parts(cut):
            if segment.length<.04 or segment.geom_type!='LineString':continue
            p,q=segment.coords[0],segment.coords[-1]
            # Flush grout, with no vertical sides. Extruding each joint
            # leaves a dark grid at walking height in grazing light.
            x,y=q[0]-p[0],q[1]-p[1]
            d=width*.5/max(.01,hypot(x,y))
            edge=lambda p,s:(p[0]-s*y*d,p[1]+s*x*d,z+.001)
            w.face([edge(p,-1),edge(q,-1),edge(q,1),edge(p,1)],col,'paving',lod)


def flags(w,g,z,origin,a,pitch=.602,across=None,*,palette=None,seed=1,joint=.008,dated=False):
    """Set out stone slabs from one origin on the landing and the flights.

    Clip just the outside course to the contour. A flush backing shows
    through between stones, avoiding hundreds of narrow raised kerbs.
    The optional palette receives the course and column numbers.
    """
    from random import Random
    import numpy as np
    from .model import parts,shade
    from shapely.affinity import affine_transform
    if g.is_empty:return
    across=across or pitch
    x,y=origin
    c,s=cos(a),sin(a)
    # Positive offsets face out from an Elevation, i.e. to its right.
    local=affine_transform(g,[c,s,s,-c,-x*c-y*s,-x*s+y*c])
    # A rotation may leave touching outlines separated by less than
    # floating-point precision along a curved pool or stair cut.
    if not local.is_valid:local=local.buffer(0)
    xmin,ymin,xmax,ymax=local.bounds
    i,j=np.meshgrid(np.arange(floor(xmin/pitch),ceil(xmax/pitch)),np.arange(floor(ymin/across),ceil(ymax/across)))
    i=i.ravel();j=j.ravel()
    b=joint*.5
    boxes=shapely.box(i*pitch+b,j*across+b,(i+1)*pitch-b,(j+1)*across-b)
    shapely.prepare(local)
    inside=shapely.contains(local,boxes)
    border=shapely.intersects(local,boxes)&~inside
    boxes[border]=shapely.intersection(boxes[border],local)
    rng=Random(seed)
    groups={}
    for n in np.where(inside|border)[0]:
        k,t=int(i[n]),int(j[n])
        tone=palette(k,t) if palette else 'c7c7c2'
        factor=rng.choice((.963,.978,.99,1.,1.011,1.024,1.036))
        if dated and rng.random()<.081:
            factor*=rng.uniform(.84,.96)
        col=shade(tone,factor)
        if inside[n]:
            l,r=k*pitch+b,(k+1)*pitch-b
            near,far=t*across+b,(t+1)*across-b
            groups.setdefault(col,[]).extend(((l,far),(r,far),(r,near),(r,near),(l,near),(l,far)))
        else:
            for poly in parts(boxes[n]):
                if poly.area<.0004:continue
                # The change of basis reverses winding.
                tris=shapely.orient_polygons(shapely.constrained_delaunay_triangles(poly),exterior_cw=True)
                xy=shapely.get_coordinates(tris)
                groups.setdefault(col,[]).extend(xy.reshape((-1,4,2))[:,:3].reshape((-1,2)))
    for col,vs in groups.items():
        u,v=np.asarray(vs).T
        w.face(np.column_stack((x+u*c+v*s,y+u*s-v*c,np.full_like(u,z))),col,'surface')
