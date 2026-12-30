"""University Avenue, viewed from the square and from the south gate.

The wide end of the tapered median faces the flag court. The older 360°
view shows the zigzag walk behind the lodge. Its overall shape, division
into separate beds and alternating colours can still be seen in the new
gate view. Dimensions and the shallow cross-falls are estimates.
"""
from random import Random
import shapely
from shapely.geometry import Point,LineString,Polygon
from .model import parts,shift,shade
from .grounds import grade
from .circulation import add_walls
from .square import shape,pad,at,uv,surface,AXIS
from .trees import shrub

# Metres in the local axes of the open stage. The terraces are planted
# in parallel bands within each wedge, not separate horizontal steps.
WINE='492934'
LEMON='adbe32'
LEAF='59792c'
DEEP='355824'
MOSS='738735'
SAGE='8a994e'
BEDS=(
    # outline, direction of rows, proportions, palette, ground fall
    ([(15.22,33.64),(13.12,54.17),(-3.65,43.12)],.588,(.39,.63,1),(WINE,DEEP,MOSS),-.024),
    ([(-15.06,32.98),(-10.389,33.12),(-10.211,40.87),(10.26,55.83),
       (10.14,58.88),(-10.44,68.67)],-.614,(.631,.697,.881,1),(LEAF,DEEP,LEMON,SAGE),.023),
    ([(12.67,62.81),(-6.58,71.20),(10.998,80.33)],.51,(.45,.716,1),(WINE,DEEP,LEAF),-.021),
    ([(-10.69,73.74),(7.16,83.479),(-7.228,94.151)],-.554,
       (.097,.449,.72,1),(LEAF,LEMON,DEEP,SAGE),.031),
    ([(10.01,85.753),(-4.29,97.412),(-2.86,116.381),(5.19,112.55),(6.92,114.64)],
       .613,(.322,.486,.838,1),(LEAF,DEEP,LEMON,DEEP),-.041),
    ([(6.28,114.491),(4.084,112.718),(-2.723,116.451),(-2.704,120.34),(5.262,120.34)],
       .402,(.551,1),(MOSS,SAGE),.028)
)


def bank(w,border,slope,breaks,palette,fall,rng):
    # Set the grade as a function of lateral distance, including all
    # planting, so the different coloured strips stay on one face.
    def local(p):
        x,y=uv(p)
        return x,y-slope*x
    verts=[local(p)for p in border.exterior.coords]
    lo,hi,front,end=min(x for x,d in verts),max(x for x,d in verts),min(d for x,d in verts),max(d for x,d in verts)
    def height(x,y):return .234+fall*(uv((x,y))[0]-(lo if fall>0 else hi))
    grade(w,border,height,.14,'bbbab0','surface',True)
    region=border.buffer(-.064,join_style=2)
    last=front-.03
    for t,col in zip(breaks,palette):
        stop=front+(end-front)*t
        strip=shape((lo-1,last+(lo-1)*slope),(hi+1,last+(hi+1)*slope),
                    (hi+1,stop+(hi+1)*slope),(lo-1,stop+(lo-1)*slope))
        sector=region.intersection(strip)
        last=stop
        grade(w,sector,lambda x,y:height(x,y)+.204,.217,col,'turf')
        for patch in parts(sector):
            x,y,X,Y=patch.bounds
            for j in range(round(patch.area*2.57)):
                for trial in range(10):
                    q=rng.uniform(x,X),rng.uniform(y,Y)
                    if not patch.contains(Point(q)):continue
                    z=height(*q)
                    shrub(w,q,rng.uniform(.183,.321),z+.071,col,width=.967,lod=1)
                    if j%6==0 and col!=WINE:
                        flower=rng.choice(('ece6d9','c0c8ea','e2a8ce','f1e2ec'))
                        for k in range(4):
                            pt=shift(q,k*1.62,.124)
                            w.item('blossoms',pt,z+rng.uniform(.291,.371),.146,.127,.102,flower,k*.51,'leaves',2)
                    break
    add_walls(w,[(border,.13,.894)])


def median(w,p,a):
    plot=shape((-15.061,33.027),(14.926,33.018),(6.77,120.49),(-3.64,120.491))
    plot=plot.buffer(-1.72,join_style=2).buffer(1.72,quad_segs=8)
    w.exclusion.append(plot)
    w.slab(plot,.106,.216,'dbd7ca','stone')
    walk=plot.buffer(-.199)
    w.slab(walk,.21,.229,'c57e63','paving')
    surface(w,plot,.23)
    path=LineString([at(*q) for q in ((13.07,33.83),(-6.443,42.307),(11.441,55.214),
        (11.257,60.02),(-8.143,70.318),(9.33,81.65),(-5.636,96.74),(-3.64,119.56))])
    inner=path.buffer(.756,cap_style=2,join_style=2).intersection(walk)
    w.slab(inner,.226,.245,'a2a09c','paving')
    w.slab(inner.buffer(-.126,join_style=2),.242,.251,'acaaa7','surface')
    # The white apron is a fan, bounded by the first diagonal on one
    # side and the ground-level road at the other. Three shallow risers.
    apron=shape((-10.28,33.016),(11.624,33.006),(-7.501,41.524),(-10.28,41.027))
    for j in range(3):
        slab=apron.intersection(pad(-15.,15.,33.016+j*.484,42.257))
        level=.293+j*.094
        w.slab(slab,.224,level,'dfdcd7','stone')
        w.slab(slab.buffer(-.048),level,level+.014,'eeebe1','paving')
        surface(w,slab,level+.014)
    rng=Random(1765)
    for outline,slope,breaks,colors,fall in BEDS:
        bed=shape(*outline).intersection(walk).difference(path.buffer(.539)).buffer(-.112).buffer(.103,quad_segs=3)
        if bed.area>1:bank(w,bed,slope,breaks,colors,fall,rng)
    def local(x,y):return shift(p,a,x,y)
    lodge=Polygon([local(x,y) for x,y in ((-2.711,2.341),(2.711,2.341),(2.711,8.711),(-2.711,8.711))])
    add_walls(w,[(lodge,.173,3.07)])
