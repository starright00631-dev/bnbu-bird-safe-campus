"""Shared tree forms, with finer branches in the glazing study areas.

Tree centres come from the district builders. The shape of each crown is
synthetic. A space-colonisation step grows branches towards clouds of buds.
A common skeleton drives wood, distant foliage and the close leaf sprays.
No field species identification or site measurements are implied.
"""
from functools import lru_cache
from math import cos, sin, tau, floor
import numpy as np
from .model import shade


def stand(x,y):
    if 290 < x < 382 and 45 < y < 153:
        return 'wood' if y>114 else 'court'
    if 178 < x < 237 and -62 < y < -16:
        return 'beds'
    if 90 < x < 188 and -118 < y < 1:
        return 'beds'
    if -21 < x < 44 and 13 < y < 88:
        return 'clock' if x<16 and y<57 else 'street'
    return None


def form_id(x,y,slim):
    """Keep the number of silhouettes per batch small enough for phones."""
    label=stand(x,y)
    seed=floor(x*31)^floor(y*43)
    if not label:
        # Outside the close study area use a smaller growth problem and
        # triangular wood. Rotations and anisotropic scale vary per tree.
        return 'spire_1' if slim else f'avenue_{seed%2}'
    typ='column' if slim else 'spreading' if label in ('clock','wood') else 'rounded'
    return f'{typ}_{seed%4}'


def unit(v):
    return v/max(1e-10,np.linalg.norm(v))


@lru_cache(None)
def grow(profile):
    typ,index=profile.rsplit('_',1)
    rng=np.random.default_rng(167+int(index)*239+len(typ)*71)
    # Each crown has its own lean, clumps, fine gaps and slightly asymmetric
    # envelope. Buds are sampled once, then removed once a node reaches them.
    lean=rng.uniform(-.13,.13,2)
    light=typ in ('avenue','spire')
    column=typ in ('column','spire')
    count=10 if light else 15
    clouds=[]
    for j in range(count):
        t=(j+.5)/count
        a=j*2.399963+rng.uniform(-.24,.24)
        radius=.35*(1.-.67*t**3) if column else .392*sin(.42+2.54*t)**.5
        z=-.233+.61*t if typ!='spreading' else -.175+.493*t
        p=np.array([radius*cos(a)+lean[0]*t,radius*sin(a)+lean[1]*t,z])
        clouds.append(p+rng.normal(size=(6 if light else 12,3))*[.074,.074,.065])
    buds=np.clip(np.vstack(clouds),[-.48,-.48,-.345],[.48,.48,.446])
    nodes=[np.array([.0,.0,-.485])]
    parents=[-1]
    for j in range(1,6):
        nodes.append(np.array([*(lean*j*.065),-.485+j*.091]))
        parents.append(j-1)
    for _ in range(12):
        if not len(buds) or len(nodes)>(58 if light else 155):break
        pts=np.array(nodes)
        delta=buds[:,None,:]-pts[None,:,:]
        ds=(delta*delta).sum(axis=2)
        nearest=ds.argmin(axis=1)
        remaining=ds.min(axis=1)>(.111 if light else .087)**2
        buds=buds[remaining]
        targets=nearest[remaining]
        for i in np.unique(targets):
            d=buds[targets==i]-pts[i]
            d/=np.linalg.norm(d,axis=1)[:,None]
            v=unit(d.mean(axis=0)+np.array([0.,0.,.126])+rng.normal(0,.059,3))
            tip=pts[i]+v*(rng.uniform(.098,.132) if light else rng.uniform(.069,.097))
            if np.min(np.linalg.norm(tip-pts,axis=1))<.039:continue
            nodes.append(tip)
            parents.append(int(i))
    descendants=np.ones(len(nodes))
    for i in range(len(nodes)-1,0,-1):
        descendants[parents[i]]+=descendants[i]
    return np.array(nodes),parents,descendants


def leaf_shoots(nodes,parent,size,rng,light):
    """Grow the newest leaves on a subset of real terminal shoots.

    In crown coordinates a twig is about a tenth of the crown diameter.
    Rotate successive leaves about the shoot, then let gravity bend their
    tips. The small raised midrib makes the two halves light separately.
    """
    terminal=np.flatnonzero((size==1)&(nodes[:,2]>-.31))
    # Spread the limited number of shoots across different sides of the
    # tree, instead of spending the budget on just its highest fork.
    remaining=terminal.tolist()
    chosen=[]
    for _ in range(min(len(remaining),9 if light else 34)):
        tips=nodes[remaining]
        if not chosen:
            pick=int(tips[:,2].argmax())
        else:
            near=tips[:,None,:]-nodes[chosen][None,:,:]
            pick=int((near*near).sum(axis=2).min(axis=1).argmax())
        chosen.append(remaining.pop(pick))
    up=np.array([0.,0.,1.])
    mesh=[]
    for i in chosen:
        root=nodes[i]
        axis=unit(unit(root-nodes[parent[i]])+.42*unit(root)+up*rng.uniform(.03,.44))
        u=unit(np.cross(axis,up if abs(axis[2])<.94 else [1,0,0]))
        v=np.cross(axis,u)
        twig=axis*rng.uniform(.115,.166) * (1.13 if light else 1.)
        end=root+twig
        # Two tapering strips meet at their centres, even in profile.
        for d in (u,v):
            w=d*.00112
            mesh.extend((root-w,root+w,end+w*.34,end+w*.34,end-w*.34,root-w))
        phase=rng.uniform(0.,tau)
        count=6 if light else 9
        for j in range(count):
            phase+=2.399963+rng.uniform(-.22,.22)
            t=.31+.69*j/(count-1)
            base=root+twig*t
            side=u*cos(phase)+v*sin(phase)
            direction=unit(side*(1.52-t)+axis*(.44+.41*t)+up*(.28*t-.12))
            normal=unit(up-direction*direction[2]+side*.23)
            width=unit(np.cross(normal,direction))
            normal=np.cross(direction,width)
            length=rng.uniform(.031,.052)*(1.19-.32*t)
            tip=base+length*(direction-.19*up)
            ridge=base+length*(.47*direction+.068*normal)
            middle=base+length*(.45*direction-.057*normal)
            h=width*(length*rng.uniform(.176,.25))
            left,right=middle-h,middle+h
            mesh.extend((base,left,ridge,ridge,left,tip,
                         tip,right,ridge,ridge,right,base))
    return np.asarray(mesh)


