import {Vector3} from 'three'
import {location} from './study-math.js'

const up=new Vector3(0,0,1)
const maxFov=77
const degrees=360/Math.PI

// Work in the same local metres as the optical model. Fit a perspective
// frustum to the bird, path end and all four corners, with margins for
// the HUD. This also handles a tall or narrow split-screen viewport.
export function sceneView(pane,result,aspect,cast) {
  const {center:c,normal:n,width,height}=pane
  const eye=result?.eye??c.clone().addScaledVector(n,3)
  const end=result?.point??c
  const lateral=new Vector3(-n.y,n.x,0)
  const length=c.distanceTo(eye)
  const side=eye.clone().sub(c).dot(lateral)>.01?-1:1
  const points=[eye,end]
  for(const x of [-.5,.5])for(const y of [-.5,.5])points.push(location(pane,width*x,height*y))
  const target=c.clone().lerp(eye,.43).lerp(end,.08)
  const size=Math.max(4.8,height*1.65,length*1.02)
  const test=(from,to)=>{
    const dir=to.clone().sub(from),d=dir.length()
    if(d<.02)return 1
    const hit=cast(from,dir.normalize(),d-.02)
    return hit?Math.min(1,hit.distance/d):1
  }
  let best=-Infinity,view
  for(const [s,z] of [[.78,.29],[-.78,.29],[.63,.43],[-.63,.43],
      [.5,.2],[-.5,.2],[.23,.12],[-.23,.12],[0,.04]]){
    const base=c.clone().addScaledVector(n,size*Math.sqrt(1-s*s)).addScaledVector(lateral,size*s*side)
    base.z+=size*z
    const forward=target.clone().sub(base).normalize()
    const right=forward.clone().cross(up).normalize()
    const top=right.clone().cross(forward)
    const origin=base.clone()
    // Move backwards only as far as necessary to keep the composition
    // within the maximum field of view. Never crop the launch point.
    const projected=points.map((p,i)=>{
      const d=p.clone().sub(base)
      const pad=i===0?.23:.06
      return [Math.max((Math.abs(d.dot(right))+pad)/(.83*aspect),
        (Math.abs(d.dot(top))+pad)/.62),d.dot(forward)]
    })
    const back=Math.max(0,...projected.map(([span,depth])=>span/Math.tan(maxFov/degrees)-depth))
    origin.addScaledVector(forward,-back)
    const fov=Math.max(39,Math.atan(Math.max(...projected.map(([span,d])=>span/(d+back))))*degrees)
    const visible=test(c,origin),start=test(eye,origin)
    const score=visible*3+start+Math.abs(s)*.28
    if(score>best){view=[...origin.toArray(),...target.toArray(),fov];best=score}
    if(visible===1&&start===1)break
  }
  return view
}
