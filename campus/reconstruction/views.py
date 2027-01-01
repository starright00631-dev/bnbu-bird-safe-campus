"""Repeatable external camera stations and per-building approach points.

These are rendering coordinates, not surveyed public entrances. Selection is
deterministic. Only points outside structures and water are walk starts.
"""
import math

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, LineString
from .model import edges,parts,shift,TAU
from .land import outline
from .west_garden import CLOCK

# Eye, target in local ENU metres followed by vertical field of view.
STATIONS = {
    'lake': ('Library waterfront','图书馆湖畔','LRC',[216.23,-140.41,2.97,203.92,-52.62,1.91,59.45]),
    'aerial': ('Phase I from above','一期全景','',[358,-335,159,119,-48,5,47]),
    'offices': ('Administration Building','行政楼','ADMIN',[289.6,-342.41,36.613,191.441,-241.386,12.227,24.9]),
    'forecourt': ('Sports Complex','体育馆及屋顶球场','SPORT',[118.3,-350.11,60.341,46.38,-181.2,12.214,22.565]),
    'avenue': ('University Avenue','大学道俯瞰','',[228.7304,-73.9307,87.5289,177.0365,-128.2698,52.5068,46.2852]),
    'sportlane': ('Sports Complex by T1','体育馆 · 厚德楼侧','SPORT',[53.5873,-143.171,6.8,79.0515,-179.346,11.117,49]),
    'roofcourts': ('Rooftop courts','体育馆屋顶网球场','SPORT',[8.116,-172.3882,24.289,43.6986,-163.5876,23.673,62]),
    'gate': ('South gate','南二门','',[70.4298,-256.3882,8.7894,120.723,-200.7501,5.2611,40.4582]),
    'plaza': ('Lakeside plaza','湖畔广场','PLAZA',[125.3,-188.3,9.74,153.69,-162.564,11.021,46.31]),
    'zhonghe': ('Zhonghe · Van Lau','中和 · 文楼','PLAZA',[127.089,-161.439,8.366,148.822,-158.201,11.247,36.91]),
    'stage': ('Outdoor stage','湖边舞台','PLAZA',[147,-155,6.791,167,-155,8.026,48]),
    'reading': ('Learning Resource Centre','学习资源中心','LRC',[182,-137,8.3,166,-78,11.67,44]),
    'librarydoor': ('Library entrance','图书馆入口','LRC',[168.713,-111.761,6.791,173.438,-78.21,12.28,58.7]),
    'terraces': ('Steps to the roof garden','屋顶花园大台阶','LRC',[173.094,-95.337,6.79,158.992,-85.863,8.56,51]),
    'watercourt': ('Waterside teaching court','临湖教学庭院','T5',[227.3779,-96.2551,89.5956,195.92,-22.6997,-42.2418,39.3967]),
    'lowdeck': ('LRC lower terrace','学习资源中心亲水平台','LRC',[223.4239,-74.4395,22,192.6056,-82.6997,4,63]),
    'librarystair': ('Library stair beside T4','图书馆近 T4 一侧楼梯','LRC',[218.63,-47.41,3,199.5,-41.24,4.96,56]),
    'roofwalk': ('Upper library walk','学习资源中心屋顶步道','LRC',[131.405,-73.729,12.445,113.633,-55.909,10.576,54]),
    'covered': ('Covered lane beside T1','T1 侧架空通道','LRC',[146.829,-125.982,2.475,112.381,-97.79,2.394,64]),
    'garden': ('Library roof garden','图书馆屋顶花园','LRC',[79.474,-8.629,51.837,151.573,-57.413,14.727,40.65]),
    'courtyard': ('T4 and T5 from above','教学楼连廊俯瞰','T5',[220.802, -83.3501, 82.2795, 220.1494, -11.3531, -20.6002, 40.5598]),
    'society': ('Activity room steps','社团活动室前阶梯','T5',[216.4708, -40.0297, 2.8788, 244.205, 26.4144, 17.2566, 52.93]),
    'colonnade': ('Below the T5 terrace','T5 架空层','T5',[207.919, -31.826, 2.9468, 218.593, -16.176, 3.2688, 61]),
    'upper': ('T4 to T5 gallery','T4 至 T5 连廊','T4',[243.231, -7.113, 10.3448, 230.092, -4.331, 10.4038, 61]),
    'stair': ('T6 stair landing','T6 楼梯平台','T6',[180.138, 2.977, 17.6088, 182.27, 12.22, 17.6688, 59.76]),
    'diningair': ('Chunhui Yuan roof terrace','春晖园屋顶平台','T4_SSAC',[302, -44, 33.1288, 307, 15.11, 9.2718, 49]),
    'dining': ('Lakeside dining','湖畔餐厅','T4_SSAC',[282, -54, 4.6288, 309, 6, 7.5288, 23]),
    'teaching': ('Business & Management · T1','厚德楼北侧连廊','T1',[151.54,-137.349,6.82,125.397,-119.955,10.71,56]),
    'classrooms': ('T1, T2 and T3','厚德楼 · 人文楼 · 格物楼','T2',[105.917,15.505,17.72,72.949,-48.504,15.194,56.15]),
    'green': ('Academic green','教学区草坪','T6',[24,-69,64,130,2,6,48]),
    'door404': ('T7-404 classroom door','T7-404 教室门','T7',[94.901,40.74,13.88045,94.574,38.313,13.51,69]),
    'door403': ('T7-403 classroom door','T7-403 教室门','T7',[88.843,39.301,13.88045,88.686,36.777,13.51,67]),
    'lecture': ('Lecture courts','教学楼天井','T7',[103.441,102.24,15.911,120.781,31.81,2.703,46.427]),
    'bridge': ('View from the arched bridge','拱桥上望向图书馆','LRC',[301.821,-112.297,3.789,226.946,-107.974,4.719,40.44]),
    'flowerwalk': ('Flowering trees opposite the LRC','湖心岛花径远望图书馆','LRC',[289.03,-44.86,2.247,184,-86.73,12.243,29.4]),
    'islandpalms': ('Island palms from the Gallery','从艺廊远望湖心岛棕榈','CC',[321.11,-130.211,8.25,283.61,-53.23,4.737,33.65]),
    'walkway': ('Island boardwalk','湖心岛栈道','T4',[311.537,-118.336,3.39,289.45,-88.55,3.16,62]),
    't4': ('T4 from the island','岛上望向 T4','T4',[280.3,-88.39,2.34,255.16,-19,9.3,55.8]),
    'shops': ('Lakeside shops','湖畔商铺','QUAY',[200.972,-135.775,2.57,228.34,-147.136,4.21,38]),
    'waterside': ('The café and the lake dates','浮屿与湖畔纪念装置','QUAY',[272.59,-95.342,3.61,241.901,-142.576,7.166,20.93]),
    'gardensteps': ('Planted steps by the theatre','演艺厅湖畔阶梯','QUAY',[247.656,-139.523,2.481,243.388,-150.019,3.12,61]),
    'seven': ('7-Eleven on the lake','湖畔便利店','QUAY',[218.501,-152.206,2.406,255.719,-118.816,8.264,45.742]),
    'cafedoor': ('Curved storefront','浮屿咖啡','QUAY',[227.606,-133.667,2.473,235.775,-146.189,2.985,49]),
    'round': ('Round terrace to University Hall','圆形平台至大学会堂','QUAY',[231.166,-147.0278,7.64,182.6822,-174.365,6,52]),
    'hallplaza': ('University Hall and the lakeside walk','大学会堂与湖畔步道','HALL',[169.2003,-228.6627,75,183.8519,-149.5531,5,56]),
    'theatredoor': ('Theatre foyer','演艺厅入口','THEATRE',[183.095,-188.785,6.88,198.654,-192.44,8.02,48]),
    'hall': ('Performance Theatre','演艺厅','THEATRE',[177.269,-173.441,6.89,211.163,-178.93,11.01,36.5]),
    'corner': ('Teaching galleries','教学楼连廊','T4',[219,-114,2.56,235,-33,9.3,33]),
    'canopy': ('Covered walk to the studios','文化创意群落入口连廊','CC',[322.064,-122.67,1.91,326.025,-138.515,4.928,53]),
    'gallery': ('Cultural Creativity Clusters','文化创意群落','CC',[250,-85,4.71,332,-137,8.94,30.5]),
    'arts': ('Arts Hill','艺峯','ART',[348.56,31.139,3.682,353.523,42.19,4.817,38.42]),
    'woodland': ('V16 and the Arts Hill path','尚贤楼与艺峯林边步道','V16',[284.64,9.321,79.465,324.421,95.75,4.5,46]),
    'artsPool': ('Arts Hill cascade','艺峯水池','ART',[356.47,77.59,3.678,344.37,82.92,4.13,53]),
    'village': ('Bo Ya Town','博雅小镇','V20',[3,44,64,92,152,9,44]),
    'residences': ('V15 and V16 · balconies','V15、V16 · 阳台','V16',[221.33,-85.56,92.26,258.92,61.741,22.45,31.984]),
    'laboratories': ('T8 from the clock lawn','从钟楼望向博简楼','T8',[11.093,15.82,7.881,36.623,61.219,15.161,34.81]),
    'excellent': ('Excellence Road at T8','博简楼与至善路','T8',[-5.853,93.768,4.,40.332,84.07,14.155,38]),
    'bojiandoor': ('T8 · lower walkway','博简楼下层通道','T8',[43.157,85.72,3.068,70.351,85.978,4.63,57]),
    'v22street': ('Excellence Road by V22','V22 至善路','V22',[10.93,89.019,1.786,90.137,98.24,34.712,54.14]),
    'v18street': ('V18 and the side steps','抱朴楼与侧边台阶','V18',[203.572,24.322,23.997,171.769,97.729,24.036,44.236]),
    'eastpath': ('V18 walk to Ming Xin House','抱朴楼至明心楼步道','V18',[199.684,72.953,6.79,208.07,96,10.13,67]),
    'renai': ('V17 · courtyard passage','仁爱楼架空层','V17',[171.251,145,6.79,176,166,6.893,72]),
    'duxing': ('V20 · steps and lobby','笃行楼台阶与门厅','V20',[83.806,96.666,6.79,83.75,109.33,5.47,69]),
    'shelf': ('V16 · planted slope','尚贤楼绿坡','V16',[222.771,63.147,9.082,246.375,67.55,17.883,62]),
    'portico': ('V16 · under the residence','V16 · 架空层','V16',[262.925,65.057,11.535,265.991,54.214,11.501,68.6]),
    'clock': ('Clock and residence garden','钟楼与书院花园','V25',[62.241,27.55,14.35,-31.18,37.114,13.528,21.77]),
    'chime': ('Clock on the green','草坪钟楼','',[40.37,36.68,7.84,30.86,29.38,11.116,46.348]),
    'redspan': ('Crossing from the clock lawn','从钟楼草地过桥','V25',[7.225,49.286,6.821,-30.1,48.685,8.521,55]),
    'redwalk': ('Clock bridge and planted walk','钟楼红桥与花园','V25',[14.225,43.922,26.5,-32.5,47.626,10.1,36.772]),
    'shakespeare': ('Bo Ya Town entrance','博雅小镇入口','V28',[-26.852,-78.447,1.84,-88.74,-27.74,40.239,70.87]),
    'goethe': ('Goethe House garden walk','歌德楼花园步道','V26',[-64.64,47.679,8.96,-83.23,47.184,11.93,49]),
    'xinmeng': ('Xinmengyuan · V26 1F','鑫梦园 · V26 一楼','V26',[-110.03,42.088,1.784,-101.2,40.912,2.347,52]),
    'zhuole': ('Zhuolehui dining · 2F','琢乐汇 · 二楼','T29_SSAC_PODIUM',[-74.77,56.62,5.49,-71.135,63.07,5.583,57]),
    'ssac': ('Dining terrace near T29','T29 旁的餐厅露台','T29_SSAC_PODIUM',[-113.659,105.884,5.68,-84.14,75,3.841,45]),
    'rooflawn': ('Clipped shrubs between V25 and T29','东坡楼与 T29 之间的花园','T29',[-46.21,37.256,8.982,-84.59,62.613,15.414,50.85]),
    'raised': ('T29 garden terrace','T29 空中花园','T29',[-58.71,57.212,9.154,-42.44,86.241,13.69,56]),
    'park': ('Sports Park','体育公园','',[133,498,144,-125,724,2,40]),
    'track': ('Huitong stadium','会同体育公园田径场','',[-190.75,690.12,5.163,-125.84,731.15,2.25,56]),
    'courts': ('Tennis and basketball','网球场和篮球场','TENNIS',[-74.16,759.774,15.589,-39.38,704.71,4.38,39.72]),
    'playground': ('Playground','儿童乐园','',[-225.11,643.03,1.747,-210.31,654.971,1.826,43]),
    'ring': ('Phase II residences','二期宿舍区','',[-116,677,177,-349,869,9,47]),
    'court': ('Residence court','二期书院庭院','P2_CIRCULAR_COMMONS',[-301.527,827.002,20.967,-360.995,872.704,11.486,42.836]),
    'orangebed': ('Orange flowers at Alumni Hub','鹦鸣馆前的橙色花丛','P2_CIRCULAR_COMMONS',[-352.48,839.515,2.011,-396,937,6.8,41.02]),
    'hub': ('Alumni Hub','鹦鸣馆','P2_CIRCULAR_COMMONS',[-371,837,4,-343,859,4.1,42]),
    'pond': ('Pond and institute','湖畔高等研究院','IAS',[-359,1158,14,-291,1061,6,35]),
    'north': ('North campus','北区教学组团','N3',[-98,1083,158,-337,1372,10,45]),
    'academic': ('Teaching court','智慧之眼 · 中庭','N-BASE',[-40,1509,176,-351,1363,5,35]),
    'future': ('Phase II library design','二期图书馆设计','N-LRC',[-158,1494,3.4,-216,1620,28.4,41.7]),
    'overview': ('Both phases','校园全览','',[810,639,1210,72,660,6,56])
}

