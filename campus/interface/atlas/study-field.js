// Build on first opt-in, using the generator's local grid axes (E, N, up).
// This index is independent of camera LOD, so zooming cannot remove a
// mullion from a flight path. Geometry stays in the existing GLB buffers.
import {Vector3,Ray} from 'three'
import {LIMIT,location} from './study-math.js'

const point=(x=0,y=0,z=0)=>new Vector3(x,y,z)
const CELL=7, PAD=.0003, NEAR=.003
const cell=x=>Math.floor(x/CELL)
const key=(x,y,z)=>(z*512+y)*512+x
const plants=new Set(['leaves','forest','palm','bark','sprays','foliage','meadow','turf'])
// Label the model part that actually stopped a ray. Stems and stakes
// have a different signature from foliage. The ground material also
// covers planted roofs, so it does not establish the presence of grass.
export function plantLayer({form,finish}){
  if(finish==='meadow'||finish==='turf'||['sward','grass','tuft'].includes(form))return 'ground'
  if(finish==='bark')return 'wood'
  if(form?.startsWith('canna_'))return /^canna_(lip|bloom)_/.test(form)?'flowers':'shrubs'
  if(['floret','petals','daisy'].includes(form))return 'flowers'
  if(['flush','lily','bush','herb','hedge','clipped','blossoms'].includes(form))return 'shrubs'
  return 'canopy'
}

const activeSites=new Set(['V16','LRC','T29','T29_SSAC_PODIUM','T8','Podium_garden','T8_approach','Teaching_terrace'])

// Only these outward surfaces are selectable. A model identifier never
// confers a pane registry ID. Short sloping sections are individual inserts.
// Physical anchors in local model metres keep the starting panes stable
// when another wing gains extra windows. Only these areas enter the lab.
export const studySites={V16:'artsSide',LRC:'lake',T8:'teaching',T29:'block',T29_SSAC_PODIUM:'deck'}
const anchors={
  artsSide:[303.85,88.71,18.85],artsEnd:[305.4,115.47,15.07],
  lake:[190.68,-72.46,14.73],court:[189.26,-49.73,7.38],stair:[176.57,-86.90,21.08],roof:[145.45,-73.42,21.08],
  deck:[-14.91,46.97,7.49],landing:[-17.41,36.99,7.90],
  teaching:[31.76,60.70,14.47],block:[-29.44,61.90,15.83],base:[-18.44,51.01,1.20]
}
export function startPane(field,id){
  const anchor=point(...anchors[id])
  return field.zones[id].reduce((a,b)=>b.center.distanceToSquared(anchor)<a.center.distanceToSquared(anchor)?b:a)
}

// Chosen by sight in the reconstructed scene. Resolve the glass by its
// physical centre, so changing the sort order cannot change the example.
// A new mesh with a missing pane must not silently demonstrate a neighbour.
const plantViews={
  arts:['V16/artsSide/297237/62681/15095',-36,18,8],
  lrc:['LRC/lake/204865/-71153/2330',-37.1,-2,20],
  link:['T29_SSAC_PODIUM/deck/-1208/47268/6129',0,30,8]
}
export function plantExample(field,district){
  const [id,angle,pitch,distance]=plantViews[district]
  const pane=field.zones[id.split('/')[1]]?.find(p=>p.id===id)
  return pane&&{pane,approach:{angle,pitch,distance,steer:0}}
}

export const zones={
  artsSide:['arts','Lawn side','面向草坪'],
  artsEnd:['arts','Woodland end','靠近林缘'],
  lake:['lrc','Lake façade','临湖立面'],
  court:['lrc','Teaching court','教学庭院侧'],
  stair:['lrc','Stair side','台阶侧'],
  roof:['lrc','Roof garden side','屋顶花园侧'],
  deck:['link','Bridge glass','连桥玻璃护栏'],
  landing:['link','Platform edge','平台边缘'],
  teaching:['link','T8 windows','T8 窗户'],
  block:['link','T29 windows','T29 窗户'],
  base:['link','Below the platform','平台下方']
}
function zoneOf(site,finish,x,y,z,n,w,h){
  if(finish==='glass'){
    if(w<.28||h<.38)return
    if(site==='V16'){
      // Exclude the rear court and the parallel stair tower in the west wing.
      if(n.x>.90&&x-.255*y>275&&y>50)return 'artsSide'
      if(n.y>.92&&y>112&&x>292)return 'artsEnd'
    }else if(site==='LRC'){
      if(n.x>.72&&n.y<.16)return 'lake'
      if(n.y>.47)return 'court'
      if(n.y<-.48)return 'stair'
      return 'roof'
    }else if(site==='T29'&&x>-36&&y<88&&(n.x>.8||n.y<-.86))return 'block'
    else if(site==='T8'&&x<46&&y<70&&(n.y<-.78||n.x<-.74))return 'teaching'
    else if(site==='T29_SSAC_PODIUM'&&x>-24&&y>31&&y<69&&n.x>.82)return 'base'
  }
  if(finish==='balustrade'&&w>.55&&h>.58){
    if(site==='T29_SSAC_PODIUM'&&x>-20&&x<9&&y>44&&y<55&&z>5.4)return 'deck'
    if((site==='Podium_garden'||site==='T8_approach'||site==='Teaching_terrace')&&
        x>-24&&x<24&&y>20&&y<73&&z>5.35)return 'landing'
  }
}

