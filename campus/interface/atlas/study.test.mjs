import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {BufferGeometry,Float32BufferAttribute,BoxGeometry,InstancedMesh,Matrix4,Vector3} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {buildField,zones,startPane,plantLayer,plantExample} from './study-field.js'
import {sceneView} from './study-camera.js'
import {solar,specular,location,finiteMirror,fresnel,exposure,runFlight,glintExample,glintTimes,clearApproach,sweep,mirrorSamples} from './study-math.js'
import {trialModel,launchTest,record,report,readTrial,defaults} from './study-trial.js'
import {merge} from './visits.js'
import {ground} from './ground.js'

const v=(...a)=>new Vector3(...a)
const close=(a,b,eps=1e-7)=>assert.ok(Math.abs(a-b)<eps,`${a} differs from ${b}`)
const pane={center:v(0,0,8),right:v(0,1,0),normal:v(1,0,0),up:v(0,0,1),width:2,height:3,code:17}
const clear=()=>null
const blocker=()=>({kind:'built',code:41,site:'Wall',distance:.5})

test('civil times match the Python solar calculator, including leap day and the year boundary',()=>{
  for(const [date,minute,azimuth,height] of [
    ['2026-10-10',525,112.98205841,31.71899937],
    ['2028-02-29',1075,258.37774335,6.98165608],
    ['2026-01-01',330,107.14068818,-21.36264819]
  ]){
    const s=solar(date,minute)
    close(s.azimuth,azimuth)
    close(s.altitude,height)
    close(s.direction.length(),1)
    assert.equal(s.daylight,height>0)
    close(Math.atan2(s.direction.x,s.direction.y)*180/Math.PI+(azimuth>180?360:0),azimuth-.9573)
  }
  assert.throws(()=>solar('2026-02-29',700))
  assert.throws(()=>solar('2026-10-11',1440))
})

test('Fresnel power reflection and finite specular image, with both light paths tested',()=>{
  close(fresnel(1),(.52/2.52)**2)
  close(fresnel(0),1)
  close(fresnel(.75,1),0)
  assert.ok(fresnel(.1)>fresnel(.8))
  const n=pane.normal,sun={direction:v(.8,0,.6),daylight:true}
  const ray=specular(sun.direction,n)
  close(ray.distanceTo(v(.8,0,-.6)),0)
  close(ray.dot(n),sun.direction.dot(n))
  close(specular(ray,n).distanceTo(sun.direction),0)
  const eye=v(8,.3,2)
  const m=finiteMirror(pane,eye,sun.direction)
  assert.ok(m.inside)
  close(m.point.distanceTo(v(0,.3,8)),0)
  assert.equal(finiteMirror(pane,v(-2,0,2),sun.direction),null)
  assert.equal(finiteMirror(pane,v(8,1.1,2),sun.direction).inside,false)
  const lit=exposure(pane,eye,sun,clear)
  assert.equal(lit.glint,true)
  close(lit.direct,.8*fresnel(.8))
  assert.equal(exposure(pane,eye,sun,blocker).state,'shade')
  assert.equal(exposure(pane,eye,sun,(o,d)=>d.z<0?blocker():null).glint,false)
  assert.equal(exposure(pane,eye,sun,(o,d)=>d.z>0?blocker():null).glint,false)
  assert.equal(exposure(pane,v(8,2,2),sun,clear).glint,false)
  assert.equal(exposure(pane,eye,{...sun,daylight:false},clear).direct,0)
  assert.equal(exposure(pane,eye,{...sun,direction:v(-.8,0,.6)},clear).state,'behind')
})

test('hidden samples are distinct from open paths and reflected vegetation',()=>{
  const samples=mirrorSamples(pane,v(8,0,8),(q,d,limit)=>{
    if(limit<10)return q.z>8?blocker():null
    return q.y>0?{kind:'plants'}:null
  })
  assert.deepEqual(samples.counts,{plants:70,open:70,water:0,built:0,hidden:140})
  assert.equal(samples.visible,140)
  assert.equal(mirrorSamples(pane,v(8,0,8),blocker).visibleReflectance,null)
})

