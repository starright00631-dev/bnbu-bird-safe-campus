"""South entrance gymnasium, from the BNBU aerial and entrance views.

The white roof of the entrance wing is a separate projection above a
slender balcony. The western street wall is cut back below the courts.
Window divisions, the recesses and the less visible rear are inferred.
"""
from math import pi
from shapely.geometry import Polygon
from .model import rectangle,shift
from .facade import Elevation, WHITE, TRIM
from .circulation import add_walls
from .civic import panels
from .stadium import gym_roof

STONE='d8c7b7'
DARK='504e50'
GLAZING='29606e'
WOOD='aa613b'


def fascia(f,start,end,z,h,d):
    length=end-start
    f.box((start+end)/2,z+h/2,d-.57,length,h,1.11,'d6d6d1','frame')
    for j in range(2):
        b=z+j*h*.5
        panels(f,b+.018,b+h*.5-.018,d,WHITE,1.26,start,length)
    for v in (z+.035,z+h*.49,z+h-.008):
        f.box((start+end)/2,v,d+.056,length+.04,.062,.129,'c1c4c2','metal')


def letters(f,z):
    """Tall raised capitals on the western blade. Coordinates in letter cells."""
    strokes={
        'G': [[(.91,.84),(.8,.96),(.25,.96),(.07,.81),(.07,.19),(.24,.04),(.86,.04),(.9,.41),(.52,.41)]],
        'Y': [[(.05,1),(.5,.51),(.95,1)],[(.5,.51),(.5,0)]],
        'M': [[(.08,0),(.08,.98),(.5,.47),(.92,.98),(.92,0)]],
        'N': [[(.08,0),(.08,.98),(.92,.02),(.92,1)]],
        'A': [[(.06,0),(.5,.99),(.94,0)],[(.2,.31),(.8,.31)]],
        'S': [[(.89,.87),(.75,.96),(.23,.96),(.08,.8),(.08,.65),(.18,.55),(.79,.45),(.91,.34),(.91,.18),(.78,.04),(.22,.04),(.08,.16)]],
        'I': [[(.5,0),(.5,1)]],
        'U': [[(.08,1),(.08,.19),(.24,.04),(.76,.04),(.92,.19),(.92,1)]]
    }
    left=31.081
    for char in 'GYMNASIUM':
        span=1.637 if char=='I' else 3.79
        for path in strokes[char]:
            for (u,v),(x,y) in zip(path,path[1:]):
                f.brace(left+u*span,z+v*3.16,left+x*span,z+y*3.16,1.304,.313,.369,'f4f0e9')
        left+=span+.314


def street(w,p,a,l,t):
    f=Elevation(w,p,a,l)
    # Deep screen of pale stone above the pedestrian windows. Slight
    # horizontal changes in the panels catch the light at a grazing angle.
    end=l-18.74
    body=18.553
    f.box(6.624,body*.5,.12,13.27,body,.39,STONE,'stone')
    f.box(end*.5,(body+6.51)*.5,.18,end,body-6.51,.69,STONE,'stone')
    for j in range(19):
        z=6.55+j*(body-6.57)/18
        f.box(end*.5,z,.531,end,.023,.058,'917e6d','metal',1)
    for k in range(23):
        x=(k+.5)*3.047
        f.box(x,body+.12,.03,3.022,.628,.98,'e1d9c9','stone')
    f.box(6.58,3.195,.264,13.19,6.441,.512,STONE,'stone')
    # Glazed recess with the plane of the piers carried through to grade.
    inner=Elevation(w,f.at(13.06,-2.7),a,end-13.06)
    inner.glass(inner.l/2,3.276,.096,inner.l,6.33,42,'344954',.08,True)
    for j in range(10):
        x=13.427+j*(end-13.903)/9
        f.box(x,3.238,-.962,.654,6.479,1.843,'646460','slate')
        f.box(x,3.234,-.016,.688,6.458,.172,WHITE,'frame')
    f.box((end+13.01)/2,6.36,-1.15,end-12.56,.372,3.511,'6a5d52','metal')
    f.box((end+13.01)/2,6.606,.498,end-12.54,.227,.365,WHITE,'frame')
    for i in range(20):
        f.box(14.69+i*2.808,6.16,-1.041,.52,.055,.145,'ffedca','lamp',1)
    fascia(f,29.086,l-23.32,18.472,t-18.472,1.004)
    f.box(48.465,16.525,.792,37.79,3.854,.789,'c5beb2','frame')
    letters(f,14.837)
    for x in (29.194,l-23.46):
        f.box(x,20.311,-.529,.29,3.36,3.279,WHITE,'frame')
    # Short return of the shaded corner over the west entry.
    length=l-end
    g=Elevation(w,f.at(end),a,length)
    g.band(3.401,-.218,6.721,.968,'514f52','slate')
    g.glass(8.17,2.624,.337,10.872,4.932,8,'305664',.075,True)
    g.door(6.11,.136,.49,4.611)
    g.band(5.766,.407,.436,1.476,WHITE,'frame')
    g.band(6.58,.336,1.318,.901,'5c5553','slate')
    g.band(10.149,.085,6.169,.196,'773836','slate')
    g.glass(12.17,10.338,.291,11.94,4.611,8,'1f5863',.073,True)
    for j in range(28):
        g.box(6.41,8.156+j*.16,.53,6.82,.095,.541,'8e9288','metal')
    g.box(7.144,8.813,1.52,8.957,.962,.057,'77929c','balustrade')
    g.box(7.144,9.316,1.52,8.97,.084,.12,'9b9487','metal')
    g.box(15.039,8.28,1.261,7.532,.903,.395,WHITE,'frame')
    for z in (7.048,13.356):
        g.box(length*.5+1.245,z,.925,length+2.49,.394,2.22,'ede6db','frame')
        g.box(length*.5+1.245,z-.25,.957,length+2.49,.139,2.11,'95603e','timber')
    g.band(14.57,.123,2.478,.357,DARK,'slate')
    fascia(f,l-16.811,l+3.54,15.742,t-15.742,1.782)