function addPanel(catalog,group,m,k,code) {
  const {site,finish}=group
  const x=m[k+12],y=m[k+13],z=m[k+14]
  const right=point(m[k],m[k+1],m[k+2]),up=point(m[k+8],m[k+9],m[k+10])
  const normal=point(-m[k+4],-m[k+5],-m[k+6])
  const width=right.length(),height=up.length(),thickness=normal.length()
  right.normalize();up.normalize();normal.normalize()
  if(Math.abs(normal.z)>.015)return
  const zone=zoneOf(site,finish,x,y,z,normal,width,height)
  if(!zone)return
  if(finish==='balustrade'){
    const flip=zone==='deck'?normal.y*(y-49)<0:normal.x*(x<-10?1:-1)<0
    if(flip){normal.negate();right.negate()}
  }
  const center=point(x,y,z).addScaledVector(normal,.5*thickness)
  const id=[site,zone,...[x,y,z].map(v=>Math.round(v*1000))].join('/')
  catalog.set(code,{site,finish,id,code,center,normal,right,up,width,height,thickness,zone,
      district:zones[zone][0]})
}

// Sample the very same opacity texture as the 3D vegetation shader.
// Intersections through transparent parts of a leaf fan keep travelling.
export function maskFromTexture(texture,cut){
  const img=texture.image
  const {width:w,height:h}=img
  const pixels=img.getContext('2d').getImageData(0,0,w,h).data
  return (u,v)=>{
    const x=Math.max(0,Math.min(w-1,Math.floor(u*w)))
    const y=Math.max(0,Math.min(h-1,Math.floor((texture.flipY?1-v:v)*h)))
    return pixels[(y*w+x)*4+3]>255*cut
  }
}

const a=point(),b=point(),c=point(),hit=point(),ray=new Ray()
function intersectMesh(vertices,mask,from,to,nearest,near=NEAR){
  for(let i=from;i<to;i+=9){
    a.fromArray(vertices,i)
    b.fromArray(vertices,i+3)
    c.fromArray(vertices,i+6)
    if(!ray.intersectTriangle(a,b,c,false,hit))continue
    const t=hit.sub(ray.origin).dot(ray.direction)
    if(t<near||t>=nearest)continue
    if(mask){
      // The first triangle is A-B-C, the second C-D-A. UVs run from
      // the bottom left tip of A to the top right tip of C.
      hit.add(ray.origin).sub(a)
      b.sub(a);c.sub(a)
      const bb=b.dot(b),bc=b.dot(c),cc=c.dot(c),ab=hit.dot(b),ac=hit.dot(c)
      const det=bb*cc-bc*bc
      if(det<1e-16)continue
      const l=(cc*ab-bc*ac)/det,r=(bb*ac-bc*ab)/det
      if(!(i%18===0?mask(l+r,r):mask(1-l-r,1-r)))continue
    }
    nearest=t
  }
  return nearest
}

function testInstance(item,index,origin,direction,nearest){
  const m=item.matrices,k=index*16,inv=item.inverse
  const x=origin.x-m[k+12], y=origin.y-m[k+13], z=origin.z-m[k+14]
  const p=ray.origin,d=ray.direction
  let enter=-Infinity,exit=Infinity
  for(let axis=0;axis<3;axis++){
    const j=k+4*axis, r=inv[index*3+axis]
    const pos=(m[j]*x+m[j+1]*y+m[j+2]*z)*r
    const slope=(m[j]*direction.x+m[j+1]*direction.y+m[j+2]*direction.z)*r
    if(item.box){
      if(Math.abs(slope)<1e-12){
        if(Math.abs(pos)>.5)return nearest
        continue
      }
      const s=(-.5-pos)/slope,t=(.5-pos)/slope
      enter=Math.max(enter,Math.min(s,t));exit=Math.min(exit,Math.max(s,t))
      if(enter>exit||exit<NEAR||enter>=nearest)return nearest
    }else{
      p.setComponent(axis,pos)
      d.setComponent(axis,slope)
    }
  }
  if(item.box)return Math.min(nearest,enter>=NEAR?enter:exit)
  // Work in object space but retain world distances as the ray parameter.
  const len=d.length()
  d.multiplyScalar(1/len)
  const local=intersectMesh(item.v,item.mask,0,item.v.length,nearest*len,NEAR*len)
  if(local>=nearest*len||local/len<NEAR)return nearest
  return local/len
}

