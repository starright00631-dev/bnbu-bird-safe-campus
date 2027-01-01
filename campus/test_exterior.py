"""End-to-end checks on the actual bytes consumed by the exterior viewer."""
import hashlib
import json
import math
from pathlib import Path
import struct
import unittest

import numpy as np
import shapely
from shapely.geometry import Point,Polygon

from reconstruction.catalogue import BASE, CAMPUS, OSM, VERSION, site_data, shape


class CampusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model=CAMPUS/'generated'
        if not (model/'campus.json').exists():
            raise RuntimeError('Run python campus/build_exterior.py before checking the release')
        cls.data=json.loads((model/'campus.json').read_bytes())
        cls.binary=(model/cls.data['model']['file']).read_bytes()
        head=struct.unpack_from('<I',cls.binary,12)[0]
        cls.glb=json.loads(cls.binary[20:20+head])
        cls.start=28+head
        cls.catalogue=site_data()

    def array(self,index):
        accessor=self.glb['accessors'][index]
        view=self.glb['bufferViews'][accessor['bufferView']]
        n=int(accessor['type'][-1])
        self.assertEqual(view['byteLength'],accessor['count']*n*4)
        return np.frombuffer(self.binary,dtype='<f4',offset=self.start+view['byteOffset'],
                             count=accessor['count']*n).reshape(-1,n)

    def test_geographic_coverage(self):
        sites=self.data['sites']
        self.assertEqual(self.data['version'],VERSION)
        self.assertEqual(set(sites),set(self.catalogue))
        self.assertGreaterEqual(len(sites),53)
        aliases=[i['alias'] or k for k,i in sites.items()]
        self.assertEqual(len(set(aliases)),len(aliases))
        for old in BASE['buildings']:
            self.assertIn(old['id'],aliases)
        self.assertEqual(sites['IAS']['alias'],'P2_LRC_LAB_COMPLEX')
        self.assertEqual(sites['N-LRC']['status'],'design')
        self.assertGreater(sites['N-LRC']['xyz'][1]-sites['IAS']['xyz'][1],500)
        self.assertEqual(self.data['spatialReference']['epsg'],32649)
        self.assertEqual(self.data['spatialReference']['origin'],OSM['origin'])
        self.assertTrue('OpenStreetMap' in self.data['credit'])
        for k,(models,info,shape_) in self.catalogue.items():
            self.assertAlmostEqual(shape_.area,sites[k]['area'],places=1)
            self.assertTrue(shape_.is_valid and all(e[0].is_valid for e in models))
            for ref in info['sources']:
                name,url,date,note=self.data['sources'][ref]
                self.assertTrue(name and url.startswith('http') and note)

    def test_each_family_has_depth(self):
        for k,site in self.data['sites'].items():
            stats=self.data['stats'][k]
            self.assertGreater(sum(stats.values()),30,k)
            if site['kind']!='small':
                self.assertGreater(stats['glass'],5,k)
            if site['kind'] in ('T','D','V'):
                self.assertGreater(stats['glass'],120,k)
                self.assertGreater(stats['frame'],20,k)
                self.assertGreater(stats['metal'],10,k)
            if site['kind']=='V':self.assertGreater(stats['hvac'],0)
        for key,x,y,z,a,width,height,text,*_ in self.data['labels']:
            if key[:1]=='D' and key in self.catalogue:
                self.assertLessEqual(z+height/2,self.data['sites'][key]['xyz'][2]+.1,(key,text))
        self.assertEqual({p[7] for p in self.data['labels'] if p[0] in {f'D{n}' for n in range(1,7)}},set('123456'))

    def test_actual_landmarks(self):
        d=self.data
        self.assertGreaterEqual(len(d['water']),6)
        self.assertGreaterEqual(len(d['water'][0][1]),1)
        self.assertGreaterEqual(len(d['access']['stairs']),21)
        self.assertGreaterEqual(len(d['access']['ramps']),18)
        self.assertGreater(d['stats']['Lake_walk']['timber'],200)
        self.assertGreater(d['stats']['P2_CIRCULAR_COMMONS']['timber'],70)
        self.assertGreater(d['stats']['LRC']['glass'],350)
        self.assertGreater(d['stats']['SPORT']['mark'],30)
        self.assertGreater(d['stats']['Sports_park']['mark'],60)
        self.assertGreater(d['stats']['Canopies']['surface'],50)
        self.assertGreater(d['terrain']['range_m'][1],100)
        self.assertLess(d['terrain']['range_m'][0],0)
        self.assertEqual([i[7] for i in d['labels'] if i[0]=='LRC'],
                         ['学习资源中心','LRC','LRC','LEARNING','RESOURCE','CENTRE'])
        self.assertIn('libraryOpening', d['sites']['LRC']['sources'])
        models, _, _ = self.catalogue['LRC']
        floors={role: levels for _, _, _, levels, role in models}
        self.assertEqual(floors['lrc_main_cube']+floors['lrc_terrace_wing'],4)
        upper=next(x for x in models if x[-1]=='lrc_main_cube')
        lower=next(x for x in models if x[-1]=='lrc_steps_plinth')
        self.assertGreater(upper[1],lower[2]+4)
        flights=d['access']['stairs']
        stair=[(round(b,3),round(t,3)) for p,q,b,t,width in flights if
               150<p[0]<175 and -90<p[1]<-75 and width>4]
        self.assertEqual(stair,[(5.14,7.983),(7.983,10.826)])
        north=[(round(b,3),round(t,3)) for p,q,b,t,width in flights if
               200<p[0]<211 and -46<p[1]<-41 and width>5]
        self.assertEqual(north,[(1.297,3.218),(3.218,5.14)])
        self.assertFalse(any(abs(t-lower[2])<.05 and width>10 and 150<p[0]<204 for p,q,b,t,width in flights))

    def test_crown_structure(self):
        from reconstruction.canopy import grow, stand, template
        self.assertEqual(stand(328, 89), 'court')
        self.assertEqual(stand(333, 124), 'wood')
        self.assertEqual(stand(198, -45), 'beds')
        self.assertEqual(stand(5, 36), 'clock')
        self.assertIsNone(stand(542, 1173))
        forms = {node['extras'].get('form', '') for node in self.glb['nodes'] if 'extras' in node}
        profiles = [key[10:] for key in forms if key.startswith('tree_leaf_')]
        self.assertGreaterEqual(len(profiles), 8)
        for profile in profiles:
            nodes, parent, weight = grow(profile)
            self.assertEqual(len(nodes), weight[0])
            self.assertGreater(len(nodes), 40)
            self.assertTrue(all(p < i and weight[p] > weight[i] for i, p in enumerate(parent) if i))
            for layer in ('leaf', 'wood', 'tips', 'flush'):
                key = f'tree_{layer}_{profile}'
                self.assertIn(key, forms)
                p = template(key)
                self.assertTrue(np.isfinite(p).all())
                self.assertEqual(len(p) % 6, 0)
            self.assertEqual(len(template('tree_wood_'+profile)), (len(nodes)-1)*30)
        # A seed can be regenerated independently of the order of the trees.
        sample = grow(profiles[0])[0].copy()
        grow.cache_clear()
        np.testing.assert_array_equal(sample, grow(profiles[0])[0])

    def test_plant_shapes_and_leaf_masks(self):
        from reconstruction import botany, canopy
        names=set()
        counts={}
        masks=set()
        for node in self.glb['nodes'][1:]:
            extra=node['extras']
            form=extra.get('form')
            if not form:continue
            names.add((extra['site'],form))
            attr=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            counts[form]=counts.get(form,0)+len(self.array(attr['TRANSLATION']))
            if extra['finish'] in ('sprays','forest','leaves'):
                masks.add(node['mesh'])
        for i in masks:
            # The GPU, CPU ray sampler and shadow pass all use the same
            # ABCCDA UV convention. Solid blades cannot use this material.
            attrs=self.glb['meshes'][i]['primitives'][0]['attributes']
            groups=self.array(attrs['POSITION']).reshape(-1,6,3)
            np.testing.assert_array_equal(groups[:,2],groups[:,3])
            np.testing.assert_array_equal(groups[:,0],groups[:,5])
        for name in ('sward','tuft','grass','hedge','herb','flush','bilobed','palmate','petals','floret','prickles'):
            self.assertGreater(counts.get(name,0),0,name)
            self.assertTrue(np.isfinite(botany.template(name)).all())
        for name in [('Island_border','floret'),('Island_border','herb'),('Clock_verge','stem'),
                     ('Podium_garden','clipped'),('Podium_garden','hedge'),
                     ('BoYaClock','sward'),('Arts_walk','sward'),('Podium_garden','sward')]:
            self.assertTrue(name in names,name)
        # A branch, crown and close sprays must share the same skeleton.
        for name in counts:
            if not name.startswith(('grove_leaf_','tree_leaf_')):continue
            self.assertEqual(counts[name],counts[name.replace('_leaf_', '_tips_')])
            self.assertEqual(counts[name],counts[name.replace('_leaf_', '_wood_')])
            self.assertEqual(counts[name],counts[name.replace('_leaf_', '_flush_')])
            self.assertGreater(len(canopy.template(name)),0)
        self.assertGreater(sum(n for k,n in counts.items() if '_leaf_' in k),4600)

    def test_classroom_pairs(self):
        from collections import Counter
        labels=self.data['labels']
        signs=Counter(r[0] for r in labels if r[7]=='Classroom 教室')
        self.assertEqual(signs,{'T4':8,'T5':38,'T6':38,'T7':38})
        # Narrow door lights are separate panes, outside the experimental
        # window inventory. Every opening has two of them, even when shut.
        panes=Counter()
        for node in self.glb['nodes'][1:]:
            meta=node['extras']
            if meta['finish']!='vision':continue
            attr=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            dims=self.array(attr['SCALE'])
            self.assertTrue(((dims[:,0]<.2)&(dims[:,1]<.03)&(dims[:,2]>1.)).all())
            panes[meta['site']]+=len(dims)
        self.assertEqual(panes,signs+signs)
        identified=[r for r in labels if r[0] in signs and r[7].startswith(r[0]+'-')]
        self.assertEqual(sorted(r[7] for r in identified),['T7-403','T7-404'])
        for r in identified:
            cam=self.data['cameras']['door'+r[7][-3:]]
            self.assertEqual(cam['site'],r[0])
            self.assertLess(math.dist(cam['view'][:3],r[1:4]),3)
            self.assertLess(abs(cam['view'][2]-r[3]),.4)

    def test_leaf_shoots(self):
        from reconstruction.canopy import grow, template
        forms={n['extras'].get('form','') for n in self.glb['nodes'][1:]}
        for form in forms:
            if not form.startswith(('tree_flush_','grove_flush_')):continue
            nodes,_,weight=grow(form.split('_',2)[-1])
            tips=nodes[weight==1]
            # Each twig has two crossing strips and folded four-triangle
            # leaves. It starts at a terminal node and tapers to its last leaf.
            count=6 if form.startswith('grove_') else 9
            batches=template(form).reshape(-1,1+count,12,3)
            starts=batches[:,0,:2].mean(axis=1)
            self.assertTrue((np.linalg.norm(starts[:,None]-tips,axis=2).min(axis=1)<1e-7).all())
            for twig in batches:
                end=twig[0,[2,4]].mean(axis=0)
                np.testing.assert_allclose(end,twig[-1,0],atol=1e-8)
                main=twig[1:,2]-twig[1:,0]
                folds=np.cross(main,twig[1:,1]-twig[1:,0])
                self.assertTrue((np.abs((folds*(twig[1:,7]-twig[1:,0])).sum(axis=1))>1e-9).all())

    def test_island_and_hub_planting(self):
        instances={}
        for node in self.glb['nodes'][1:]:
            meta=node['extras']
            form=meta.get('form','')
            if not form or meta['site'] not in ('Hub_flowers','Island_bank'):continue
            attr=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            transforms=np.hstack([self.array(attr[k]) for k in ('TRANSLATION','SCALE','ROTATION')])
            instances[form]=set(map(tuple,transforms))
        # Frond divisions interleave at the same crown centres.
        self.assertEqual(len(instances['palm']),5)
        self.assertEqual(instances['palm'],instances['pinne'])
        self.assertEqual(instances['palm'],instances['palm_skirt'])
        self.assertGreater(len(instances['sward']),1000)
        leaves=flowers=0
        for i in range(3):
            stem=instances[f'canna_stem_{i}']
            self.assertEqual(stem,instances[f'canna_blade_{i}'])
            self.assertEqual(stem,instances[f'canna_rib_{i}'])
            tips=instances.get(f'canna_spike_{i}',set())
            self.assertTrue(tips.issubset(stem))
            self.assertEqual(tips,instances.get(f'canna_bloom_{i}',set()))
            self.assertEqual(tips,instances.get(f'canna_lip_{i}',set()))
            leaves+=len(stem)
            flowers+=len(tips)
        self.assertEqual((leaves,flowers),(48,8))

    def test_gallery_arch(self):
        from reconstruction.catalogue import WAYS
        start,end=WAYS[1091010408]['xy']
        ramps=self.data['access']['ramps']
        run=next(i for i,item in enumerate(ramps) if item[0]==start)
        points=[start]
        z=[ramps[run][2]]
        for a,b,lo,hi,width in ramps[run:]:
            self.assertEqual(points[-1],a)
            self.assertAlmostEqual(lo,z[-1])
            points.append(b)
            z.append(hi)
            if b==end:break
        self.assertEqual(points[-1],end)
        self.assertAlmostEqual(z[0],z[-1])
        self.assertGreater(max(z)-z[0],1.)
        # The plan curve and the rise are independent. A straight span
        # with an arch in elevation would fail the following check.
        axis=np.subtract(end,start)
        offset=np.subtract(points,start)@[-axis[1],axis[0]]/np.linalg.norm(axis)
        self.assertGreater(offset.max(),1.)
        self.assertLess(offset.max(),width/2)
        np.testing.assert_allclose(offset,offset[::-1],atol=1e-6)

    def test_clock_plant_clearance(self):
        from reconstruction.bo_ya_access import crossing, BASE, HIGH
        from scipy.spatial.transform import Rotation
        # Conservative bounds on each branch triangle or leaf card. The
        # walk audit ignores cutout plants, which could hide an intrusion.
        arc=np.array(crossing())
        samples=np.vstack([arc,[14.65,49.51]])
        heights=np.linspace(BASE+.068,HIGH+.084,len(arc))
        checked=0
        for node in self.glb['nodes'][1:]:
            if node['extras']['finish'] not in ('leaves','sprays','foliage','bark'):continue
            ext=node.get('extensions',{}).get('EXT_mesh_gpu_instancing')
            if not ext:continue
            attr=ext['attributes']
            x,y,z=self.array(attr['TRANSLATION']).T
            near=(x>-32)&(x<26)&(y>36)&(y<63)
            if not near.any():continue
            attrs=self.glb['meshes'][node['mesh']]['primitives'][0]['attributes']
            local=self.array(attrs['POSITION'])
            rot=Rotation.from_quat(self.array(attr['ROTATION'])[near]).as_matrix()
            scale=self.array(attr['SCALE'])[near]
            origin=self.array(attr['TRANSLATION'])[near]
            pts=(local@(rot*scale[:,None,:]).transpose(0,2,1))+origin[:,None,:]
            triangles=pts.reshape(-1,3,3)
            low=triangles.min(axis=1)
            high=triangles.max(axis=1)
            checked+=len(low)
            for i,(a,b) in enumerate(zip(samples,samples[1:])):
                z1,z2=heights[i],heights[min(i+1,len(arc)-1)]
                xo=(high[:,0]>a[0])&(low[:,0]<b[0])
                zo=(high[:,2]>min(z1,z2)+.035)&(low[:,2]<max(z1,z2)+2.25)
                yo=(high[:,1]>min(a[1],b[1])-1.99)&(low[:,1]<max(a[1],b[1])+1.99)
                hits=xo&yo&zo
                self.assertFalse(hits.any(),(node['name'],i,low[hits][:3]))
        self.assertGreater(checked,10000)

    def test_wooded_walk_clearance(self):
        from reconstruction.arts_walk import centreline
        # The path climbs past the middle of trees rooted below it. A
        # trunk-only check misses branches and cutout leaves at eye level.
        road=centreline()
        checks=0
        for node in self.glb['nodes'][1:]:
            meta=node['extras']
            if meta['site']!='Arts_grove' or '_spreading_' not in meta.get('form',''):continue
            attr=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            points=self.array(attr['TRANSLATION'])
            scale=self.array(attr['SCALE'])
            local=self.array(self.glb['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION'])
            for (x,y,_),(sx,sy,_) in zip(points,scale):
                if x>376:continue
                extent=np.hypot(local[:,0]*sx,local[:,1]*sy).max()
                self.assertGreater(road.distance(Point(x,y))-extent,2.,(meta['form'],x,y))
                checks+=1
        self.assertGreater(checks,100)

    def test_plant_clearance(self):
        trees=self.data['trees']
        self.assertGreater(len(trees),600)
        self.assertTrue({'slim','broad','blossom','palm'}<={t[-1] for t in trees})
        mask=shapely.union_all([shape(q['rings']) for q in BASE['waters']]+
                               [poly for _,_,poly in self.catalogue.values()])
        shapely.prepare(mask)
        x,y=np.asarray([p[:2] for p in trees]).T
        hits=shapely.contains_xy(mask,x,y)
        self.assertEqual(np.sum(hits),0,np.array(trees)[hits][:10])

    def test_glb_structure_and_bounds(self):
        self.assertEqual(struct.unpack_from('<4sII',self.binary),(b'glTF',2,len(self.binary)))
        self.assertEqual(self.data['model']['sha256'],hashlib.sha256(self.binary).hexdigest())
        self.assertEqual(len(self.binary),self.glb['buffers'][0]['byteLength']+self.start)
        self.assertEqual(self.glb['nodes'][0]['children'],list(range(1,len(self.glb['nodes']))))
        self.assertTrue(np.allclose(self.glb['nodes'][0]['rotation'],[-math.sqrt(.5),0,0,math.sqrt(.5)]))
        for i,attr in enumerate(self.glb['accessors']):
            a=self.array(i)
            self.assertTrue(np.isfinite(a).all())
            self.assertTrue(np.allclose(a.min(0),attr['min']) and np.allclose(a.max(0),attr['max']))
        for mesh in self.glb['meshes']:
            attrs=mesh['primitives'][0]['attributes']
            p,n=self.array(attrs['POSITION']),self.array(attrs['NORMAL'])
            self.assertTrue(len(p)>0 and len(p)%3==0 and len(n)==len(p))
            self.assertTrue(np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4))
        seen=set()
        for node in self.glb['nodes'][1:]:
            meta=node['extras']
            seen.add(meta['site'])
            self.assertEqual(meta['scene_version'],VERSION)
            self.assertIs(meta['is_surveyed'],False)
            self.assertIs(meta['bird_glass_denominator'],False)
            if 'extensions' not in node:continue
            attrs=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            p,r,s,c=[self.array(attrs[k]) for k in ('TRANSLATION','ROTATION','SCALE','_COLOR_0')]
            self.assertEqual(len({len(p),len(r),len(s),len(c)}),1)
            self.assertTrue(np.allclose(np.linalg.norm(r,axis=1),1,atol=1e-5))
            self.assertTrue((s>0).all() and (c>=0).all() and (c<=1).all())
            if meta['site'] in self.catalogue:
                self.assertLessEqual(p[:,2].max(),self.data['sites'][meta['site']]['xyz'][2]+5,node['name'])
        self.assertTrue(set(self.catalogue)<=seen)
        self.assertEqual(self.data['coverage']['measuredPanes'],0)

if __name__=='__main__':
    unittest.main()