@lru_cache(None)
def template(form):
    family,part,profile=form.split('_',2)
    light=family=='grove'
    sides=3 if light else 5
    nodes,parent,size=grow(profile)
    rng=np.random.default_rng(511+int(profile[-1])*675)
    if part=='flush':return leaf_shoots(nodes,parent,size,rng,light)
    mesh=[]
    def card(a,b,c,d):
        mesh.extend([a,b,c,c,d,a])
    for i in range(1,len(nodes)):
        q=nodes[i]
        p=nodes[parent[i]]
        axis=unit(q-p)
        u=unit(np.cross(axis, [0,0,1] if abs(axis[2])<.95 else [1,0,0]))
        v=np.cross(axis,u)
        if part=='wood':
            # Cross sectional area increases with downstream branching.
            r=(.00394 if light else .00265)*size[i]**.42
            end=r*(.49 if size[i]==1 else .85)
            edges=[u*cos(j*tau/sides)+v*sin(j*tau/sides) for j in range(sides)]
            for a,b in zip(edges,edges[1:]+edges[:1]):
                card(p+a*r*1.15,p+b*r*1.15,q+b*end,q+a*end)
        elif size[i]<=2 and q[2]>-.341:
            # The small sprays continue directly from woody branch tips.
            # Larger clusters intersect at different inclinations so a
            # canopy still reads as foliage from above and below.
            for j in range((2 if part=='leaf' else 3) if not light else (3 if part=='leaf' else 4)):
                a=rng.uniform(.0,tau)
                right=u*cos(a)+v*sin(a)
                out=v*cos(a)-u*sin(a)
                if part=='leaf':
                    half=rng.uniform(.136,.222) if light else rng.uniform(.086,.153)
                    side=unit(axis+.3*out) if not j else unit(out+axis*(.78 if j==2 else -.49))
                    # Separate the tufts along and across a branch. Exact
                    # common centres make the joins read as intersecting fins.
                    center=q+axis*(.006 if not j else .036)+out*(.028 if j else -.011)
                    if j:half*=.83
                    if i%5==0:half*=1.172
                    card(center-half*right-half*side,center+half*right-half*side,
                         center+half*right+half*side,center-half*right+half*side)
                else:
                    end=q+unit(axis+out*1.13+[0,0,rng.uniform(-.63,.26)])*rng.uniform(.086,.152)
                    width=right*rng.uniform(.038,.068)
                    card(q-width,q+width,end+width,end-width)
    return np.asarray(mesh)


def crown(w,profile,p,base,z,width,depth,height,a,bark,leaf,*,max_radius=None):
    # Set the same rotation and scale on all layers. Branches visible
    # through the reflective pane then match the outline of the foliage.
    if profile.startswith('spreading'):
        width*=1.079
        depth*=1.093
    light=profile.startswith(('avenue_', 'spire_'))
    family='grove_' if light else 'tree_'
    if max_radius is not None:
        # On a bend every point of the centreline is at least this radius
        # plus the path width away. Include translucent leaves in the bound.
        span=max(np.hypot(v[:,0]*width,v[:,1]*depth).max()
                 for v in (template(family+part+'_'+profile)
                           for part in ('wood','leaf','tips','flush')))
        trim=min(1.,max_radius/max(.01,span))
        width*=trim
        depth*=trim
    if -22 < p[0] < 4 and 42 < p[1] < 58 and base < .1:
        # Lower-verge crowns meet the bridge at head height. Prune all
        # layers together, using the actual north/south outline after
        # rotation. Allow for the small bow in the rail, not a straight
        # chord between the two landings.
        side=1 if p[1]<49 else -1
        gap=46.44-p[1] if side==1 else p[1]-52.31
        if gap>0:
            span=max(np.max(side*(vertices[:,0]*width*sin(a)+vertices[:,1]*depth*cos(a)))
                     for vertices in (template(family+part+'_'+profile)
                                      for part in ('wood','leaf','tips','flush')))
            trim=min(1.,gap/max(.01,span))
            width*=trim
            depth*=trim
    for part,material,color,lod in [('wood','bark',bark,0),
                                  ('leaf','leaves',leaf,0),('tips','sprays',leaf,2),
                                  ('flush','foliage',shade(leaf,1.14),2)]:
        w.item(family+part+'_'+profile,p,base+z,width,depth,height,color,a,material,lod)
    return width