export function buildField(objects,masks={}){
  const arrays=[],bins=new Map(),panels=new Map(),oversize=[]
  let count=0
  for(const {o,original} of objects){
    const {site,finish,form}=o.userData
    if(!site||site==='Horizon'||finish==='mark'||finish==='lamp')continue
    const g=original||o.geometry
    // All campus meshes are non-indexed triangle lists in local metres.
    if(g.index||!g.attributes.position.array)throw new Error('Unexpected study geometry')
    const v=g.attributes.position.array
    const matrices=o.isInstancedMesh?o.instanceMatrix.array:null
    const n=matrices?o.count:v.length/9
    const kind=plants.has(finish)?'plants':finish==='water'?'water':
      finish==='glass'||finish==='balustrade'?'glass':'built'
    const mask=finish==='forest'||finish==='leaves'?masks.leaf:finish==='sprays'?masks.spray:null
    const inverse=matrices?new Float32Array(3*n):null
    if(matrices&&!g.boundingBox)g.computeBoundingBox()
    const layer=kind==='plants'?plantLayer(o.userData):null
    arrays.push({site,finish,kind,layer,v,n,mask,inverse,matrices,box:form==='box',start:count,bounds:g.boundingBox})
    count+=n
  }
  const owner=new Uint16Array(count),limits=new Float32Array(count*6),seen=new Uint32Array(count)
  for(let gi=0;gi<arrays.length;gi++){
    const item=arrays[gi],{v,matrices:m,start,bounds,n,inverse}=item
    const select=m&&activeSites.has(item.site)&&item.kind==='glass'&&item.box
    let hx,hy,hz
    if(m){
      hx=Math.max(Math.abs(bounds.min.x),Math.abs(bounds.max.x))
      hy=Math.max(Math.abs(bounds.min.y),Math.abs(bounds.max.y))
      hz=Math.max(Math.abs(bounds.min.z),Math.abs(bounds.max.z))
    }
    for(let i=0;i<n;i++){
      const code=start+i,offset=code*6
      let x0,y0,z0,x1,y1,z1
      if(m){
        const k=i*16
        const x=m[k+12],y=m[k+13],z=m[k+14]
        if(y>370||x< -335||x>610||y< -388)continue
        const dx=Math.abs(m[k])*hx+Math.abs(m[k+4])*hy+Math.abs(m[k+8])*hz
        const dy=Math.abs(m[k+1])*hx+Math.abs(m[k+5])*hy+Math.abs(m[k+9])*hz
        const dz=Math.abs(m[k+2])*hx+Math.abs(m[k+6])*hy+Math.abs(m[k+10])*hz
        x0=x-dx;x1=x+dx;y0=y-dy;y1=y+dy;z0=z-dz;z1=z+dz
        for(let j=0;j<3;j++){
          const p=k+j*4
          inverse[i*3+j]=1/(m[p]**2+m[p+1]**2+m[p+2]**2)
        }
        if(select)addPanel(panels,item,m,k,code)
      }else{
        const j=i*9
        x0=Math.min(v[j],v[j+3],v[j+6]);x1=Math.max(v[j],v[j+3],v[j+6])
        y0=Math.min(v[j+1],v[j+4],v[j+7]);y1=Math.max(v[j+1],v[j+4],v[j+7])
        z0=Math.min(v[j+2],v[j+5],v[j+8]);z1=Math.max(v[j+2],v[j+5],v[j+8])
      }
      if(y0>316||x0>505||x1< -231||y1< -310)continue
      owner[code]=gi
      limits[offset]=x0-PAD;limits[offset+1]=y0-PAD;limits[offset+2]=z0-PAD
      limits[offset+3]=x1+PAD;limits[offset+4]=y1+PAD;limits[offset+5]=z1+PAD
      const l=cell(x0-PAD),r=cell(x1+PAD),s=cell(y0-PAD),t=cell(y1+PAD),b=cell(z0-PAD),h=cell(z1+PAD)
      if((r-l+1)*(t-s+1)*(h-b+1)>960){oversize.push(code);continue}
      for(let x=l;x<=r;x++)for(let y=s;y<=t;y++)for(let z=b;z<=h;z++){
        const k=key(x,y,z)
        let ids=bins.get(k)
        if(!ids){ids=[];bins.set(k,ids)}
        ids.push(code)
      }
    }
  }
  let ticket=0
  function cast(origin,dir,limit=LIMIT,structuralOnly=false){
    let nearest=Math.min(limit,LIMIT),id=-1
    if(nearest<=NEAR)return null
    if(++ticket>=4294967295){seen.fill(0);ticket=1}
    const x=origin.x,y=origin.y,z=origin.z
    const sx=dir.x<0?-1:1,sy=dir.y<0?-1:1,sz=dir.z<0?-1:1
    const ix=1/(dir.x||1e-14),iy=1/(dir.y||1e-14),iz=1/(dir.z||1e-14)
    function check(ids){
      if(!ids)return
      for(let k=0;k<ids.length;k++){
        const code=ids[k]
        if(seen[code]===ticket)continue
        seen[code]=ticket
        const j=code*6
        const lo=Math.max(NEAR,(limits[j+(sx<0?3:0)]-x)*ix,
          (limits[j+(sy<0?4:1)]-y)*iy,(limits[j+(sz<0?5:2)]-z)*iz)
        if(lo>=nearest||lo>Math.min((limits[j+(sx<0?0:3)]-x)*ix,
            (limits[j+(sy<0?1:4)]-y)*iy,(limits[j+(sz<0?2:5)]-z)*iz))continue
        const item=arrays[owner[code]],i=code-item.start
        if(structuralOnly&&item.kind==='plants')continue
        let d
        if(item.matrices)d=testInstance(item,i,origin,dir,nearest)
        else{
          ray.set(origin,dir)
          d=intersectMesh(item.v,null,i*9,i*9+9,nearest)
        }
        if(d<nearest){nearest=d;id=code}
      }
    }
    check(oversize)
    let gx=cell(x),gy=cell(y),gz=cell(z)
    let tx=((gx+(sx>0?1:0))*CELL-x)*ix,ty=((gy+(sy>0?1:0))*CELL-y)*iy,tz=((gz+(sz>0?1:0))*CELL-z)*iz
    // Amanatides-Woo traversal. Stop at the first cell boundary beyond
    // the nearest surface. A primitive spanning cells is tested once.
    for(let iter=0;iter<64;iter++){
      check(bins.get(key(gx,gy,gz)))
      if(Math.min(tx,ty,tz)>nearest)break
      if(tx<=ty&&tx<=tz){tx+=sx*ix*CELL;gx+=sx}
      else if(ty<=tz){ty+=sy*iy*CELL;gy+=sy}
      else{tz+=sz*iz*CELL;gz+=sz}
    }
    if(id<0)return null
    const {kind,site,finish,layer}=arrays[owner[id]]
    return {code:id,distance:nearest,kind,site,finish,layer}
  }
  // Some elevation assemblies are backed by a second sheet of glass or
  // continue behind a solid plinth. Only list sections for which at least
  // one short perpendicular probe reaches the front. Do not remove any
  // mesh from ray casting. Trees still block real flights and reflections.
  function exposed(p){
    const n=p.normal,back=n.clone().negate()
    const distance=.75
    for(const y of [0,-.21,.21,-.42,.42])for(const x of [0,-.21,.21,-.42,.42]){
      const q=location(p,x*p.width,y*p.height)
      if(cast(q,n,distance,true))continue
      const hit=cast(q.addScaledVector(n,distance),back,distance+.01,true)
      if(hit?.code===p.code&&Math.abs(hit.distance-distance)<.002)return true
    }
    return false
  }
  const zonesById={},legacy={}
  const candidates=panels.size
  for(const p of panels.values())(zonesById[p.zone]??=[]).push(p)
  for(const items of Object.values(zonesById)){
    const horizontal=items[0].right
    items.sort((a,b)=>Math.round(a.center.z*4)-Math.round(b.center.z*4)
      ||a.center.dot(horizontal)-b.center.dot(horizontal))
    const name=items[0].zone
    legacy[name]=items
    const exposedItems=items.filter(p=>{
      if(exposed(p))return true
      panels.delete(p.code)
      return false
    })
    exposedItems.forEach((p,i)=>p.index=i)
    zonesById[name]=exposedItems
  }
  return {panels,zones:zonesById,legacy,cast,candidates}
}
