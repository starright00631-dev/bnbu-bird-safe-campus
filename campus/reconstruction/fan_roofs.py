"""Split banks of solar modules on the classroom frame, from the 360 views.

The street and lake sides are different. The front beam is narrower over
the open end gallery. A lower service level receives the cabinets and pipes.
Widths and individual runs of services between them are approximate.
"""
from .lecture import FLOORS
from .lecture_fronts import axis,SPLIT
from .facade import WHITE
from .teaching_roofs import array,cabinet

# clear range along the axis, number of tables, projection across the roof
BANKS={
    'T4':[(.862,24.28,4,7.991),(43.682,49.922,1,9.311),(58.626,66.73,1,6.279)],
    'T5':[(.919,22.881,4,8.42),(36.382,44.502,1,9.224),(54.232,61.085,1,6.776),(64.819,74.072,2,6.702)],
    'T6':[(11.713,22.547,2,8.54),(36.682,44.095,1,9.116),(54.669,68.948,3,6.826)],
    'T7':[(2.278,23.463,4,8.121),(37.051,44.847,1,8.613),(54.772,73.661,3,6.964)],
}
WIDTH={'T4':12.173,'T5':13.285,'T6':14.331,'T7':13.424}


def plant(w,p,t):
    key=w.key
    f=axis(w,p)
    wide=WIDTH[key]
    end=SPLIT[key]
    level=FLOORS[-1]
    top=t+1.156
    mid=-.5*wide
    w.slab(p.buffer(-.128,join_style=2),level-.024,level+.051,'918978','roof')
    w.rim(p,level-.087,level+.474,.226,'ccc7b9','frame')
    w.rim(p.buffer(.006,join_style=2),level+.462,level+.535,.258,'b5b3ab','metal')
    # Pipes against the base of the screen, then an elevated cable tray.
    for d in (-1.147,-1.309,-wide+1.733,-wide+2.113):
        f.band(level+.264,d,.111,.117,'b7b4a7','metal',1)
    for d,color,width in ((-3.143,'924934',.793),(-3.853,'b1a999',.291),(-wide+1.446,'913b33',.416)):
        f.band(level+.569,d,.39,width,color,'metal')
        for j in range(1,round(f.l/3.27)):
            x=j*3.27
            f.box(x,level+.476,d,.14,.681,width+.049,'8c8d89','metal',1)
            f.box(x,level+.803,d,.08,.06,width+.116,'c3c2b5','metal',1)
    # Rear beam spans the full width. Leave visible openings over the
    # condenser deck. The narrow front parapet is set in from the wall.
    f.band(top-.137,-wide+.714,.283,1.446,'b7b1a1','roof')
    f.band(top-.187,-wide+.054,.376,.225,'d2d1c7','frame')
    f.band(top-.151,-1.96,.306,1.367,'a9a290','roof')
    f.band(top-.198,-1.238,.37,.164,'d7d7d1','frame')
    f.box((f.l+end)*.5,top-.184,-.589,f.l-end,.347,1.324,'9b9384','roof')
    f.box((f.l+end)*.5,top-.176,.065,f.l-end,.376,.134,'dfdad0','frame')
    for x in (.125,f.l-.126):
        f.box(x,top-.142,mid,.251,.329,wide,'c5c4bc','frame')
    n=round(f.l/4.526)
    step=(f.l-.667)/n
    for j in range(n+1):
        x=.334+j*step
        for d in (-2.156,-wide+1.337):
            f.box(x,(top+level)*.5-.088,d,.382,top-level-.184,.372,'dad8ce','frame')
            f.box(x,level+.193,d,.666,.259,.648,'aaaba8','stone')
    n=round(f.l/2.786)
    step=(f.l-.955)/n
    for j in range(n+1):
        x=.471+j*step
        f.box(x,top-.224,mid-.383,.28,.362,wide-1.802,'d2d0c7','frame')
        if j%2==0:
            f.box(x,level+.372,mid,.197,.123,wide-2.944,'b5b8ae','metal')
    for j in range(1,n):
        x=.491+(j-.5)*step
        if key=='T6' and j<5:continue
        if 43.872<x<54.64 or 58.721<x<f.l-5.321:continue
        if x>40 and j%3!=1:continue
        for u in (-.531,.531):
            cabinet(f,x,mid-1.158+u,level+.137)
    if key=='T6':
        # Two square mechanical wells stand on the bare western bay.
        for x in (3.155,7.994):
            f.box(x,top-.363,mid-.341,4.173,.662,6.914,'9c947f','roof')
            f.box(x,top-.015,mid-.341,3.915,.151,6.508,'544a3b','screen')
            for d in (-2.041,0,2.041):
                pt=f.at(x,mid-.341+d)
                w.pole(pt,top+.027,top+.136,.937,'bdb9a6','metal')
                w.pole(pt,top+.13,top+.147,.786,'7e796e','screen')
                w.pole(pt,top+.149,top+.254,.173,'ada996','metal')
    else:
        # The raised diagonal support is visible through the service opening.
        for x in range(24,37,3):
            f.box(x,level+.742,-wide+2.539,1.517,1.131,.958,'c2c1b9','hvac')
            f.box(x,level+.741,-wide+2.027,1.26,.957,.111,'5c666b','screen',1)
    for a,b,count,depth in BANKS[key]:
        run=(b-a)/count
        for j in range(count):
            start=a+j*run
            d=mid+(.267 if start>48 else -.18)
            array(f,start,start+run-.234,d,depth,top+.014,.071)
            for side in (-1,1):
                f.box(start+run*.5,top+.026,d+side*depth*.408,run-.098,.184,.127,'adb2b0','metal')
    x=53.71 if key=='T4' else 49.056
    f.box(x,top-.107,mid,4.572,.836,6.992,'686462','slate')
    f.box(x,top+.338,mid,4.357,.103,6.636,'ada696','roof')
    for d in (mid+3.556,mid-3.556):
        f.box(x,top-.143,d,3.244,.593,.129,'5e605e','screen',1)
    if key in ('T5','T6'):
        for side in (-1,1):
            d=mid+side*4.871
            f.box(x,top+.466,d,1.233,1.407,.987,'dbdedc','hvac')
            for dx in (-.337,.337):
                pt=f.at(x+dx,d)
                w.pole(pt,top+1.162,top+1.207,.169,'777d82','screen')
    # Lightning rail along the rear edge.
    f.band(top+.318,-wide+.073,.028,.034,'bbbdb5','metal',1)
    for j in range(1,int(f.l/1.8)+1):
        f.box(j*1.8,top+.132,-wide+.073,.027,.366,.027,'a1a3a1','metal',1)