test('plant types come from the first reflected hit and share the whole pane denominator',()=>{
  const fields=[
    {finish:'leaves',form:'tree_leaf_column_2'},
    {finish:'sprays',form:'flush'},
    {finish:'foliage',form:'floret'},
    {finish:'turf',form:'box'},
    {finish:'bark',form:'stem'}
  ]
  assert.deepEqual(fields.map(plantLayer),['canopy','shrubs','flowers','ground','wood'])
  const parts=['tree_flush_spreading_2','grove_flush_spire_1','canna_stem_0','canna_blade_2',
    'canna_spike_1','canna_bloom_0','canna_lip_0','palm_skirt','pinne']
  assert.deepEqual(parts.map(form=>plantLayer({finish:'foliage',form})),
    ['canopy','canopy','shrubs','shrubs','shrubs','flowers','flowers','canopy','canopy'])
  for(const form of ['hedge','herb','clipped','blossoms'])assert.equal(plantLayer({form}),'shrubs')
  assert.equal(plantLayer({form:'blossoms',site:'Arts_walk'}),'shrubs')
  let n=0
  const samples=mirrorSamples(pane,v(8,0,8),(q,d,limit)=>{
    if(limit<10)return q.z>8?blocker():null
    if(q.y<=0)return null
    return {kind:'plants',layer:plantLayer(fields[n++ % fields.length])}
  })
  assert.deepEqual(samples.plantCounts,{canopy:14,shrubs:14,flowers:14,ground:14,wood:14})
  assert.equal(samples.total,280)
  assert.equal(samples.layers.filter(Boolean).length,samples.counts.plants)
  assert.ok(samples.cells.every((c,i)=>(c==='plants')===(samples.layers[i]!==null)))
})

function box(site,finish,x,y,z,width=2,height=3,depth=.04){
  const o=new InstancedMesh(new BoxGeometry().toNonIndexed(),undefined,1)
  o.userData={site,finish,form:'box'}
  o.setMatrixAt(0,new Matrix4().makeRotationZ(Math.PI/2).scale(v(width,depth,height)).setPosition(x,y,z))
  return {o}
}

test('the first surface wins, even if a neighbouring pane or a leaf crosses several grid cells',()=>{
  const glass=box('V16','glass',302,85,8)
  const field=buildField([glass,box('V16','glass',302,87,8),box('Other','glass',302,89,8)])
  assert.equal(field.panels.size,2)
  const p=field.zones.artsSide[0]
  const r=runFlight(p,defaults,field.cast)
  close(r.meters,8,.0001)
  close(r.time,1,.0001)
  assert.equal(r.kind,'selected')
  assert.equal(runFlight(p,{...defaults,speed:4},field.cast).kind,r.kind)
  close(runFlight(p,{...defaults,speed:4},field.cast).time,2,.0001)
  assert.equal(runFlight(p,{...defaults,steer:-14},field.cast).kind,'otherGlass')
  assert.equal(runFlight(p,{...defaults,steer:20},field.cast).kind,'clear')
  assert.equal(sweep(p,defaults,field.cast).length,25)
  const blocked=buildField([glass,box('Tree','leaves',306,84,8,31,26,.5)])
  const b=runFlight(blocked.zones.artsSide[0],defaults,blocked.cast)
  assert.equal(b.kind,'plants')
  assert.ok(b.meters<4)
  assert.equal(blocked.cast(b.eye,b.heading,2),null)
  // Cast along three exact grid planes, including a negative cell.
  const negative=buildField([box('Post','metal',-7,0,7,1,1,1)])
  close(negative.cast(v(0,0,7),v(-1,0,0)).distance,6.5)
})

test('the picker rejects buried backing glass, keeping partially exposed and tree-shaded sections',()=>{
  const obscured=box('V16','glass',302,85,8)
  const wall=box('Wall','stone',302.22,85,8,3,4)
  const post=box('Wall','stone',302.22,85,8,.12,4)
  const f=buildField([obscured,wall])
  assert.equal(f.candidates,1)
  assert.equal(f.panels.size,0)
  assert.equal(f.cast(v(306,85,8),v(-1,0,0)).site,'Wall')
  assert.equal(buildField([obscured,post]).panels.size,1)
  assert.equal(buildField([obscured,box('Tree','leaves',302.35,85,8,4,8)]).panels.size,1)
  const double=buildField([obscured,box('V16','glass',302.1,85,8)])
  assert.equal(double.panels.size,1)
  close(double.zones.artsSide[0].center.x,302.12,.001)
})

