import {SITE,GLASS,MARKER,MARK_FRACTION,LIMIT,DAY,solar,exposure,runFlight,sweep,mirrorSamples,traceDay,glintTimes} from './study-math.js'
import {inside} from './ground.js'

const previousFormat='bnbu-window-simulation/1'
export const trialFormat='bnbu-window-simulation/2'
export const defaults=Object.freeze({angle:0,pitch:6,steer:0,distance:8,speed:8,
  minute:525,date:'2026-10-10',dots:false,guides:true})
export const limits={
  angle:[-75,75,.1,'°'],pitch:[-65,55,.1,'°'],distance:[2,20,1,' m'],speed:[2,20,.5,' m/s'],
  steer:[-24,24,1,'°'],minute:[DAY.from,DAY.to,DAY.step,'']
}

export function launchTest(data,ground){
  const solids=data.solids.filter(([id])=>data.sites[id]?.status!=='design')
  return ({x,y,z})=>z>Math.max(.14,ground.height(x,y))+.1&&
      !solids.some(([,bottom,top,ring,holes])=>z>=bottom&&z<=top&&inside(x,y,ring)&&!holes?.some(h=>inside(x,y,h)))
}

// Reflect the same 280 samples from three actual points along the tested
// segment. Never sample beyond the first contact, or behind the selected
// pane after a miss. Each spot keeps its own viewpoint and sun test.
function sightPoints(pane,f,cast,samples){
  const spots=[{fraction:0,eye:f.eye,samples}]
  for(const fraction of [.5,.9]){
    const eye=f.eye.clone().lerp(f.point,fraction)
    if(f.meters*(1-fraction)<.18||eye.clone().sub(pane.center).dot(pane.normal)<.22)continue
    spots.push({fraction,eye,samples:mirrorSamples(pane,eye,cast)})
  }
  return spots
}

// The daily search depends on time of year and the starting location.
// Steering changes the later views. Speed only changes elapsed time.
export function trialModel(field,allowed){
  let dayKey,trace,eyeKey,samples,paths,whenKey,times,lineKey,spots
  return (pane,s)=>{
    const sun=solar(s.date,s.minute)
    const day=pane.id+' '+s.date
    if(day!==dayKey){
      trace=traceDay(pane,s.date,field.cast)
      dayKey=day
    }
    const f=runFlight(pane,s,field.cast)
    const light=exposure(pane,f.eye,sun,field.cast)
    if(!allowed(f.eye))return {sun,trace,light,result:null,paths:[],samples:null,times:[],views:[]}
    const key=[pane.id,s.angle,s.pitch,s.distance].join(',')
    if(eyeKey!==key){
      samples=mirrorSamples(pane,f.eye,field.cast)
      paths=sweep(pane,s,field.cast)
      eyeKey=key
    }
    const when=key+' '+s.date
    if(whenKey!==when){
      times=glintTimes(pane,s.date,f.eye,trace,field.cast)
      whenKey=when
    }
    const line=key+' '+s.steer
    if(lineKey!==line){
      spots=sightPoints(pane,f,field.cast,samples)
      lineKey=line
    }
    const views=spots.map(({fraction,eye,samples})=>{
      const {glint,glintPoint}=fraction===0?light:exposure(pane,eye,sun,field.cast)
      return {fraction,eye,samples,seconds:fraction*f.time,meters:fraction*f.meters,glint,glintPoint}
    })
    return {sun,trace,light,result:f,paths,samples,times,views}
  }
}

export function record(pane,settings,trial){
  const {result:r,sun,light:l,trace,paths,samples}=trial
  if(!r)throw new Error('Invalid launch position')
  return {
    pane:{id:pane.id,site:pane.site,zone:pane.zone,number:pane.index+1,material:pane.finish,
        center:pane.center.toArray(),normal:pane.normal.toArray(),right:pane.right.toArray(),up:pane.up.toArray(),
        widthM:pane.width,heightM:pane.height},
    settings:{...settings},
    flight:{start:r.eye.toArray(),heading:r.heading.toArray(),end:r.point.toArray(),first:r.first,
        finish:r.finish,outcome:r.kind,meters:r.meters,seconds:r.time,maxMeters:r.max},
    solar:{utc:sun.utc,direction:sun.direction.toArray(),azimuthTrueDeg:sun.azimuth,altitudeDeg:sun.altitude,
        center:l.state,occluder:l.blocker,incidenceDeg:l.incidence,
        centerReflectance:l.solarReflectance,directNormalFraction:l.direct,
        centerReflection:l.incidence===null?null:l.reflected.toArray(),
        directionMismatchDeg:l.mismatch,glintFromStart:l.glint,viewIncidenceDeg:l.eyeAngle,
        viewReflectance:l.eyeReflectance},
    day:{...DAY,centerStates:trace.map(p=>p.state),glintMinutesFromStart:trial.times},
    approach:trial.views.map(({eye,glintPoint,samples,...info})=>({
      ...info,eye:eye.toArray(),glintPoint:glintPoint?.toArray()??null,mirror:samples
    })),
    mirror:samples,headings:paths
  }
}

export function report(hash,records){
  return {format:trialFormat,simulationOnly:true,asset:hash,
    coordinates:'local grid east, north, up (metres)',site:SITE,interface:GLASS,
    markers:{...MARKER,unit:'metres',idealAreaFraction:MARK_FRACTION,visualOnly:true},
    assumptions:['No field observations or behaviour model. No collision probabilities.',
      'Reconstructed geometry. 180 m first surface rays. Reflected water and built surfaces stop the search.',
      'Plant layers count the first reflected model hit, out of all pane samples. Ground includes planted roofs. Wood includes supports.',
      'Single uncoated boundary. Solar disc sampled at centre and eight edge points. No weather.',
      'The point path stops at the first model intersection. Speed affects elapsed time only.',
      'Approach samples stop before contact and exclude positions behind the selected pane. Local minutes are measured from midnight.',
      'Markers change appearance only. The rays and glint test use bare glass.'],
    maxRayM:LIMIT,trials:records}
}

// Files may contain arbitrary data. Use only bounded inputs and the exact
// pane on the same GLB, then recompute every result locally before display.
export function readTrial(doc,hash,field){
  const legacy=doc?.format===previousFormat
  if((!legacy&&doc?.format!==trialFormat)||doc.simulationOnly!==true||doc.asset!==hash||
     !Array.isArray(doc.trials)||![1,2].includes(doc.trials.length))throw new Error('Wrong trial file')
  return doc.trials.map(t=>{
    const catalog=legacy?field.legacy:field.zones
    const p=catalog[t.pane.zone]?.[t.pane.number-1]
    if(!p||p.id!==t.pane.id||!Number.isInteger(t.pane.number))throw new Error('Unknown glass')
    if(!field.panels.has(p.code))throw new Error('Covered glass')
    const s={}
    for(const [name,[low,high,step]] of Object.entries(limits)){
      const v=t.settings[name]
      if(!Number.isFinite(v)||v<low||v>high||Math.abs((v-low)/step-Math.round((v-low)/step))>1e-6)
          throw new Error('Out of range')
      s[name]=v
    }
    if(typeof t.settings.dots!=='boolean'||typeof t.settings.guides!=='boolean'||
       typeof t.settings.date!=='string'||!/^20\d\d-/.test(t.settings.date))throw new Error('Invalid settings')
    solar(t.settings.date,s.minute)
    Object.assign(s,{date:t.settings.date,guides:t.settings.guides,dots:t.settings.dots})
    return {pane:p,settings:s}
  })
}
