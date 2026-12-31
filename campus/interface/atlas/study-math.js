// Coordinates here are local UTM easting, northing and up in metres.
// All times are civil time in Zhuhai. No synthetic observation is generated.
import {Vector3} from 'three'

const rad=Math.PI/180, turn=Math.PI*2
const cos=Math.cos, sin=Math.sin
const bounded=x=>Math.min(1,Math.max(-1,x))
const deg=v=>Math.acos(bounded(v))/rad
const vec=(...v)=>new Vector3(...v)
export const SITE={latitude:22.35314,longitude:113.51566,meridianConvergence:.9573,utcOffset:8}
export const GLASS={air:1,glass:1.52}
export const MARKER={diameter:.006,pitch:.05}
export const MARK_FRACTION=Math.PI*(MARKER.diameter/(2*MARKER.pitch))**2
export const LIMIT=180
export const solarRadius=.266

// NOAA fractional year approximation, matching birdglass/solar.py.
// Use the UTC day index only once. Permit the previous UTC calendar year.
export function solar(date,minutes) {
  if(!/^\d{4}-\d\d-\d\d$/.test(date)||!Number.isFinite(minutes)||minutes<0||minutes>=1440)
    throw new Error('Invalid local date or time')
  const day=Date.parse(date+'T00:00:00Z')
  if(!Number.isFinite(day)||new Date(day).toISOString().slice(0,10)!==date)
    throw new Error('Invalid calendar day')
  const utc=new Date(day+(minutes-60*SITE.utcOffset)*60000)
  const year=utc.getUTCFullYear(), start=Date.UTC(year,0,1)
  const days=(Date.UTC(year+1,0,1)-start)/86400000
  const g=turn*((utc-start)/86400000-.5)/days
  const eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
  const d=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
  const h=((minutes-60*SITE.utcOffset+eq+4*SITE.longitude)/4-180)*rad
  const lat=SITE.latitude*rad
  const e=-cos(d)*sin(h), n=cos(lat)*sin(d)-sin(lat)*cos(d)*cos(h)
  const z=sin(lat)*sin(d)+cos(lat)*cos(d)*cos(h)
  const a=SITE.meridianConvergence*rad
  const direction=vec(e*cos(a)-n*sin(a),e*sin(a)+n*cos(a),z).normalize()
  return {direction,altitude:Math.asin(bounded(z))/rad,azimuth:(Math.atan2(e,n)/rad+360)%360,
          utc:utc.toISOString(),daylight:z>0}
}

// Unpolarised power reflection at one ideal dielectric interface.
// No measured coating, second surface, absorption or spectral calibration.
export function fresnel(mu,ior=GLASS.glass) {
  if(!Number.isFinite(mu)||!Number.isFinite(ior)||ior<1)throw new Error('Invalid optical parameters')
  if(ior===1)return 0
  const a=Math.abs(bounded(mu)), b=Math.sqrt(1-(1-a*a)/(ior*ior))
  const rs=(a-ior*b)/(a+ior*b),rp=(ior*a-b)/(ior*a+b)
  return (rs*rs+rp*rp)/2
}

// Both source and observer vectors point away from the glass.
export function specular(source,n) {
  return n.clone().multiplyScalar(2*source.dot(n)).sub(source).normalize()
}

export function location(pane,x=0,z=0){
  return pane.center.clone().addScaledVector(pane.right,x).addScaledVector(pane.up,z)
}
export function finiteMirror(pane,eye,source) {
  const {normal:n,center:c,right,up,width,height}=pane
  const front=eye.clone().sub(c).dot(n),mu=source.dot(n)
  if(front<=0||mu<1e-7)return null
  const spot=eye.clone().addScaledVector(specular(source,n),-front/mu)
  const rel=spot.clone().sub(c)
  const x=rel.dot(right),z=rel.dot(up)
  return {point:spot,x,z,inside:Math.abs(x)<=width/2 && Math.abs(z)<=height/2}
}