def front(w,p,a,l,t):
    f=Elevation(w,p,a,l)
    # The enamelled blade extends past both ends of the corner volume.
    f.box(l/2,(t+15.741)/2,.843,l+3.7,t-15.741,4.847,'cecbc9','frame')
    fascia(f,-1.8,l+3.174,15.742,t-15.742,3.506)
    f.box(l*.5+.68,15.698,1.416,l+4.954,.162,4.256,WOOD,'timber')
    for j in range(41):
        x=-1.143+j*1.361
        f.box(x,15.602,1.553,.019,.042,3.948,'894730','metal',1)
        if j%2==1:f.box(x,15.595,2.889,.349,.046,.092,'f6ecc2','lamp',1)
    # Tiled base, full-height glazing behind the thin return balcony.
    f.box(17.78,7.856,.073,35.56,15.702,.23,DARK,'slate')
    f.box(14.33,1.39,.319,22.894,2.218,.414,'61635e','screen')
    for j in range(5):
        f.box(6.1+3.66*j,1.346,.538,2.227,1.61,.19,'465458','metal')
        for k in range(9):
            f.box(6.1+3.66*j,.631+k*.18,.657,2.19,.084,.199,'6c7169','metal',1)
    f.box(1.29,3.921,.168,1.97,4.64,.114,'5a574f','stone')
    f.sign('体育馆',5.147,.326,2.743,.599,WHITE,2.243)
    for z in (7.048,13.356):
        width=31.226 if z>8 else 18.236
        f.box(width/2-1.09,z,1.151,width+2.034,.422,2.828,WHITE,'frame')
        f.box(width/2-1.09,z-.257,1.178,width+1.983,.126,2.621,WOOD,'timber')
        f.box(width/2-1.09,z+.234,2.543,width+2.073,.06,.123,'939189','metal')
    f.glass(7.187,10.405,.315,14.354,4.594,11,GLAZING,.096,True)
    f.box(2.778,10.214,.551,4.193,5.686,.481,'515356','slate')
    f.box(7.886,10.282,.473,.567,5.593,.441,'4c4751','slate')
    for x in (10.02,12.269,14.672):
        f.box(x,10.169,.397,.225,5.981,.284,'213342','metal')
    f.box(7.37,7.782,1.263,17.99,1.092,.43,WHITE,'frame')
    f.box(16.951,9.966,.611,3.941,6.019,1.244,WHITE,'frame')
    f.box(30.568,13.667,.205,2.61,.929,.628,TRIM)
    # The larger opening is inset, with a short orange link, two dark
    # full-height supports and a white side wall. Keep the walkway open.
    mid=39.623
    f.glass(mid,7.645,.199,13.934,15.178,10,'2c454b',.082,True)
    f.door(40.925,.173,.421,4.109)
    for x in (33.317,38.167,43.017,47.867):
        f.box(x,7.822,1.077,.822,15.82,2.249,'54504b','slate')
    f.box(43.731,3.51,1.38,15.086,.456,2.961,WHITE,'frame')
    f.box(42.871,7.05,1.067,13.414,.518,2.423,'7b4835','timber')
    f.box(35.991,10.483,1.55,5.44,2.631,3.287,'c9965e','frame')
    for j in range(5):
        f.box(33.577+1.203*j,10.484,3.21,.023,2.627,.025,'885947','metal',1)
    f.box(49.3,7.88,1.209,3.99,15.74,2.72,'e6dbcb','stone')
    f.box(48.041,7.851,-1.372,1.591,15.611,6.894,'d2c0a9','stone')
    f.box(51.684,t-2.24,.996,1.22,4.74,4.8,'f1ece2','frame')
    for j in range(3):
        f.box(42.524,.066+.063*j,3.954-.585*j,16.043,.108+.126*j,2.075,'b0a996','paving')
    foot=Polygon([f.at(x,d) for x,d in [(30,-.6),(51.47,-.6),(51.47,7.69),(30,7.69)]])
    w.exclusion.append(foot)
    w.slab(foot,.039,.149,'cfc8bd','paving')


