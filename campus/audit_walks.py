"""Compare the viewer's walking traces against the exported triangles.

The JS tests supply the path actually followed, including overlaps between
upper and lower routes. Independently cast rays into the GLB, in its local
east/north/up frame. These checks find modelling faults. They say nothing
about accessible routes, real construction clearances or public access.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

from reconstruction.reader import Source

CAMPUS=Path(__file__).resolve().parent
# Ignore alpha-tested leaf cards, painted markings and water. Keep tree
# trunks, railings, glass panes and the entire built structure.
IGNORE={'sprays','forest','leaves','foliage','palm','mark','water','lamp'}


class Geometry:
    def __init__(self,source,exclude=IGNORE):
        self.scene=EmbreeScene()
        self.nodes=[]
        self.faces=0
        for node in source.doc['nodes'][1:]:
            if node['extras']['finish'] in exclude:continue
            points=source.triangles(node)
            TriangleMesh(self.scene,np.ascontiguousarray(points,dtype=np.float32))
            self.nodes.append(node['name'])
            self.faces+=len(points)

    def rays(self,origin,direction):
        origins=np.ascontiguousarray(origin,dtype=np.float32)
        vectors=np.ascontiguousarray(np.broadcast_to(direction,origins.shape),dtype=np.float32)
        return self.scene.run(origins,vectors,output=1)


def sample():
    result=subprocess.run(['node',str(CAMPUS/'interface/atlas/tests.mjs'),'--collect-walks'],
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    lines=result.stdout.decode('utf-8',errors='replace').splitlines()
    if result.returncode:
        raise ValueError('\n'.join(v for v in lines if not v.startswith('BNBU_WALKS '))[-1800:])
    return json.loads(next(v.split(' ',1)[1] for v in lines if v.startswith('BNBU_WALKS ')))


def check(solid,paths):
    points=np.vstack([rows for _,rows in paths])
    labels=np.repeat(np.arange(len(paths)),[len(rows) for _,rows in paths])
    observations=[]
    def record(test,indices,result,local):
        for k,i in zip(indices,local,strict=True):
            node=result['geomID'][i]
            observations.append(dict(route=paths[labels[k]][0],issue=test,position=points[k].round(4).tolist(),
                node=solid.nodes[node] if node>=0 else 'no surface',
                distance=round(float(result['tfar'][i]),4) if node>=0 else None))
    # Ground height is interpolated on stair slopes. At the very front
    # edge of a step the visible tread can be one riser above that slope.
    drop=solid.rays(points+[0,0,.224],(0,0,-1))
    misses=np.where(drop['tfar']>.224+.225)[0]
    record('unsupported',misses,drop,misses)
    # Test the space between knee and head. Separate horizontal rays
    # detect vertical glass and thin handrails between vertical probes.
    upwards=solid.rays(points+[0,0,.282],(0,0,1))
    through=np.where(upwards['tfar']<1.78-.282)[0]
    record('headroom',through,upwards,through)
    steps=np.diff(points,axis=0)
    lengths=np.linalg.norm(steps,axis=1)
    selected=np.where((lengths>.00001)&(labels[1:]==labels[:-1]))[0]
    directions=steps[selected]/lengths[selected,None]
    for height in (.49,1.028,1.65):
        rays=solid.rays(points[selected]+[0,0,height],directions)
        through=np.where(rays['tfar']<lengths[selected]+1e-5)[0]
        record('crossing at '+str(height),selected[through],rays,through)
    return dict(faces=solid.faces,samples=len(points),paths=len(paths),
                routes=[dict(name=name,samples=len(rows)) for name,rows in paths],
                defects=observations)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    source=Source(CAMPUS/'generated')
    traces=sample()
    if traces['sha256']!=source.meta['model']['sha256']:
        raise ValueError('Walks and geometry differ')
    report=check(Geometry(source),traces['traces'])
    report['sha256']=traces['sha256']
    report['scope']='Sampled route centrelines in the model. Leaves, markings, water and light emitters excluded.'
    if args.report:
        args.report.parent.mkdir(exist_ok=True,parents=True)
        args.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(report['paths'],'paths,',report['samples'],'points,',report['faces'],'triangles,',len(report['defects']),'contacts or missing floors')
    if report['defects']:
        count=Counter((d['route'],d['issue'],d['node']) for d in report['defects'])
        for (route,issue,node),number in count.most_common(28):
            print(route,issue,node,number)
        raise SystemExit(1)


if __name__=='__main__':
    main()