// The virtual bird aims for the middle of the chosen surface by default.
// Yaw steers the heading independently, without moving the starting point.
export function flight(pane,settings){
  const {angle,pitch,distance,speed,steer}=settings
  if(![angle,pitch,distance,speed,steer].every(Number.isFinite)||distance<=0||speed<=0||
     Math.abs(angle)>=90||Math.abs(pitch)>=90)throw new Error('Invalid flight')
  const bearing=angle*rad, tilt=pitch*rad
  // Keep heading relative to the horizon even for pitched bridge inserts.
  const n=pane.normal
  const outward=vec(n.x*cos(bearing)-n.y*sin(bearing),n.y*cos(bearing)+n.x*sin(bearing),0)
      .normalize().multiplyScalar(cos(tilt))
  outward.z=sin(tilt)
  const eye=pane.center.clone().addScaledVector(outward,distance)
  const heading=outward.clone().negate().applyAxisAngle(vec(0,0,1),steer*rad)
  const second=heading.dot(pane.normal)
  const toPlane=second<-.0001?-distance*outward.dot(pane.normal)/second:Infinity
  const max=Math.min(distance+8,Number.isFinite(toPlane)?toPlane+2:distance+8)
  return {outward,eye,heading,toPlane,max}
}

export function runFlight(pane,settings,cast){
  const f=flight(pane,settings)
  const hit=cast(f.eye,f.heading,f.max)
  const same=!!hit && hit.code===pane.code && Math.abs(hit.distance-f.toPlane)<.018
  const kind=!hit?'clear':same?'selected':hit.kind==='glass'?'otherGlass':
             hit.kind==='plants'?'plants':'obstacle'
  const meters=hit?hit.distance:f.max
  return {...f,kind,meters,point:f.eye.clone().addScaledVector(f.heading,meters),
          time:meters/settings.speed,first:hit?.site||null,finish:hit?.finish||null}
}

export function exposure(pane,eye,sun,cast){
  const view=eye.clone().sub(pane.center).normalize()
  const n=pane.normal,mu=sun.direction.dot(n),eyeCos=view.dot(n)
  const sunSide=sun.daylight&&mu>1e-6
  const obstruction=sunSide?cast(pane.center,sun.direction,LIMIT):null
  const spec=specular(sun.direction,n)
  const spot=sunSide?finiteMirror(pane,eye,sun.direction):null
  let glintPoint=null
  // Trace centre and eight points on the apparent solar disc, both legs,
  // rejecting rays outside the finite pane or behind another surface.
  if(sunSide&&eyeCos>0){
    const side=vec(-sun.direction.y,sun.direction.x,0).normalize()
    const top=vec().crossVectors(sun.direction,side)
    for(let k=0;k<=8;k++){
      const a=k*turn/8,delta=k?Math.tan(rad*solarRadius):0
      const s=sun.direction.clone().addScaledVector(side,delta*cos(a)).addScaledVector(top,delta*sin(a)).normalize()
      if(s.z<=0)continue
      const m=finiteMirror(pane,eye,s)
      if(!m?.inside||cast(m.point,s,LIMIT))continue
      const back=eye.clone().sub(m.point)
      if(!cast(m.point,back.clone().normalize(),back.length()-.006)){
        glintPoint=m.point
        break
      }
    }
  }
  return {state:!sun.daylight?'night':!sunSide?'behind':obstruction?'shade':'sun',
    blocker:obstruction?.site||null,reflected:spec,mu,
    incidence:sunSide?deg(mu):null,solarReflectance:sunSide?fresnel(mu):null,
    eyeAngle:deg(eyeCos),eyeReflectance:fresnel(eyeCos),
    mismatch:sunSide?deg(view.dot(spec)):null,glint:!!glintPoint,glintPoint,spot,
    // Fraction relative to direct normal irradiance at this single point.
    direct:sunSide&&!obstruction?mu*fresnel(mu):0}
}

