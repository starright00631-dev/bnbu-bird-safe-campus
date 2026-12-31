import * as THREE from 'three'
import {location} from './study-math.js'

const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z)
const world=p=>V(p.x,p.z,-p.y)
const up=V(0,1,0)
const paint=color=>new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide,depthWrite:true})
const unitSphere=new THREE.SphereGeometry(1,14,10)
const cylinder=new THREE.CylinderGeometry(1,1,1,8)
const tip=new THREE.ConeGeometry(1,1,10)
const plus=(a,b,length)=>a.clone().addScaledVector(b,length)

// An illustrative bird about 39 cm across. The path solver uses a point,
// not the silhouette or an inferred species, body size or wingspan.
function makeBird(){
  const body=new THREE.Group(),wings=[]
  const ink=paint(0x102a40),sea=paint(0x20bfb5),white=paint(0xf4f6ee),gold=paint(0xffbd49)
  function part(parent,shape,material,pos,scale){
    const m=new THREE.Mesh(shape,material)
    m.position.set(...pos);m.scale.set(...scale);parent.add(m)
    return m
  }
  part(body,unitSphere,ink,[0,0,0],[.036,.039,.096])
  part(body,unitSphere,white,[0,-.015,.017],[.034,.029,.079])
  part(body,unitSphere,sea,[0,.024,.064],[.033,.032,.039])
  part(body,tip,gold,[0,.018,.109],[.013,.038,.009]).rotation.x=Math.PI/2
  for(const sign of [-1,1]){
    part(body,unitSphere,ink,[.028*sign,.028,.078],[.005,.005,.005])
    part(body,unitSphere,ink,[.016*sign,0,-.108],[.017,.007,.051]).rotation.y=-.24*sign
    const wing=new THREE.Group()
    wing.position.set(sign*.018,.012,.018)
    wing.scale.x=sign
    body.add(wing);wings.push(wing)
    // The outer primaries sweep aft from the wrist.
    const sections=[[0,.002,.034,-.061],[.052,.016,.047,-.052],
      [.108,.023,.03,-.042],[.151,.012,-.005,-.051],[.183,-.001,-.056,-.059]]
    for(let i=1;i<sections.length;i++){
      const [x,y,z,w]=sections[i-1],[a,b,c,d]=sections[i]
      const g=new THREE.BufferGeometry()
      g.setAttribute('position',new THREE.Float32BufferAttribute([x,y,z,a,b,c,a,b,d,x,y,z,a,b,d,x,y,w],3))
      wing.add(new THREE.Mesh(g,[null,sea,ink,white,ink][i]))
    }
  }
  body.userData.stroke=t=>wings.forEach((wing,i)=>wing.rotation.z=(i?1:-1)*(.15+Math.sin(t*28)*.48))
  return body
}

export function studyVisual(engine,cast){
  const overlay=new THREE.Group(),bird=makeBird()
  const colors={edge:0xfff4b8,frame:0xf6a421,path:0x1ee1de,in:0xffc139,out:0xff7635,stop:0xfaffff}
  const materials=Object.fromEntries(Object.entries(colors).map(([n,c])=>[n,paint(c)]))
  // Frames and louvers project in front of the pane. Draw the outline
  // as a guide over these edges, without writing it into the depth map.
  for(const m of [materials.edge,materials.frame]){
    m.transparent=true
    m.depthWrite=m.depthTest=false
    m.opacity=.93
  }
  const lines=[]
  let used=0,pathEnd=null,pathStart=null
  engine.scene.add(overlay)
  overlay.name='Window study guides'
  overlay.visible=false
  overlay.add(bird)
  function mesh(shape,style){
    const m=lines[used]??=new THREE.Mesh(shape,materials[style])
    if(!m.parent)overlay.add(m)
    m.geometry=shape
    m.material=materials[style]
    m.visible=true
    m.renderOrder=style==='edge'?7:style==='frame'?6:4
    used++
    return m
  }
  function segment(a,b,r,style,shape=cylinder){
    const axis=b.clone().sub(a)
    const length=axis.length()
    if(length<.001)return
    const m=mesh(shape,style)
    m.position.lerpVectors(a,b,.5)
    m.scale.set(r,length,r)
    m.quaternion.setFromUnitVectors(up,axis.normalize())
  }
  function arrow(start,end,style){
    const d=start.distanceTo(end),dir=end.clone().sub(start).normalize()
    const a=plus(start,dir,d*.57),b=plus(a,dir,Math.min(.28,d*.31))
    segment(start,end,.014,style)
    segment(a,b,.072,style,tip)
  }
  function move(fraction,seconds=0){
    bird.position.lerpVectors(pathStart,pathEnd,fraction)
    bird.userData.stroke(seconds)
  }
  function update(pane,result,sun,light,settings,viewMode,eye,reflectOnly){
    used=0
    const {width:w,height:h,normal}=pane
    const c=world(pane.center),n=world(normal)
    const info=viewMode==='context'&&settings.guides
    if(viewMode!=='inspect'&&settings.guides){
      const corner=(x,z)=>plus(world(location(pane,x*w*.5,z*h*.5)),n,.022)
      const unit=viewMode==='eye'?Math.min(.015,eye.distanceTo(pane.center)*.0035):
        Math.max(.017,Math.min(.024,w*.021))
      for(const s of [-1,1]){
        segment(corner(s,-1),corner(s,1),unit,'frame')
        segment(corner(-1,s),corner(1,s),unit,'frame')
        for(const a of [-1,1]){
          const p=corner(s,a)
          segment(p,corner(s*.62,a),unit*1.7,'edge')
          segment(p,corner(s,a*(1-.38*Math.min(1,w/h))),unit*1.7,'edge')
        }
      }
    }
    bird.visible=info&&!!result
    if(info&&result){
      pathEnd=world(result.point)
      pathStart=world(result.eye)
      const len=pathEnd.distanceTo(pathStart)
      const parts=Math.max(1,Math.ceil(len/.35))
      for(let i=0;i<parts;i++){
        segment(pathStart.clone().lerp(pathEnd,i/parts),pathStart.clone().lerp(pathEnd,(i+.61)/parts),.016,'path')
      }
      mesh(unitSphere,'stop').scale.setScalar(.065)
      lines[used-1].position.copy(pathEnd)
      mesh(unitSphere,'path').scale.setScalar(.038)
      lines[used-1].position.copy(pathStart)
      bird.position.copy(pathStart)
      bird.lookAt(pathEnd)
      move(0)
    }
    if(info&&light?.state==='sun'){
      const length=Math.min(5.7,Math.max(2.1,settings.distance*.61))
      arrow(plus(c,world(sun.direction),length),c,'in')
      const stop=cast(pane.center,light.reflected,length)
      const distance=stop?stop.distance:length
      if(distance>.025)arrow(c,plus(c,world(light.reflected),distance),'out')
    }
    for(let j=used;j<lines.length;j++)lines[j].visible=false
    engine.setStudy({normal:n,center:c,up:world(pane.up),right:world(pane.right),half:[w/2,h/2],
                     dots:settings.dots,solar:world(sun.direction),overlay,reflectOnly})
  }
  function hide(){
    overlay.visible=false
    engine.setStudy(null)
  }
  return {update,move,hide}
}
