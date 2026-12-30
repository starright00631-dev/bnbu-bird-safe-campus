"""Read back the instanced exterior and check its accompanying catalogue."""
import hashlib
import json
import struct

import numpy as np
from scipy.spatial.transform import Rotation

INST='EXT_mesh_gpu_instancing'

class Source:
    def __init__(self,root):
        self.meta=json.loads((root/'campus.json').read_bytes())
        self.data=(root/self.meta['model']['file']).read_bytes()
        if hashlib.sha256(self.data).hexdigest()!=self.meta['model']['sha256']:
            raise ValueError('Release GLB and site catalogue are out of sync')
        length=struct.unpack_from('<I',self.data,12)[0]
        self.doc=json.loads(self.data[20:20+length])
        self.start=28+length

    def array(self,i):
        a=self.doc['accessors'][i]
        view=self.doc['bufferViews'][a['bufferView']]
        size=int(a['type'][-1])
        return np.frombuffer(self.data,offset=self.start+view.get('byteOffset',0),
                    count=a['count']*size,dtype='<f4').reshape(-1,size)


    def triangles(self,node):
        """Decode one glTF node before the scene root's fixed Y-up rotation."""
        mesh=self.doc['meshes'][node['mesh']]['primitives'][0]
        pts=self.array(mesh['attributes']['POSITION'])
        ext=node.get('extensions',{}).get(INST)
        if not ext:
            return pts.reshape(-1,3,3)
        attr=ext['attributes']
        positions,rotations,scales=(self.array(attr[a]) for a in ('TRANSLATION','ROTATION','SCALE'))
        matrix=Rotation.from_quat(rotations).as_matrix().astype(np.float32)
        matrix*=scales[:,None,:]
        placed=pts@matrix.transpose(0,2,1)
        placed+=positions[:,None,:]
        return placed.reshape(-1,3,3)
