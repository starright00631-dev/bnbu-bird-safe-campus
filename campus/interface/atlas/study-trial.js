import {SITE,GLASS,MARKER,MARK_FRACTION,LIMIT,DAY,solar,exposure,runFlight,sweep,mirrorSamples,traceDay} from './study-math.js'
import {inside} from './ground.js'

export const trialFormat='bnbu-window-simulation/1'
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

// Reuse samples when only the time, speed, steering or marker preview
// changes. Moving the eye recomputes both legs of every reflection ray.
export function trialModel(field,allowed){
  let dayKey,trace,eyeKey,samples,paths
  return (pane,s)=>{
    const sun=solar(s.date,s.minute)
    const day=pane.id+' '+s.date
    if(day!==dayKey){
      trace=traceDay(pane,s.date,field.cast)
      dayKey=day
    }
    const f=runFlight(pane,s,field.cast)
    const valid=allowed(f.eye)
    const light=exposure(pane,f.eye,sun,field.cast)
    const key=[pane.id,s.angle,s.pitch,s.distance].join(',')
    if(eyeKey!==key){
      samples=valid?mirrorSamples(pane,f.eye,field.cast):null
      paths=valid?sweep(pane,s,field.cast):[]
      eyeKey=key
    }
    return {sun,trace,light,result:valid?f:null,paths,samples}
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
    day:{...DAY,centerStates:trace.map(p=>p.state)},
    mirror:samples,headings:paths
  }
}

export function report(hash,records){
  return {format:trialFormat,simulationOnly:true,asset:hash,
    coordinates:'local grid east, north, up (metres)',site:SITE,interface:GLASS,
    markers:{...MARKER,unit:'metres',idealAreaFraction:MARK_FRACTION,visualOnly:true},
    assumptions:['No field observations or behaviour model. No collision probabilities.',
      'Reconstructed geometry. 180 m first surface rays. Reflected water and built surfaces stop the search.',
      'Single uncoated boundary. Solar disc sampled at centre and eight edge points. No weather.',
      'The point path stops at the first model intersection. Speed affects elapsed time only.',
      'Markers change appearance only. The rays and glint test use bare glass.'],
    maxRayM:LIMIT,trials:records}
}

// Files may contain arbitrary data. Use only bounded inputs and the exact
// pane on the same GLB, then recompute every result locally before display.
export function readTrial(doc,hash,field){
  if(doc?.format!==trialFormat||doc.simulationOnly!==true||doc.asset!==hash||
     !Array.isArray(doc.trials)||![1,2].includes(doc.trials.length))throw new Error('Wrong trial file')
  return doc.trials.map(t=>{
    const p=field.zones[t.pane.zone]?.[t.pane.number-1]
    if(!p||p.id!==t.pane.id||!Number.isInteger(t.pane.number))throw new Error('Unknown glass')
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