def campus_wall(w,p,a,l,t):
    """Back elevation overlooking T1. Measure west from the recessed corner.

    The continuous light strip is above the two long openings. At the
    avenue end the stone wall runs all the way down to the pavement.
    """
    f=Elevation(w,p,a,l)
    light='e0d2c6'
    lip=15.74
    def panel(x,X,b,z,d=.162,depth=.366,c=light,m='stone'):
        f.box((x+X)/2,(b+z)/2,d,X-x,z-b,depth,c,m)
    # Stone return, white side door panel and narrow high windows.
    panel(8.772,27.538,.067,lip)
    panel(27.538,33.589,.09,11.138,.007,.274,'dedfda','frame')
    panel(27.538,84.811,11.138,lip)
    panel(27.538,32.611,6.567,6.843,.173,.489,'f1f0e9','frame')
    panel(27.538,33.454,10.786,11.173,.241,.495)
    panel(33.589,84.811,4.594,8.413)
    panel(33.589,84.811,9.861,11.144)
    panel(77.851,84.811,8.413,9.861)
    panel(84.811,l,.014,15.9)
    for u,U in ((33.622,46.689),(48.841,61.332),(63.211,77.884)):
        f.glass((u+U)*.5,9.137,-.12,U-u,1.387,round((U-u)/.883),'263b47',.046)
        panel(u,U,8.343,8.452,.075,.589,'c0b8ac','metal')
        for x in (u,U):
            f.box(x,9.137,.075,.104,1.419,.642,'c3bdaf','stone')
    for x,X in ((46.689,48.841),(61.332,63.211)):panel(x,X,8.397,9.882)
    # Behind the cheek walls the lower strip is recessed to the service
    # corridor. Solid sections alternate with louvres and window bays.
    panel(33.589,84.811,4.383,4.618,-.762,2.632,'757475','metal')
    panel(33.589,84.811,.133,4.367,-1.824,.31,'514d50','slate')
    for j in range(8):
        x=33.589+j*6.403
        panel(x,x+.798,.134,4.424,-.717,1.916,'575559','slate')
        if j in (0,3,5):
            panel(x+.9,x+6.35,.263,3.98,-1.545,.113,'3d4142','screen')
            for k in range(22):f.box(x+3.63,.35+k*.165,-1.464,5.353,.074,.153,'6a6e69','metal',1)
        else:
            f.glass(x+3.605,2.324,-1.522,5.208,3.428,4,'3a505b',.071,True)
            f.box(x+3.732,2.242,-.62,.472,4.082,2.019,'b8b6b1','frame')
        for x0 in (x+1.7,x+4.8):
            f.box(x0,4.313,-.849,.673,.086,.194,'fff6d1','lamp',1)
    panel(28.041,32.531,.235,4.21,.212,.132,'c9cbca','metal')
    for i in range(2):
        f.box(29.183+2.234*i,2.211,.288,2.183,3.894,.074,'d8d8d2','surface')
        f.box(30.186+.211*i,1.47,.354,.034,.522,.078,'6a7372','metal')
    f.box(9.184,2.61,.445,.904,.988,.133,'2677a8','surface')
    f.sign('体育馆',2.639,.522,.737,.221,'eef1ed',9.184)
    # Trim the entrance out of the mass. A dark tile wall and a timber
    # screen close the back of the deep, column-free recess.
    panel(.17,8.837,.081,lip,-7.462,.257,'514b4c','slate')
    panel(2.511,8.264,.197,6.493,-7.226,.424,'7f4832','timber')
    f.glass(5.672,8.061,-7.24,5.268,2.899,4,'294555',.061)
    panel(8.387,8.927,.271,lip,-3.578,7.824,light)
    panel(0.,2.518,.271,lip,-3.719,7.439,'484648','slate')
    f.door(6.27,.196,-6.998,3.864)
    # Under the long edge of the upper frame, the paved strips continue
    # to Changsheng Road without a curb across the entrance.
    for j in range(9):
        x=-6.418+j*1.697
        f.box(x,.174,-1.604,1.7,.088,11.662,'bab9b7' if j%3 else '918e8d','paving')
    for j in range(6):
        q=f.at(4.047+j*1.732,-2.721)
        w.box(q,15.598,.163,3.059,.143,'fff4cf',a,'lamp')
    # Two high sections separated by a low notch, then a long low lip.
    f.box((l-3.5)*.5,15.971,1.341,l+4.144,.473,3.606,'9c7661','timber')
    fascia(f,-3.512,16.623,lip,t-lip,3.174)
    fascia(f,16.623,24.708,lip,3.152,3.174)
    fascia(f,24.708,42.314,lip,t-lip,3.174)
    fascia(f,42.314,l+1.115,lip,3.152,2.824)
    # A secondary skin closes the short returns at changes of level.
    for x in (16.57,24.774,42.227):
        panel(x-.161,x+.158,18.88,t,-1.141,8.682,'e2e2de','frame')