test('fixed locations, moving eyes and a user-requested clear start stay separate',()=>{
  const s={...defaults,pitch:0}
  const nearest=clearApproach(pane,s,(o,d)=>o.x>3?blocker():{distance:o.x,code:pane.code,kind:'glass'},()=>true)
  assert.equal(nearest.distance,2)
  assert.equal(s.distance,8)
  assert.equal(clearApproach(pane,s,blocker,()=>true),null)
  assert.equal(clearApproach(pane,s,clear,()=>false),null)
  const cast=(o,d,max)=>{
    if(o.x<=0||d.x>=0||-o.x/d.x>=max)return null
    return {kind:'glass',site:'wall',finish:'glass',distance:-o.x/d.x,code:pane.code}
  }
  const solve=trialModel({cast},()=>true)
  const flight=solve(pane,s)
  assert.deepEqual(flight.views.map(p=>p.fraction),[0,.5,.9])
  close(flight.views[1].meters,4)
  close(flight.views[2].seconds,.9)
  close(flight.views[2].eye.x,.8)
  assert.equal(solve(pane,{...s,speed:4}).views[2].seconds,1.8)
  const short=trialModel({cast:()=>({distance:.2,kind:'built'})},()=>true)(pane,s)
  assert.deepEqual(short.views.map(p=>p.fraction),[0])
  assert.ok(solve(pane,{...s,steer:16}).views[1].eye.y<0)
  assert.deepEqual(glintTimes(pane,s.date,flight.result.eye,flight.trace,blocker),[])
})

test('leaf alpha works on both triangles, with non-uniform instance scale',()=>{
  const g=new BufferGeometry()
  const a=[0,-1,-1],b=[0,1,-1],c=[0,1,1],d=[0,-1,1]
  g.setAttribute('position',new Float32BufferAttribute([a,b,c,c,d,a].flat(),3))
  const o=new InstancedMesh(g,undefined,1)
  o.userData={site:'Grove_test',finish:'sprays',form:'spray'}
  o.setMatrixAt(0,new Matrix4().makeScale(3,2,4).setPosition(3,0,0))
  const f=buildField([{o}],{spray:(u,v)=>u>.5})
  for(const z of [-3.5,3.5]){
    close(f.cast(v(0,1,z),v(1,0,0)).distance,3)
    assert.equal(f.cast(v(0,-1,z),v(1,0,0)),null)
  }
})

function project(view,point,aspect){
  const c=v(...view.slice(0,3)),aim=v(...view.slice(3,6))
  const along=aim.sub(c).normalize(),right=along.clone().cross(v(0,0,1)).normalize(),up=right.clone().cross(along)
  const d=point.clone().sub(c),half=d.dot(along)*Math.tan(view[6]*Math.PI/360)
  assert.ok(half>0)
  return [d.dot(right)/(half*aspect),d.dot(up)/half]
}

test('the bird and pane stay inside the frame on narrow screens with changing headings',()=>{
  for(const aspect of [.72,1.05,1.44,2.8])for(const distance of [2,8,20])for(const angle of [-75,-29,0,50,75]){
    const r=runFlight(pane,{...defaults,distance,angle,steer:18},clear)
    const view=sceneView(pane,r,aspect,clear)
    for(const p of [r.eye,r.point,location(pane,-1,1.5),location(pane,1,-1.5)]){
      const [x,y]=project(view,p,aspect)
      assert.ok(Math.abs(x)<.84&&Math.abs(y)<.63)
    }
  }
})