// A regular grid on this pane only. A first-leg blocker stays in its
// own category. A miss means open within the trace radius, never proof
// of clear sky. The proportions refer to surface samples, not bird vision.
export function mirrorSamples(pane,eye,cast,cols=14,rows=20){
  const counts={plants:0,open:0,water:0,built:0,hidden:0}
  const cells=[],layers=[]
  const plantCounts={canopy:0,shrubs:0,flowers:0,ground:0,wood:0}
  let sum=0
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
    const q=location(pane,((i+.5)/cols-.5)*pane.width,(.5-(j+.5)/rows)*pane.height)
    const toward=eye.clone().sub(q),length=toward.length()
    toward.normalize()
    let kind='hidden',layer=null
    if(toward.dot(pane.normal)>0 && !cast(q,toward,length-.004)){
      const hit=cast(q,specular(toward,pane.normal),LIMIT)
      kind=!hit?'open':hit.kind==='plants'?'plants':hit.kind==='water'?'water':'built'
      if(kind==='plants'){
        layer=hit.layer??'canopy'
        plantCounts[layer]++
      }
      sum+=fresnel(toward.dot(pane.normal))
    }
    counts[kind]++
    cells.push(kind)
    layers.push(layer)
  }
  const total=cols*rows,visible=total-counts.hidden
  return {cols,rows,total,visible,counts,cells,layers,plantCounts,visibleReflectance:visible?sum/visible:null}
}

export const DAY={from:300,to:1200,step:5}
export function traceDay(pane,date,cast){
  const trace=[]
  for(let minute=DAY.from;minute<=DAY.to;minute+=DAY.step){
    const sun=solar(date,minute)
    const state=!sun.daylight?'night':sun.direction.dot(pane.normal)<=1e-6?'behind':
        cast(pane.center,sun.direction,LIMIT)?'shade':'sun'
    trace.push({minute,state})
  }
  return trace
}

// This is an inverse optics demonstration. It deliberately places a
// viewpoint in a beam. It estimates neither exposure rates nor behaviour.
export function glintExample(pane,s,trace,cast,allowed){
  const n=pane.normal
  const candidates=trace.filter(t=>t.state==='sun')
      .sort((a,b)=>Math.abs(a.minute-s.minute)-Math.abs(b.minute-s.minute))
  for(const {minute} of candidates){
    const sun=solar(s.date,minute)
    const v=specular(sun.direction,n)
    const angle=Math.round(Math.atan2(v.y*n.x-v.x*n.y,v.dot(n))/rad*10)/10
    const pitch=Math.round(Math.asin(bounded(v.z))/rad*10)/10
    if(Math.abs(angle)>75||Math.abs(pitch)>65)continue
    for(let distance=s.distance;distance>=2;distance--){
      const test={...s,minute,angle,pitch,distance,steer:0}
      const f=runFlight(pane,test,cast)
      if(f.kind==='selected'&&allowed(f.eye)&&exposure(pane,f.eye,sun,cast).glint)return test
    }
  }
  return null
}

// Adjacent paths all start at the same point. A deflection that misses
// the chosen pane can still lead to neighbouring glass or a solid object.
export function sweep(pane,settings,cast){
  return Array.from({length:25},(_,i)=>{
    const steer=(i-12)*2
    const {kind,meters,first,finish}=runFlight(pane,{...settings,steer},cast)
    return {steer,kind,meters,first,finish}
  })
}

// A deliberately selected clear approach, never part of automatic pane
// selection. Try the existing line first, then move closer and vary it.
// A blocked trial remains intact until the user asks for this alternative.
export function clearApproach(pane,s,cast,allowed){
  const distances=[...new Set([s.distance,6,4,2,10,16])]
  const directions=[[s.angle,s.pitch],[0,0],[0,15],[0,-15],[0,35],[0,-35],
    ...[-30,30,-55,55].flatMap(a=>[0,20,-20].map(p=>[a,p]))]
  for(const [angle,pitch] of directions)for(const distance of distances){
    const alt={...s,angle,pitch,distance,steer:0}
    const f=runFlight(pane,alt,cast)
    if(f.kind==='selected'&&allowed(f.eye))return alt
  }
  return null
}

// Hold the eye fixed as the sun moves. A shaded centre can still have
// a glint near the edge, so do not drop those time steps.
export function glintTimes(pane,date,eye,trace,cast){
  const times=[]
  for(const {minute,state} of trace){
    if(state!=='sun'&&state!=='shade')continue
    const sun=solar(date,minute)
    if(exposure(pane,eye,sun,cast).glint)times.push(minute)
  }
  return times
}