def cameras(w):
    for label,(en,cn,site,view) in STATIONS.items():
        w.cameras[label]=dict(en=en,cn=cn,site=site,view=view)
    # Narrow frames need an oblique look along the corridor to keep the
    # room number in view. Use real walk starts on the same upper floor.
    for key,portrait in {
        'lake':[224.2,-138.62,3.31,177.58,-68.71,5.47,75.7],
        'overview':[57,442,1700,-90,661,6,75],
        'door404':[93.48,40.676,13.88045,95.263,38.78,13.47,81],
        'door403':[87.303,39.172,13.88045,89.086,37.276,13.47,81],
    }.items():
        w.cameras[key]['portrait']=portrait
    tree_index=cKDTree(np.asarray([t[:2] for t in w.trees]))
    no_step=shapely.union_all([w.base.buffer(2.28,quad_segs=2),w.villas.buffer(.58),w.lakes.buffer(.81)])
    shapely.prepare(no_step)
    no_sight=shapely.union_all([w.base.buffer(.22,quad_segs=1),w.villas])
    shapely.prepare(no_sight)
    for k,(pieces,info,p) in w.sites.items():
        x,y,h=info['xyz']
        best=None
        for g in parts(p.simplify(.33)):
            for q,a,l in edges(g):
                if l<2:continue
                face=shift(q,a,l*.5,-.78)
                for distance in (10,16,24,33,44):
                    eye=shift(face,a,0,-distance)
                    if shapely.contains_xy(no_step,*eye):continue
                    if shapely.intersects(no_sight,LineString([face,eye])):continue
                    clear=tree_index.query(eye)[0]
                    if clear<1.14:continue
                    score=min(l,47)*.45+min(distance,29)+min(clear,5)*1.41
                    score+=3*(math.cos(a)+math.sin(a))
                    if best is None or score>best[0]:
                        best=(score,eye,face,a)
        if not best:
            # A shared podium can wrap an entire building. Look back over
            # the court from the closest clear arc outside the full block.
            for dist in range(17,135,4):
                for j in range(24):
                    a=TAU*j/24
                    eye=shift((x,y),a,0,-dist)
                    if not shapely.contains_xy(no_step,*eye) and tree_index.query(eye)[0]>1.2:
                        best=(0,eye,(x,y),a)
                        break
                if best:break
        if not best:raise ValueError('No walk approach for '+k)
        _,eye,face,a=best
        walk=[*eye,1.74,*face,min(h*.49,2+.21*math.dist(eye,face)),59]
        info['walk']=[round(v,3) for v in walk]
        # The search destination needs enough perspective for recognition
        # while nearby wings must stay visible for context.
        xmin,ymin,xmax,ymax=info['bounds']
        radius=max(xmax-xmin,ymax-ymin,22)
        view=shift((x,y),a-.27,0,-radius*.986)
        info['view']=[round(v,3) for v in (*view,h*.88+radius*.357,x,y,h*.44,48)]
    for k,cam in [('LRC','lake'),('T1','teaching'),('T4_SSAC','dining'),('T4','t4'),('P2_CIRCULAR_COMMONS','hub'),
                  ('IAS','pond'),('PLAZA','plaza'),('CC','gallery'),('ART','arts'),('THEATRE','hall'),('QUAY','waterside')]:
        w.meta[k]['view']=w.cameras[cam]['view']
    # Keep the nearest view aimed at its own address (particularly the
    # one-storey shops in front of taller student housing).
    for k,view in {
        'TENNIS':[-77.33,713.354,12.571,-56.66,680.239,2.417,35],
        'V24-S':[-108,129,7.6,-105,146,2.7,50],
        'V28-S':[-106.7,-99,8,-87,-91,2.7,50],
        'ART-S':[396.18,58.27,12.21,372.83,40.16,4.21,41],
        'N-TOWER':[-346,1358,28,-308,1390,19,57],
        'N-BASE':[-240,1293,146,-366,1365,16.2,53],
        'N-OFFICE':[-180,1319,75,-292,1357,15,53],
        'N1':[-425,1198,45,-366,1256,14,48],
        'N2':[-461,1270,49,-382,1309,15,48],
        'N3':[-462,1347,49,-385,1365,15,48],
        'N4':[-458,1390,49,-373,1419,15,48],
        'N5':[-402,1525,47,-349,1469,15,48],
        'T29_SSAC_PODIUM':[12,76,33,-37,44,7.3,45],
        'T29':[-58.71,57.212,9.154,-42.44,86.241,13.69,56],
        'T8':[21.541,17.556,21.761,48.363,60.989,14.641,36.276],
        'V16':[248.137,-6.642,40.627,265.1,57.913,20.411,34],
        'V18':[151.33,34.56,21.71,167.409,86,19.14,47],
        'V25':[-13.3,63,26.69,-39.1,12.96,13.22,44.23],
        'V26':[-48.36,68.26,34.12,-89.61,24.09,12.328,40.21]
    }.items():w.meta[k]['view']=view
    for k,view in {
        'LRC':[173.094,-95.337,6.79,158.992,-85.863,8.56,58],
        'QUAY':[218.501,-152.206,2.473,255.719,-118.816,8.264,45.742],
        'T4':[278.13,-79.27,1.76,257,-26,9.38,46],
        'T4_SSAC':[282, -18, 2.8588, 305, 7, 7.3288, 41],
        'T1':[110.44,-114.01,6.79,99.135,-125.327,10.875,56],
        'P2_CIRCULAR_COMMONS':[-351,838,1.73,-341,861,4.3,57],
        'IAS':[-343,1044,1.78,-296,1065,5,48],
        'T5':[185.632, 59.03, 6.7888, 206, 34, 12.2788, 52],
        'T6':[150, 64, 6.7888, 168, 32, 13.0788, 51],
        'T7':[104.77, 81.326, 6.7888, 115.209, 52.64, 11.3488, 57.9],
        'V22':[10.93,89.019,1.786,90.137,98.24,34.712,54.14],
        'V15':[219.285,86.43,11.438,232,106.77,17.669,57],
        'V17':[166,130,6.79,168,150,11.2,58],
        'V19':[97.871,152.316,4.331,72.91,184.69,9.038,55],
        'V21':[14.11,151.136,1.786,15.473,182.389,8.793,59],
        'V16':[214.884,90.32,11.438,253.391,61.78,17.644,63],
        'TENNIS':[-46,691,1.811,-55.1,679,2.83,46.4],
        'V24-S':[-107,133,1.74,-110,145,2.4,48],
        'V28-S':[-99,-107,1.74,-92,-96,2.4,46],
        'V25':[-38.23,59.06,9.01,-42.83,25.797,15.885,48],
        'V26':[-66.33,53.45,9.01,-87.58,34.746,12.716,58],
        'T29':[-55.622,61.62,9.01,-37.43,82.18,13.43,55],
        'T29_SSAC_PODIUM':[-6,41,6.79,-25,38,6.4,51],
        'CC':[405.343,-151.252,2.306,389.431,-122.341,9.88,59],
        'T8':[51.533,16.328,6.79,51.204,60.327,13.49,59],
        'V18':[171.519,72.504,6.79,170,94,11.813,62],
        'V20':[116.37,89.714,6.79,84.777,108.9,9.27,60],
        'V28':[-26.852,-78.447,1.784,-88.74,-27.74,40.239,70.87],
        'PLAZA':[142.636,-176.348,7.16,165.065,-152.142,8.14,59],
        'ADMIN':[195.005,-272.599,6.79,179.2,-258,14.5,59],
        'D4':[-351,826,1.74,-410,802,14,51],
        'D6':[-355,917,1.75,-391,952,12,54],
        'D-WEST':[-491,800,1.74,-507,803,2.65,56],
        'E-HOUSE':[418,-86,1.76,430,-73,3.5,52],
        'N1':[-383,1203,2,-367,1256,13,56],
        'N2':[-328,1314,1.74,-364,1304,12,59],
        'N3':[-324,1353,1.74,-363,1366,13,56],
        'N4':[-321,1378,1.74,-357,1410,13,58],
        'N-WEST':[-417,1489,1.74,-425,1458,3.3,42],
        'N-TOWER':[-322,1361,1.74,-308,1390,14,75],
        'N-LRC':[-158,1494,1.74,-216,1620,28.4,41.7],
        'N5':[-397,1519,2,-349,1469,12,57],
        'N-OFFICE':[-217,1346,2,-283,1355,14,55],
        'ART':[352.942,37.151,3.70,353.35,42.03,4.836,65],
        'ART-S':[382.41,55.58,3.715,374.13,37.58,4.697,51],
        'T2':[40,-124,6.79,55,-101,15,62],
        'T3':[7.46,-79.981,6.79,28,-57,14,57],
        'SPORT':[97.748,-206.11,6.79,69.881,-177.242,14.21,54],
        'HALL':[114.29,-222.019,6.79,151,-232,13.76,53],
        'THEATRE':[190.373,-168.267,6.79,209.057,-181.206,10.74,46.1]
    }.items():w.meta[k]['walk']=view
    w.access['courts']=[outline(p) for p in parts(w.courts)]
    w.access['villas']=[outline(p) for p in parts(w.villas)]
    w.access['walks']=[[[round(x,2),round(y,2)] for x,y in q.coords] for _,q,_ in w.walks if q.length>=4]
    w.access['links']=[[[round(x,2),round(y,2)] for x,y in q.coords] for _,q in w.bridges]
    w.access['names']={k:t for k,t in [('Residence clock',list(CLOCK)),('Sports Park',[-104,724])]}
