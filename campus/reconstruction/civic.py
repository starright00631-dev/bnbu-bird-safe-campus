"""Facades on the arrival axis, based on the gate and assembly plaza views.

The facing blocks differ in their soffits, upper walls and street levels.
Dimensions, joints, individual doors and service faces are inferred.
"""
from .facade import WHITE, TRIM, METAL

ALU='bec4c5'
SOFFIT='945035'
CONCRETE='d9d6cc'

def panels(f,b,t,depth,color,pitch,offset=0,width=None,finish='frame'):
    # Recessed vertical joints are visible on the white roof edge in the
    # south entrance photo. Some panels span two plates.
    width=f.l if width is None else width
    n=max(1,round(width/pitch))
    for j in range(n):
        x=offset+(j+.5)*width/n
        f.box(x,(b+t)*.5,depth,width/n-.025,t-b,.11,color,finish)
        f.box(x+width/n*.5,(b+t)*.5,depth-.052,.027,t-b,.096,'767a78','metal',1)

def offices(f,t,front):
    """The gate corner has fifteen bays on the street and six on its return."""
    from .court_wings import fins,portion
    end=24.081 if front else f.l
    g=portion(f,0,end)
    fins(g,4.179,t-.754,5,15 if front else 6)
    for z in (4.029,t-.378):
        g.band(z,.801,.273,1.97,'ebe5dc','frame')
    if not front:return
    ribbons(portion(f,end,f.l),t)


def ribbons(f,t):
    """Five courses of narrow punched lights through a deep ochre reveal."""
    # The street elevation in Campus View has alternating aluminium brows.
    # The third is on the short strip, whereas the fourth folds near its middle.
    r=f.l
    f.band(t/2,.134,t,.328,'554e42','stone')
    brass='d0b17c'
    f.band(2.214,.41,4.448,.578,brass,'brick')
    for i in range(5):
        z=5.286+i*3.356
        low=z-.714
        high=z+.714
        top=t if i==4 else z+3.356-.714
        f.band((high+top)*.5,.419,top-high,.597,brass,'brick')
        for a,b in ((0,.073),(.701,.749),(.936,1)):
            f.box(r*(a+b)*.5,z,.417,r*(b-a),1.434,.596,brass,'brick')
        for start,end,n in ((.073,.701,38),(.749,.936,11)):
            left=r*start
            width=r*(end-start)
            pitch=width/n
            x=left+width/2
            f.box(x,z,.234,width,1.426,.286,'283740','metal')
            for j in range(n):
                center=left+pitch*(j+.5)
                f.glass(center,z,.431,pitch,1.339,1,'2c4851',.061)
                if (j+i)%4 in (0,1):
                    f.box(center,z+.294,.508,pitch,.056,.084,'3e4544','metal',1)
                if (13*j+7*i)%19==3:
                    # A top-hung light projects a few centimetres over the sill.
                    for s in (-1,1):
                        u=center+s*(pitch-.087)/2
                        f.w.bar((*f.at(u,.533),z+.286),(*f.at(u,.734),z-.59),.039,.051,'5d615a','metal',1)
                    f.box(center,z-.59,.744,pitch-.041,.064,.072,'c3c3b2','metal',1)
            f.box(x,low,.578,width,.107,.491,'9d8865','metal')
            f.box(x,high,.539,width,.055,.377,'6f634b','metal')
            for u in (left+.036,left+width-.036):
                f.box(u,z,.544,.076,1.439,.337,'bba176','brick')
        edges=(
            ((.348,.701,.701),),
            ((.073,.348,.19),),
            ((.749,.936,.936),),
            ((.073,.701,.35),),
            ((.439,.701,.439),)
        )[i]
        for a,b,post in edges:
            f.box(r*(a+b)*.5,z+.768,.997,r*(b-a)+.187,.173,.938,WHITE,'frame')
            f.box(r*post,z+.012,.997,.178,1.622,.938,WHITE,'frame')
    f.band(4.505,.416,.209,.608,brass,'brick')
    f.band(t-.037,.412,.147,.801,'d8c19c','stone')
    service_entries(f)


def service_entries(f):
    # In the oblique view the wide opening has a two-leaf door, with a
    # smaller leaf to its right. A green roof shades the loading apron.
    for x,l,depth in ((6.208,1.084,.584),(15.287,3.183,1.483),(21.837,1.258,1.259)):
        f.box(x,1.349,.758,l+.186,2.548,.227,'47413a','metal')
        n=2 if l>1.75 else 1
        for j in range(n):
            u=x-l*.5+l*(j+.5)/n
            f.box(u,1.341,.892,l/n-.037,2.366,.083,'6f6251','metal')
            f.box(u,2.057,.946,l/n-.363,.403,.055,'3c4d49','glass')
            f.box(u+(.41 if j==0 else -.41)*(l/n-.27),1.266,.986,.029,.474,.094,'bcb8aa','metal',1)
        if depth>1:
            f.box(x,2.746,.699+depth*.5,l+.657,.118,depth,'898474','metal')
            f.box(x,2.86,.686+depth*.5,l+.691,.104,depth,'534f43','metal')
            for s in (-1,1):
                f.box(x+s*(l*.5+.218),2.887,.838+depth*.5,.076,.073,depth,'e8e1d0','frame')
        f.box(x,.154,1.1,l+.499,.111,1.284,'b8b4aa','stone')
    for x in (2.16,28.46,29.414):
        f.box(x,3.208,.736,.813,.979,.174,'c2ab88','stone')
        f.box(x,3.209,.84,.694,.857,.049,'ede4cf','metal')
        for j in range(7):
            f.box(x,2.926+j*.082,.883,.617,.022,.056,'c4b99f','metal',1)
    for x in (5.511,9.759):
        f.box(x,3.349,.941,.411,.298,.482,'d6d1bf','frame')
        f.box(x,3.183,1.052,.366,.079,.204,'f4ebca','lamp')
    f.box(37.894,3.269,2.091,10.414,.229,3.334,'53665a','metal')
    f.box(37.894,3.331,3.674,10.553,.248,.188,'405448','metal')
    for j in range(13):
        f.box(32.923+.829*j,3.414,2.096,.069,.053,3.28,'718170','metal',1)
    f.box(37.912,1.691,.812,8.459,3.016,.35,'4c4842','metal')
    for j in range(36):
        f.box(37.912,.221+.081*j,1.006,8.289,.056,.041,'88867a','metal',1)
    for x in (32.894,42.95):
        f.box(x,1.644,3.481,.131,3.106,.129,'46574d','metal')
    f.glass(f.l-8.123,2.066,.779,6.337,3.884,6,'21373e',.085,True)
    f.door(f.l-8.123,.152,.967,3.766)
