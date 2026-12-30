import * as THREE from 'three'
import {detailScale} from './lens.js'

// One full-size view and a pair of half-resolution views fit in the
// same framebuffer. Two adjacent façades should never share a horizon.
export const paneTiles = [[0,0,2/3,1],[2/3,0,1/3,.5],[2/3,.5,1/3,.5]]

// A whole wall of windows can share a virtual camera, including the sections
// hidden by mullions. Work in world metres, after applying the glTF Z-up root.
export function windowBanks(meshes) {
  const matrix = new THREE.Matrix4()
  const point = new THREE.Vector3()
  const normal = new THREE.Vector3()
  const banks = new Map()
  for (const {o,site,flat,structure} of meshes) {
    if(!flat || !structure)continue
    for(let i=0;i<o.count;i++) {
      o.getMatrixAt(i,matrix)
      matrix.premultiply(o.matrixWorld)
      const e=matrix.elements
      // Each authored pane is a box. Its outward surface faces local -Y.
      if(Math.abs(e[5])>.03)continue
      normal.set(-e[4],-e[5],-e[6])
      if(normal.lengthSq()<.000001)continue
      point.setFromMatrixPosition(matrix).addScaledVector(normal,.5)
      normal.normalize()
      const offset=point.dot(normal)
      const key=[site,Math.round(normal.x*500),Math.round(normal.z*500),Math.round(offset*4)].join('/')
      let b=banks.get(key)
      if(!b){
        b={site,normal:normal.clone(),distance:offset,weight:0,center:new THREE.Vector3(),
          bounds:new THREE.Box3()}
        banks.set(key,b)
      }
      const area=Math.hypot(e[0],e[1],e[2])*Math.hypot(e[8],e[9],e[10])
      b.bounds.expandByPoint(point)
      b.center.addScaledVector(point,area)
      b.weight+=area
    }
  }
  const available=[]
  for(const b of banks.values()){
    if(b.weight<6)continue
    b.center.divideScalar(b.weight)
    b.bounds.expandByScalar(2)
    available.push(b)
  }
  const clip = new THREE.Vector3()
  const sight = new THREE.Vector3()
  return function front(camera,frustum,data,plans,count=1) {
    const scale=detailScale(camera.fov)
    const threshold=.009/(scale*scale)
    const hits=[]
    for(const b of available) {
      if(!plans && data.sites[b.site].status==='design')continue
      const height=b.normal.dot(camera.position)-b.distance
      if(height<.25||height>Math.min(357,130*scale)||!frustum.intersectsBox(b.bounds))continue
      clip.copy(b.center).project(camera)
      sight.copy(b.center).sub(camera.position)
      const d2=Math.max(16,sight.lengthSq())
      const near=b.bounds.distanceToPoint(camera.position)
      const attenuation=1/(1+.39*Math.min(9,clip.x*clip.x+clip.y*clip.y))
      const pick=b.weight*(height/Math.sqrt(d2))*attenuation/(.7*near*near+.3*d2)
      if(pick>threshold)hits.push({b,pick})
    }
    hits.sort((a,b)=>b.pick-a.pick)
    if(count===1)return hits[0]?.b
    const selected=[]
    for(const {b,pick} of hits){
      if(selected.length===count||pick<threshold*1.67&&selected.length>0)break
      if(!selected.some(s=>s.normal.dot(b.normal)>.99997 && Math.abs(s.distance-b.distance)<.49))
        selected.push(b)
    }
    return selected
  }
}

// Reflect the eye, view direction and up vector in the same plane. Computing
// texture coordinates with this camera's matrix also handles oblique panes.
export function reflectEye(camera,reflection,normal,distance,projection) {
  reflection.copy(camera)
  const delta=normal.dot(camera.position)-distance
  reflection.position.addScaledVector(normal,-2*delta)
  const forward=camera.getWorldDirection(new THREE.Vector3()).reflect(normal)
  reflection.up.setFromMatrixColumn(camera.matrixWorld,1).reflect(normal)
  reflection.lookAt(forward.add(reflection.position))
  reflection.updateMatrixWorld()
  projection.multiplyMatrices(reflection.projectionMatrix,reflection.matrixWorldInverse)
}