test('the actual model limits the study to three areas and keeps exports out of field notes',async()=>{
  const asset=name=>readFileSync(new URL('../../generated/'+name,import.meta.url))
  const data=JSON.parse(asset('campus.json')),bytes=asset(data.model.file)
  const {scene}=await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')
  const objects=[]
  scene.traverse(o=>{if(o.isMesh&&data.sites[o.userData.site]?.status!=='design')objects.push({o})})
  const field=buildField(objects)
  const panels=[...field.panels.values()]
  assert.deepEqual(new Set(panels.map(p=>p.district)),new Set(['arts','lrc','link']))
  assert.equal(new Set(panels.map(p=>p.id)).size,panels.length)
  assert.deepEqual(new Set(Object.keys(field.zones)),new Set(Object.keys(zones)))
  assert.deepEqual([field.candidates,field.panels.size],[3331,3077])
  assert.deepEqual(['arts','lrc','link'].map(k=>panels.filter(p=>p.district===k).length),[652,1778,647])
  assert.ok(field.zones.deck.length>40)
  for(const p of panels){
    close(p.normal.length(),1)
    close(p.right.dot(p.normal),0,1e-5)
    close(p.up.dot(p.normal),0,1e-5)
    assert.ok(p.width>0&&p.height>0)
    if(p.district==='arts')assert.ok(p.site==='V16'&&p.center.x>280)
    if(p.district==='lrc')assert.equal(p.site,'LRC')
    if(p.district==='link')assert.ok(p.center.x>-40&&p.center.x<48&&p.center.y>15&&p.center.y<90)
    if(p.finish==='balustrade')assert.ok(p.width<1.9)
  }
  const allowed=launchTest(data,ground(data)),solve=trialModel(field,allowed)
  for(const district of ['arts','lrc','link']){
    const {pane:p,approach}=plantExample(field,district)
    assert.equal(p.district,district)
    const trial=solve(p,{...defaults,...approach})
    assert.equal(trial.result?.kind,'selected',district)
    assert.ok(trial.samples.counts.plants>0,district)
  }
  const records=[]
  for(const id of ['artsSide','lake','deck']){
    const p=startPane(field,id)
    const trial=solve(p,defaults)
    assert.equal(trial.result?.kind,'selected',id)
    assert.equal(trial.samples.total,280)
    const example=glintExample(p,defaults,trial.trace,field.cast,allowed)
    assert.ok(example,id)
    const aligned=solve(p,example)
    assert.equal(aligned.light.glint,true,id)
    assert.ok(aligned.times.includes(example.minute))
    for(const minute of aligned.times)assert.ok(exposure(p,aligned.result.eye,solar(example.date,minute),field.cast).glint)
    assert.ok(aligned.views.every(s=>s.meters<aligned.result.meters))
    assert.equal(aligned.views[0].samples,aligned.samples)
    const marked=solve(p,{...defaults,dots:true})
    assert.deepEqual(marked.samples,trial.samples)
    assert.deepEqual(marked.result,trial.result)
    records.push(record(p,defaults,trial))
  }
  const hash=data.model.sha256
  const pack=report(hash,records.slice(0,2))
  const raw=JSON.stringify(pack)
  const old=JSON.parse(raw)
  old.format='bnbu-window-simulation/1'
  for(const {pane:p} of old.trials)p.number=field.legacy[p.zone].findIndex(item=>p.id===item.id)+1
  assert.deepEqual(readTrial(old,hash,field).map(r=>r.pane.id),pack.trials.map(t=>t.pane.id))
  const rejected=field.legacy.lake.find(p=>!field.panels.has(p.code))
  old.trials[0].pane={zone:'lake',id:rejected.id,number:field.legacy.lake.indexOf(rejected)+1}
  assert.throws(()=>readTrial(old,hash,field),/Covered glass/)
  assert.ok(raw.length<256*1024)
  assert.throws(()=>merge(raw,[],data))
  assert.throws(()=>readTrial(pack,'other-model',field))
  assert.throws(()=>readTrial({format:'bnbu-field-visits/1',visits:[]},hash,field))
  pack.trials[0].flight.outcome='forged'
  const loaded=readTrial(pack,hash,field)
  assert.equal(loaded.length,2)
  assert.equal(solve(loaded[0].pane,loaded[0].settings).result.kind,'selected')
  pack.trials[0].settings.speed=0
  assert.throws(()=>readTrial(pack,hash,field))
})