def west(w,p,a,l,t):
    """Short end facing the bus bay. Ground floor openings are inferred."""
    f=Elevation(w,p,a,l)
    f.band(9.212,.031,18.389,.167,STONE,'stone')
    f.band(3.152,.178,6.115,.326,'bfb5aa','stone')
    for x in (8.421,22.818,37.215):
        f.box(x,2.263,.38,5.833,3.908,.168,'5c6562','screen')
        for k in range(19):f.box(x,.507+k*.197,.44,5.788,.107,.145,'868580','metal',1)
    f.door(44.918,.152,.42,3.741)
    f.band(17.111,.197,.433,.622,'b4b2a8','frame')
    f.band(18.579,.359,.34,.969,'dfddd6','frame')


def gymnasium(w,p,t):
    q,a,length,width=rectangle(p)
    a-=pi
    def pt(x,y):return shift(q,a,x-length/2,y-width/2)
    def rect(x,X,y,Y):return Polygon([pt(x,y),pt(X,y),pt(X,Y),pt(x,Y)])
    # In the light well, the court surface is considerably below the
    # highest visible white edge. Keep that fascia clear of the nets.
    play=17.363
    fore=rect(length-8.77,length+.036,width-7.684,width+.035)
    service=rect(length-84.806,length-33.58,width-2.104,width+.034)
    window=rect(length-78.025,length-33.548,width-.306,width+.051)
    low=p.difference(rect(13.059,length-18.741,-.52,2.70)).difference(fore)
    masses=[(low.difference(service),.001,4.412),(low,4.412,6.295),
            (p.difference(fore),6.295,8.382),(p.difference(fore).difference(window),8.382,9.911),
            (p.difference(fore),9.911,15.646),(p,15.646,play)]
    for g,b,z in masses:
        w.slab(g,b,z,DARK if z<8 else 'beb8b1','slate' if z<8 else 'stone')
    add_walls(w,masses)
    for i in range(10):
        x=13.427+i*(length-18.74-13.903)/9
        add_walls(w,[(rect(x-.38,x+.38,-.18,1.84),0,6.48)])
    for x,X in ((0,2.51),(8.389,8.965)):
        add_walls(w,[(rect(length-X,length-x,width-7.766,width),.019,15.764)])
    street(w,pt(0,0),a,length,t)
    front(w,pt(length,0),a+pi/2,width,t)
    campus_wall(w,pt(length,width),a+pi,length,t)
    west(w,pt(0,width),a+3*pi/2,width,t)
    gym_roof(w,q,a+pi,length,width,play)
