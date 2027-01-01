import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {test,after} from 'node:test'
import {detailScale,minFov,reframe,tangent} from './lens.js'
import {ground} from './ground.js'
import {stamp,wallTime,merge,encode,validate,notebook,storageKey} from './visits.js'

const data=JSON.parse(readFileSync(new URL('../../generated/campus.json',import.meta.url)))
const walk=ground(data)
// The geometry audit samples the same paths and heights as the viewer.
// Only the audit writes a trace. The ordinary Node tests remain read-only.
const collecting=process.argv.includes('--collect-walks')
const traces=[]
after(()=>{
  if(collecting)console.log('BNBU_WALKS '+JSON.stringify({sha256:data.model.sha256,traces}))
})

test('a clear start for every building',()=>{
  for(const site of Object.values(data.sites)){
    const [x,y,z]=site.walk
    const eye=walk.nearest(x,y,true,z-1.65)
    assert.ok(eye&&Math.hypot(eye[0]-x,eye[1]-y)<1,site.id)
    assert.ok(eye[2]>=1.6&&eye[2]<15,site.id)
    assert.notEqual(walk.at(eye[0],eye[1],eye[2]-1.65),null,site.id)
  }
  assert.equal(walk.at(-1200,0),null)
  assert.equal(walk.at(1200,0),null)
  assert.equal(walk.at(226,-110),null)
})

test('walk every stair and elevated path in both directions',()=>{
  for(const key of ['stairs','ramps']){
    const runs=data.access[key]
    assert.ok(runs.length>=27)
    for(const [i,[p,q,b,t]] of runs.entries())for(const backwards of [false,true]){
      const n=Math.ceil(Math.hypot(p[0]-q[0],p[1]-q[1])/.17)
      let previous=backwards?t:b
      const track=[]
      for(let k=0;k<=n;k++){
        const ratio=backwards?1-k/n:k/n
        const x=p[0]+(q[0]-p[0])*ratio,y=p[1]+(q[1]-p[1])*ratio
        const floor=walk.at(x,y,previous)
        assert.ok(floor!==null&&Math.abs(floor-previous)<.86,
          key+' '+i+' point '+[x,y]+' height '+previous+' → '+floor)
        previous=floor
        if (collecting&&!backwards)track.push([x,y,floor])
      }
      if(collecting&&!backwards)traces.push([key+' '+i,track])
      assert.ok(Math.abs(previous-(backwards?b:t))<.55,key+' '+i+' end '+previous)
    }
  }
})

const sample={
  id:'visit-'+'a'.repeat(32),model:data.version,asset:data.model.sha256,
  site:'LRC',point:[177,-85,11],normal:[0,-1,0],view:data.cameras.lake.view,
  finish:'glass',walk:false,mood:0,observer:'Team 2',notes:'树荫',
  start:'2026-04-01T15:40:00+08:00',end:'2026-04-01T15:52:00+08:00',
  state:'completed',effortMinutes:11,count:0
}
test('a completed zero requires deliberate input',()=>{
  assert.equal(validate(sample,data).count,0)
  assert.equal(stamp(wallTime(Date.parse(sample.start))),sample.start)
  for(const patch of [
    {state:'interrupted'},{state:'not_surveyed'},{count:null},{count:false},{count:-1},{count:.2},
    {effortMinutes:0},{effortMinutes:12.1},{effortMinutes:13},{end:sample.start},
    {start:'2026-02-30T14:00:00+08:00'},{start:'2026-04-01T14:00:00Z'},
    {asset:'other'},{model:'other'},{site:'N-LRC'},{site:'__proto__'},
    {point:[0,0,1]},{view:[1,2,3]},{view:[1,2,3,1,2,3,42]},
    {normal:[0,0,0]},{finish:'door-fake'},{mood:12},{walk:'no'},
    {id:'html'},{observer:45},{notes:'n'.repeat(3001)},{pane_id:'automatic'}
  ])assert.throws(()=>validate({...sample,...patch},data),String(patch))
  for(const state of ['interrupted','not_surveyed']){
    const incomplete={...sample,state,count:null,effortMinutes:null}
    assert.equal(validate(incomplete,data).count,null)
  }
})

test('a merge validates the whole file before any update',()=>{
  const incoming={...sample,id:'visit-'+'b'.repeat(32),count:4}
  const rows=[sample]
  const result=merge(encode([incoming,sample,incoming]),rows,data)
  assert.deepEqual(result,{added:1,duplicates:2,records:[sample,incoming]})
  assert.deepEqual(merge(encode([Object.fromEntries(Object.entries(sample).reverse())]),rows,data).records,rows)
  assert.throws(()=>merge(encode([incoming,{...sample,count:1}]),rows,data),/conflict/)
  assert.throws(()=>merge(encode([incoming,{...sample,effortMinutes:99}]),rows,data),/effort/)
  for(const raw of ['{','null','[]','{}', '{"format":"other","visits":[]}'])assert.throws(()=>merge(raw,rows,data),/format/)
  assert.deepEqual(rows,[sample])
})

test('offline storage failures and stale browser tabs keep existing data',()=>{
  const unavailable=notebook(data)
  unavailable.upsert(sample)
  assert.equal(unavailable.problem,'storage')
  assert.equal(unavailable.items.length,1)
  const memory=new Map()
  globalThis.localStorage={getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,v),removeItem:k=>memory.delete(k),
    get length(){return memory.size},key:i=>[...memory.keys()][i]}
  try{
    const a=notebook(data),b=notebook(data)
    a.upsert(sample)
    assert.deepEqual(notebook(data).items,[sample])
    b.upsert({...sample,count:1})
    assert.equal(b.problem,'changed')
    assert.deepEqual(notebook(data).items,[sample])
    const c=notebook(data)
    c.remove(sample.id)
    assert.deepEqual(notebook(data).items,[])
    memory.set(storageKey,'unrecognized')
    const bad=notebook(data)
    bad.upsert(sample)
    assert.equal(bad.problem,'format')
    assert.equal(memory.get(storageKey),'unrecognized')
    const previous=encode([{...sample,asset:'a'.repeat(64)}])
    memory.set(storageKey,previous)
    const updated=notebook(data)
    assert.equal(updated.problem,null)
    assert.equal(updated.previous[0].raw,previous)
    assert.deepEqual(updated.items,[])
    assert.throws(()=>updated.review(previous),/model/)
    updated.upsert(sample)
    assert.equal(memory.get(storageKey),previous)
    assert.deepEqual(notebook(data).items,[sample])
    assert.deepEqual(notebook(data).previous,updated.previous)
  }finally{delete globalThis.localStorage}
})

test('every flight and deck has a usable landing beyond each end',()=>{
  // Walking only the centreline misses an elevated tread or span that
  // stops in mid-air. Test turning off onto a landing at either end.
  for(const key of ['stairs','ramps']){
    for(const [i,[p,q,b,t]] of data.access[key].entries()){
      for(const [at,other,z] of [[p,q,b],[q,p,t]]){
        const direction=Math.atan2(at[1]-other[1],at[0]-other[0])
        function canLeave(a){
          let h=z
          for(let d=.155;d<=1.8;d+=.155){
            h=walk.at(at[0]+d*Math.cos(a),at[1]+d*Math.sin(a),h)
            if(h===null)return false
          }
          return true
        }
        assert.ok(Array.from({length:15},(_,j)=>direction+(j-7)*.171).some(canLeave),
          key+' '+i+' landing '+at)
      }
    }
  }
  assert.ok(data.access.designStairs.length>0)
  for(const i of data.access.designStairs){
    const [p,q,b,t]=data.access.stairs[i]
    const x=(p[0]+q[0])/2,y=(p[1]+q[1])/2
    assert.ok(Math.abs(walk.at(x,y,null,true)-(b+t)/2)<.01)
    assert.ok(walk.at(x,y,null,false)<b+.25)
  }
})

import * as THREE from 'three'
import {windowBanks,reflectEye} from './mirrors.js'

test('street-side reflection follows the outward pane face and hides design-only banks',()=>{
  const panes=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshBasicMaterial(),2)
  panes.rotation.x=-Math.PI/2
  for(let i=0;i<2;i++){
    const transform=new THREE.Matrix4().makeScale(2,.1,2)
    transform.setPosition(2*i-1,-.5,2)
    panes.setMatrixAt(i,transform)
  }
  panes.updateMatrixWorld(true)
  const bank=windowBanks([{o:panes,site:'N-LRC',structure:true,flat:true}])
  const eye=new THREE.PerspectiveCamera(50,1,.1,100)
  const lookup=(side,plans)=>{
    eye.position.set(1.5,2.4,side*6)
    eye.lookAt(0,2,.55)
    eye.updateMatrixWorld()
    const clip=new THREE.Matrix4().multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse)
    return bank(eye,new THREE.Frustum().setFromProjectionMatrix(clip),data,plans)
  }
  assert.equal(lookup(1,false),undefined)
  assert.equal(lookup(-1,true),undefined)
  const face=lookup(1,true)
  assert.ok(face && Math.abs(face.distance-.55)<.00001)
  const other=eye.clone(),projection=new THREE.Matrix4()
  reflectEye(eye,other,face.normal,face.distance,projection)
  assert.ok(Math.abs(other.position.z+4.9)<1e-5)
  assert.equal(eye.position.z,6)
  assert.ok(other.getWorldDirection(new THREE.Vector3()).z>0)
  const center=new THREE.Vector3(0,2,.55).applyMatrix4(projection)
  assert.ok(Math.hypot(center.x,center.y)<1e-5)
})

function follow(path,name) {
  for (const stops of [path,[...path].reverse()]){
    const track=[]
    let previous=stops[0][2]
    for(let i=1;i<stops.length;i++){
      const [px,py]=stops[i-1],[x,y,z]=stops[i]
      const count=Math.ceil(Math.hypot(x-px,y-py)/.126)
      for(let j=0;j<=count;j++){
        const a=px+(x-px)*j/count,b=py+(y-py)*j/count
        const floor=walk.at(a,b,previous)
        assert.ok(floor!==null && Math.abs(floor-previous)<.86,name+' at '+[a,b,previous])
        if(collecting&&stops===path&&(i===1||j))track.push([a,b,floor])
        previous=floor
      }
      assert.ok(Math.abs(previous-z)<.28,name+' at '+stops[i]+' height '+previous)
    }
    if(collecting&&stops===path)traces.push([name,track])
  }
}

test('T7 classroom pair stays on the fourth floor between the stairs and T8',()=>{
  const z=12.23045
  const door=key=>{
    const {site,view}=data.cameras[key]
    assert.equal(site,'T7')
    const [x,y,eye]=view
    assert.ok(Math.abs(walk.at(x,y,z)+1.65-eye)<.006)
    return [x,y,z]
  }
  follow([[95.671,40.45,z],door('door404'),[94.413,40.165,z],
          [91.364,39.498,z],door('door403'),[88.272,38.673,z],
          [86.191,37.963,z],[80.491,58.196,z]],'T7 both classroom doors to T8')
  for(const key of ['door404','door403']){
    const [x,y,h]=data.cameras[key].portrait
    assert.ok(Math.abs(walk.at(x,y,z)+1.65-h)<.006)
    follow([[x,y,z],door(key)],key+' portrait approach')
  }
  follow([[94.413,40.165,z],[94.604,39.463,z]],'T7-404 threshold')
  follow([[88.272,38.673,z],[88.436,37.928,z]],'T7-403 threshold')
  assert.equal(walk.at(94.387,38.781,z),null,'open leaf at T7-404')
  assert.equal(walk.at(88.392,37.274,z),null,'open leaf at T7-403')
})

test('the timber platforms meet the island walk and the Gallery bridge without a step',()=>{
  follow([[274.67,-86.25,.71],[280.4,-88.09,.71],[281.08,-88.23,.71],[289.15,-90.42,.71],
          [294.97,-99.67,.71],[301.027,-105.456,1.74],[306.549,-111.677,2.084],
          [311.537,-118.336,1.74],[315.99,-125.43,.71],[318,-128,.15]],'Gallery bridge and island platforms')
  follow([[282.31,-92.6,.71],[285.12,-90.24,.71],[287.9,-87.03,.71]],'Island overlook')
  follow([[290.56,-97.57,.71],[293.66,-96.74,.71],[295.89,-95.32,.71]],'Gallery overlook')
})

test('the T7 lecture stairs lead to the gallery and turn onto the link to T8',()=>{
  follow([[114.16,74.01,5.14],[113.696,73.227,5.14],[110.185,66.837,8.6934],
          [109.122,64.901,8.6934],[100.031,48.357,12.23045],[95.671,40.45,12.23045],
          [86.191,37.963,12.23045],[80.491,58.196,12.23045]],'T7')
  follow([[88.84,21.14,5.14],[85.314,39.284,5.14]],'T7 underpass')
})

test('the sloping red bridge from the clock meets the garden on both banks',()=>{
  follow([[14.65,49.51,5.14],[2.52,49.22,5.205],[-8.073,49.002,6.27],[-18.91,48.78,7.308],[-30.52,48.54,7.308],
    [-45.6,47.8,7.308],[-59,51.8,7.308]],'T29 garden')
  for(const id of ['T29','V25','V26']){
    const [x,y,z]=data.sites[id].walk
    const result=walk.nearest(x,y,true,z-1.65)
    assert.ok(Math.abs(result[2]-8.96)<.12,id)
    assert.equal(walk.at(x,y,.1),null)
  }
})

test('planted deck light wells and sports courts remain separate',()=>{
  const {lightWells,courts}=data.access
  assert.equal(lightWells.length,4)
  assert.ok(courts.length>=8)
  for(const [areas,blocked] of [[lightWells,true],[courts,false]]){
    for(const p of areas){
      const [x,y]=p.slice(0,-1).reduce(([u,v],[a,b])=>[u+a/(p.length-1),v+b/(p.length-1)],[0,0])
      assert.equal(walk.at(x,y)===null,blocked,'centre '+[x,y])
    }
  }
})

test('the teaching green has separate, continuous routes above and below each balcony',()=>{
  for (const z of [5.126,8.69]) {
    follow([[80.456,-92.719,z],[50.277,-88.667,z]],'T2 gallery '+z)
    follow([[48.674,-51.853,z],[17.248,-43.969,z]],'T3 gallery '+z)
  }
  follow([[17.81,-65.98,5.125],[22.701,-49.275,8.69],[23.747,-45.599,8.69],
     [17.248,-43.969,8.69],[17.63,-42.323,8.69],[20.007,-32.846,5.125]],'T3 street to green')
  follow([[60.83,-110.08,5.125],[63.273,-93.096,8.69],[63.706,-90.47,8.69],
     [80.456,-92.719,8.69]],'T2 street to gallery')
  follow([[35.644,-44.197,5.125],[29.276,-65.94,5.125]],'T3 ground passage')
  follow([[71.04,-86,5.125],[68.23,-110.8,5.125]],'T2 ground passage')
  assert.equal(walk.at(45.95,-49.17,5.126),null,'column')
})

test('V16 court links both stairways and the open portico at the raised level',()=>{
  follow([[222.2345,63.2095,7.412],[222.4142,63.9108,7.412],[223.5696,68.4212,9.788],[223.7845,69.2601,9.788],[232.062,64.5517,9.788],[261.0317,57.1512,9.788],[262.925,65.057,9.788]],'V16 portico')
  follow([[261.0317,57.1512,9.788],[293.5106,48.7815,9.788],[295.4157,51.0197,9.788],[297.3375,50.418,9.788],[297.1226,49.5791,9.788],[295.9671,45.0687,7.412],[295.7892,44.3742,7.412]],'V16 shelf east')
  follow([[204.26,87.1,5.14],[210.611,91.034,9.788],[216.28,90.81,9.788],[218.7218,80.9006,9.788],[223.7845,69.2601,9.788]],'V15 steps')
  follow([[203.1,70.99,5.14],[211.819,72.715,7.412],[215.23,73.39,7.412],[214.52,76.804,7.412],[212.866,86.782,9.788],[212.33,89.83,9.788],[216.28,90.81,9.788],[221.28,92.04,9.788],[239.5,93.18,9.788],[245.38,105.51,9.788],[262.52,105.65,9.788],[273.07,102.39,9.788],[282.83,114.23,9.788],[303.76,130.97,9.788]],'V15 to V16')
  follow([[303.76,130.97,9.788],[317.37,118.49,9.788],[321.1,116.35,9.788],[324.83,115.53,9.75821],[336.74,121.74,7.25532],[359.58,112.08,2.0892],[364.44,110.1,2.05],[366.72,106.3,2.05],[365.72,99.54,2.05],[348.74,57.07,2.05],[344.6,48.62,2.05],[344.54,44.37,2.05],[346.04,40.6,2.05]],'V16 wooded walk to Arts Hill')
  follow([[295.6785,50.7965,9.788],[300.1138,52.5559,9.788],[308.6281,85.7927,9.788],[315.5219,112.7037,9.788],[321.1,116.35,9.788],[324.83,115.53,9.75821],[336.74,121.74,7.25532]],'V16 gable to wooded walk')
  follow([[359.58,112.08,2.0892],[364.44,110.1,2.05],[366.72,106.3,2.05],[365.72,99.54,2.05],[360.463,86.43,2.05],[356.47,77.59,2.05]],'Arts Hill to cascade')
  follow([[365.72,99.54,2.05],[367.21,98.813,2.05],[350.821,57.15,2.05],[344.6,48.62,2.05],[344.54,44.37,2.05],[346.04,40.6,2.05],[350.974,38.879,2.05],[352.942,37.151,2.05],[352.12,36.41,2.05],[341.39,26.73,1.2388]],'Arts Hill along studio')
})

test('zoom and two-finger panning hold the selected window under the pointer',()=>{
  // Compare the same line of sight before and after an off-centre
  // wheel event or a pinch whose centre moves across a portrait screen.
  function ray({heading:h,pitch:p,fov},[sx,sy]){
    const x=sx*tangent(fov),y=sy*tangent(fov)
    const depth=Math.cos(p)+y*Math.sin(p)
    return [x*Math.cos(h)-depth*Math.sin(h),y*Math.cos(p)-Math.sin(p),
           -depth*Math.cos(h)-x*Math.sin(h)].map(n=>n/Math.hypot(1,x,y))
  }
  for(const pitch of [-.47,0,.61,1.01]){
    const old={pitch,heading:3.084,fov:66}
    const a=[.73,.251]
    for(const b of [a,[-.23,.483]]){
       const next=reframe(old,.28,a,b)
       const r1=ray(old,a),r2=ray(next,b)
       assert.ok(Math.hypot(...r1.map((v,i)=>v-r2[i]))<1e-7)
       assert.ok(detailScale(next.fov)>2)
    }
    const close=reframe(old,.00001)
    assert.equal(close.fov,minFov)
    assert.ok(420/detailScale(close.fov)<40,'keep frames at 420 m in view')
    assert.equal(reframe(old,127).fov,90)
  }
  for(const pitch of [-1.56,1.56]){
    const result=reframe({heading:3,pitch,fov:5},6,[.9,.01],[-.77,-.98])
    assert.ok(Number.isFinite(result.heading)&&Math.abs(result.pitch)<Math.PI/2)
  }
})

test('the café stair turns on the middle landing and the T4 canopy is open underneath',()=>{
  follow([[307.714,-6.94,1.353],[307.584,-6.667,1.375],[306.942,-3.417,3.1078],
    [306.431,-2.121,3.1078],[304.451,.714,4.8718],[302.864,3.559,4.8718],
    [299.723,5.168,4.8718]],'Chunhui Yuan terrace')
  follow([[250,9,1.25],[265.341,10.167,1.25],[265.56,17.81,1.25],[268.209,21.878,1.25]],'T4 canopy')
  follow([[261.467,12.479,1.24],[261.436,13.638,1.2928],[261.247,21.933,4.8658],[261.25,25.18,4.8658]],'T4 west stair')
})

test('paths on the teaching terrace and the lake stair join in both directions',()=>{
  follow([[276.15,-15.47,1.25],[256.74,-2.11,8.6934],[256.535,-2.046,8.6934],[254.104,-4.941,8.6934],[249.547,-11.573,8.6934],[241.65,-5.562,8.6934],[231.108,-0.001,8.6934],[232.785,2.641,8.6934]],'waterfront to T5 at the second landing')
  follow([[211.775,-24.751,5.14],[194.478,-5.205,5.14]],'under T5')
  follow([[146.102,-14.782,5.14],[133.914,8.298,5.14]],'under T6')
  follow([[215.16,-46.63,1.2968],[210.164,-45.086,1.2968],[200.462,-41.46,5.14],[197.27,-40.51,5.14],[203.48,-31.608,5.14],[206.605,-26.401,5.14],[211.775,-24.751,5.14]],'lower square to teaching walk')
  follow([[129.94,-17.22,0.12],[193.71,-41.78,5.14],[196.72,-41.752,5.14],[194.29,-45.311,5.14],[192,-50.87,5.14]],'incline to the LRC canopy')
  follow([[109.98,-8,5.14],[127.61,-11.98,5.14],[149.02,-20.72,5.14],[197.27,-40.51,5.14]],'T7 to T5')
  const route=[]
  const landings=[5.14,8.6934,12.23045,15.95716,19.80486,23.65256]
  for(let i=0;i<landings.length-1;i++){
    const a=landings[i],b=landings[i+1],turn=(a+b)/2
    route.push([234.117,3.819,a],[233.178,4.88,a],[231.122,7.203,turn],[230.597,7.796,turn],
      [229.266,6.618,turn],[229.791,6.025,turn],[231.846,3.702,b],[232.785,2.641,b])
  }
  follow(route,'all T5 stair returns')
})

test('the classroom court opens below the gallery and climbs beneath the meeting room',()=>{
  follow([[216.471,-40.03,1.2968],[222.799,-22.488,1.2968],[223.667,-20.686,1.2968],
          [227.933,-11.83,5.14],[229.309,-8.974,5.14],[233.484,-1.946,5.14]],'society stair')
  follow([[207.919,-31.826,1.2968],[204.163,-27.604,1.2968],[214.832,-18.377,1.2968],
          [217.027,-16.489,1.2968],[221.053,-18.286,1.2968]],'activity room colonnade')
  for(const z of [1.2968,5.14]){
    assert.ok(Math.abs(walk.at(206.605,-26.401,z)-z)<.045,'two distinct paths at the same point')
  }
})

test('library entrance, cross landing, high terrace and return from T4',()=>{
  follow([[174.678,-88.813,5.14],[171.586,-87.605,5.14],[164.614,-84.881,7.983],
    [161.515,-83.67,7.983],[154.626,-80.979,10.826],[149.658,-79.038,10.826],
    [146.655,-77.865,10.826],[136.691,-76.852,10.826]],'LRC entrance to roof')
  follow([[215.16,-46.63,1.297],[210.164,-45.086,1.297],[205.313,-43.273,3.218],
     [200.462,-41.46,5.14],[197.27,-40.51,5.14],[193.46,-46.479,5.14],
     [192,-50.87,5.14]],'LRC lit stair to lobby')
})


test('the two routes past T1 join each side of the library',()=>{
  follow([[83.6297,-74.7504,0.823],[89.5496,-79.6462,0.823],[131.5597,-114.2275,0.823],[147.1271,-127.2938,0.823],[155.1954,-134.329,0.823],[190.945,-165.648,0.823],[199.668,-173.3303,0.823]],'covered service lane')
  follow([[74.7603,-48.5197,5.14],[80.753,-59.5479,5.14],[69.7978,-74.4397,5.14],[87.4539,-88.4589,5.14],[120.1027,-114.3988,5.14],[144.4303,-133.7236,5.14]],'T3 to T1')
  follow([[132.6342,-114.9363,0.823],[132.4305,-112.9486,0.823],[129.3265,-110.2515,2.982],[126.2231,-107.5685,5.14],[125.2744,-107.3715,5.14],[120.1027,-114.3988,5.14]],'LRC stair by T1')
  follow([[123.0124,-116.6434,5.14],[143.174,-132.8873,5.14],[150.2729,-124.2646,5.14],[152.8892,-120.9005,5.14],[166.1916,-107.6302,5.14],[172.7792,-94.632,5.14],[176.0663,-87.2143,5.14]],'T1 to library entrance')
  follow([[151.6434,-82.5956,10.826],[132.9831,-74.5605,10.826],[130.1848,-73.2804,10.826],[119.3345,-64.0098,10.826],[114.2717,-59.6896,10.826]],'stone landing to high lawn')
})


test('the south entrance and its diagonals reach the square',()=>{
  follow([[79.6803,-256.1612,5.14],[89.7985,-245.0873,5.14],[118.8052,-220.7259,5.14],[155.6032,-188.3599,5.14],[163.6165,-179.7225,5.14],[135.5706,-154.9185,5.14]],'Gate to T1')
  follow([[69.9863,-245.8215,5.14],[79.7457,-234.4154,5.14],[100.3112,-206.5946,5.14],[112.2702,-187.8253,5.14],[130.1251,-162.7948,5.14],[139.6356,-151.9636,5.14]],'Sports side of the gate')
  follow([[160.0615,-183.5027,5.14],[154.8574,-182.4466,5.267],[134.7817,-175.4042,5.267],[139.1322,-197.0292,5.267],[135.7323,-200.4241,5.267],[114.501,-194.7989,5.267],[119.6221,-214.9854,5.267],[98.3883,-215.8889,5.267],[96.4518,-215.3236,5.14]],'Avenue crossing')
  follow([[109.8117,-192.2964,5.14],[69.3311,-159.7488,5.14],[34.3245,-130.7329,5.14],[28.1499,-125.5235,5.14]],'Changsheng Road')
})


test('walk behind and between nets on the sports roof',()=>{
  follow([[8.117,-172.387,22.639],[28.976,-179.026,22.639],[36.227,-183.83,22.639],[49.824,-168.289,22.639],[58.064,-173.982,22.639]],'netCourt')
})


test('the lower lane, drum stair and upper theatre walk meet at the correct levels',()=>{
  follow([[243.0651,-139.8216,0.823],[242.9941,-141.2943,0.823],[243.7015,-145.5545,2.55],[244.586,-146.5599,2.55],[244.2869,-149.777,3.701],[244.158,-151.159,3.701],[243.8198,-154.7853,5.14],[243.6518,-156.5865,5.14]],'Drum stair')
  follow([[253.031,-141.0624,0.823],[252.923,-142.2205,0.823],[249.2584,-146.0727,2.55],[249.1491,-146.3187,2.55],[244.6486,-145.8989,2.55],[244.586,-146.5599,2.55],[244.2869,-149.777,3.701],[244.158,-151.159,3.701],[243.8198,-154.7853,5.14],[243.6518,-156.5865,5.14]],'Garden stair')
  follow([[186.4874,-162.8968,0.823],[194.1989,-170.0377,0.823],[200.6191,-162.3539,0.823],[200.7389,-157.8091,0.823],[201.1278,-154.4853,0.823],[205.5499,-148.7429,0.823],[204.5896,-142.8477,0.823]],'Under theatre plaza')
  follow([[179.6387,-168.8209,5.14],[188.2806,-172.7347,5.14],[201.9237,-159.4732,5.14],[217.5229,-160.2892,5.14],[225.051,-153.6314,5.14],[226.8722,-145.7775,5.14],[233.3672,-149.0661,5.14]],'Theatre to roof')
  follow([[202.7117,-161.5659,0.823],[209.7776,-161.2944,0.823],[226.8442,-163.4693,0.823],[240.3508,-165.0733,0.823],[246.9279,-165.7122,0.823],[258.7037,-152.0845,0.823],[266.9726,-147.5982,0.823]],'Arcade to CC')
  follow([[205.3459,-143.5617,0.823],[209.5991,-147.2548,0.823],[213.2607,-150.4683,0.823],[219.0127,-149.4286,0.823],[219.6315,-147.5771,0.823],[225.0188,-139.3456,0.823],[232.5217,-136.471,0.823],[237.5536,-136.802,0.823],[243.056,-139.8202,0.823]],'Shop promenade')
  follow([[197.8471,-163.8756,5.14],[209.2067,-164.8545,5.14],[219.3465,-159.9241,5.14],[229.5077,-159.1212,5.14],[243.5285,-158.2344,5.14],[252.0098,-155.4262,5.14],[265.0278,-144.3117,5.14],[274.3491,-147.4917,5.14],[287.91,-150.5089,5.14]],'Theatre to CC')
})


test('The two slopes on Excellence Road connect both sidewalks with T8, T7, T6, T5 and T4',()=>{
  follow([[-12,91.8789,0.136],[6.69,92.37,0.136],[12.56,92.5238,0.136],[20.943,92.7434,0.136],[33,93.0593,1.1097],[55.93,93.66,2.9616],[68.14,93.9784,3.9477],[82.903,94.3635,5.14],[87.71,94.49,5.14],[93.32,93.9533,5.14],[98.79,93.43,5.14],[111.71,89.94,5.14],[126.85,86.39,5.14],[156.8,76.68,5.14],[193.92,65.28,5.14],[201.042,63.4183,5.14],[214.562,59.8842,3.6035],[232,55.3259,1.6218],[235.168,54.4978,1.2618],[238.81,53.5457,1.2618],[256.2,49,1.2618],[280.4,42.6797,1.2618],[294.03,39.12,1.2618],[311.681,39.1632,1.2618]],'Excellence Road pedestrian strip')
  follow([[-12,95.3401,0.136],[6.69,95.8312,0.136],[12.56,95.985,0.136],[20.943,96.2046,0.136],[33,96.5205,1.1097],[55.93,97.1212,2.9616],[68.14,97.4396,3.9477],[82.903,97.8247,5.14],[87.71,97.9512,5.14],[93.32,97.4291,5.14],[98.79,96.9058,5.14],[111.71,93.524,5.14],[126.85,89.9438,5.14],[156.8,80.3173,5.14],[193.92,68.8995,5.14],[201.042,66.9946,5.14],[214.562,63.4604,3.6035],[232,58.9021,1.6218],[235.168,58.074,1.2618],[238.81,57.122,1.2618],[256.2,52.5763,1.2618],[280.4,46.2558,1.2618],[294.03,42.6961,1.2618],[311.681,42.6232,1.2618]],'Excellence Road north side')
  follow([[-12,88.4217,0.136],[6.69,88.9128,0.136],[12.56,89.0666,0.136],[20.943,89.2862,0.136],[33,89.6021,1.1097],[55.93,90.2028,2.9616],[68.14,90.5213,3.9477],[82.903,90.9063,5.14],[87.71,91.0182,5.14],[93.32,90.4815,5.14],[98.79,89.8501,5.14],[111.71,86.3903,5.14],[126.85,82.7569,5.14],[156.8,73.0647,5.14],[193.92,61.7079,5.14],[201.042,59.8462,5.14],[214.562,56.3121,3.6035],[232,51.7538,1.6218],[235.168,50.9256,1.2618],[238.81,49.9736,1.2618],[256.2,45.4281,1.2618],[280.4,39.1078,1.2618],[294.03,35.664,1.2618],[311.681,35.7072,1.2618]],'Excellence Road teaching side')
  follow([[6.69,92.37,0.136],[8.614,88.004,0.136],[8.614,84.914,1.418],[10.753,71.436,1.418],[10.753,60.368,5.14],[12.386,57.68,5.14],[16.575,53.18,5.14],[16.541,47.62,5.14],[14.7,47.23,5.14]],'T8 west stair to clock')
  follow([[8.614,88.004,0.136],[8.614,84.914,1.418],[12.56,84.77,1.418],[16.1,86,1.418],[34.7,86,1.418],[42.87,86.1,1.418],[46.353,87.686,1.418],[48.092,87.686,1.418],[60.414,87.686,5.14],[65.343,88.776,5.14],[76.398,88.775,5.14],[82,87.551,5.14],[84.14,94.39,5.14]],'T8 lower entry walk')
  follow([[111.71,89.94,5.14],[121.22,82.68,5.14],[116.96,82.4,5.14],[111.82,74.01,5.14]],'T7 road crossing')
  follow([[156.8,76.68,5.14],[153.56,66.46,5.14],[144.18,24.11,5.14]],'T6 road crossing')
  follow([[193.92,65.28,5.14],[190.77,56.76,5.14],[186.61,57.85,5.14],[153.56,66.46,5.14]],'T5 road crossing')
  follow([[256.2,49,1.262],[255.473,44.312,1.262],[255.361,37.157,5.14],[255.343,35.604,5.14],[244.495,32.13,5.14],[226.4,47.63,5.14],[190.77,56.76,5.14]],'T4 gallery steps')
  follow([[8.614,88.004,0.136],[8.614,84.914,1.418],[12.56,84.77,1.418],[16.1,85.515,1.418],[45.371,85.593,1.418],[72.876,85.624,1.418],[81.345,85.567,1.418]],'T8 sheltered walk')
  follow([[86.191,37.963,12.23045],[80.491,58.196,12.23045],[77.633,60.332,12.23045]],'T8 upper bridge entrance')
  follow([[86.191,37.963,8.6934],[80.491,58.196,8.6934],[77.633,60.332,8.6934]],'T8 lower bridge entrance')
  follow([[14.7,47.23,5.14],[17.386,56.073,5.14],[19.532,59.41,5.14],[19.574,62.561,5.27],[60.779,63.094,5.27],[60.739,58.764,5.14],[89.93,53.16,5.14]],'T8 shaded porch')
  follow([[238.866,55.161,1.2618],[248.8,51.05,1.2618],[251.931,50.39,1.2618],[251.93,39.676,1.2618],[252.047,31.762,1.2618],[251.603,26.117,1.2618],[251.063,18.371,1.2618]],'V16 level approach across to T4')
  follow([[293,39.55,1.2618],[283,42.22,1.2618],[258.966,48.933,1.2618],[252.65,50.793,1.2618],[252.297,39.68,1.2618],[252.287,33.926,1.2618],[252.11,20.53,1.2618]],'V16 level east to T4')
  follow([[264,49.182,1.2618],[264,43.68,1.2618],[258.038,41.37,1.2618],[258.041,33.636,1.2618],[258.016,25.561,1.2618]],'V16 level wall to SSAC')
  follow([[190.77,56.76,5.14],[193.92,65.28,5.14],[198.18,68.02,5.14],[203.1,70.99,5.14]],'T5 across to V18')
})


test('The V17 and V20 passages connect the residence courts to both sides of the hill',()=>{
  follow([[55.93,93.66,2.9616],[57.16,136.71,2.681],[88.13,136.13,2.681],[93.04,173.04,2.681],[116.04,178.1,2.681]],'V22 to V20')
  follow([[83.92,94.39,5.14],[83.842,98.989,5.14],[83.756,103.506,2.681],[83.74,109.4,2.681],[88.98,109.59,2.681],[88.71,122.04,2.681],[88.13,136.13,2.681]],'V20 through passage')
  follow([[88.98,109.59,2.681],[95.18,109.55,2.681]],'V20 lobby')
  follow([[7.77,131.5,0.136],[20.04,166.05,0.136],[32.72,168.6,0.136],[56.32,169.81,2.681],[57.16,136.71,2.681]],'V21 to V19')
  follow([[126.06,182.39,2.681],[116.04,178.1,2.681],[123.25,145.44,2.681],[125.08,137.16,2.681],[125.29,120.89,2.681],[123.2,105.59,2.681],[128.614,104.833,5.14],[129.71,104.67,5.14]],'V20 to V18')
  follow([[125.08,137.16,2.681],[141.44,128.05,5.14],[143.21,131.56,5.14],[168.69,135.11,5.14],[188.03,137.8,5.14],[193.79,148.75,5.14],[206.51,154.97,5.14]],'V20 to V17')
  follow([[123.25,145.44,2.681],[131.74,155.96,5.14],[131.45,168.03,5.14],[131.14,180.69,5.14]],'V19 to V17')
  follow([[116.04,178.1,2.681],[126.06,182.39,2.681],[125.74,197.09,3.91],[128.29,197.13,3.91],[129,180.45,5.14],[131.14,180.69,5.14]],'V19 return stair')
  follow([[193.92,65.28,5.14],[198.18,68.02,5.14],[202.46,80.49,5.14],[202.57,88.884,5.14],[205.19,96.681,5.14],[219.08,132.27,5.14],[215.68,145.82,5.14],[206.51,154.97,5.14],[197.55,163.93,5.14],[178.62,180.11,5.14],[173.45,185.07,5.14],[163.02,195.11,5.14],[153.45,195.36,5.14]],'V18 east walk')
  follow([[168.69,135.11,5.14],[171.2,144.7,5.14],[172.94,152.01,5.14],[177.27,170.09,5.14],[178.62,180.11,5.14]],'V17 east passage')
  follow([[172.94,152.01,5.14],[165.55,154.05,5.14]],'V17 lobby')
  follow([[173.45,185.07,5.14],[150.69,181.3,5.14],[134.58,180.99,5.14],[132.84,180.66,5.14],[131.14,180.69,5.14]],'V17 west passage')
  follow([[126.85,86.39,5.14],[129.71,104.67,5.14],[141.44,128.05,5.14],[143.21,131.56,5.14],[144.92,148.24,5.14],[131.74,155.96,5.14],[131.45,168.03,5.14],[131.14,180.69,5.14],[130.48,206.78,5.14],[148.98,208.2,5.14],[165.12,202.01,5.14]],'V18 service lane')
  follow([[197.55,163.93,5.14],[227.86,161.56,9.788],[234.41,159.16,9.788],[216.28,90.81,9.788]],'V17 to V15')
  follow([[165.12,202.01,5.14],[227.86,161.56,9.788],[234.41,159.16,9.788],[290.03,141.88,9.788],[303.76,130.97,9.788],[317.37,118.49,9.788],[321.1,116.35,9.788]],'V16 service lane')
})


test('T29 passages, the V26 turn and the two dining floors',()=>{
  follow([[-41.14,109.31,0.134],[-41.0525,105.9321,0.134],[-40.9116,100.495,2.525],[-40.8567,98.3767,2.525],[-40.7158,92.9395,4.917],[-40.6609,90.8212,4.917],[-40.52,85.384,7.308],[-40.38,79.98,7.308],[-38.78,63.24,7.308],[-41.77,60.37,7.308],[-40.82,56.82,7.308],[-45.57,47.81,7.308],[-51.27,37.4,7.308]],'T29 north arch')
  follow([[-102.5,45.33,0.134],[-102.0364,46.1546,0.134],[-100.2125,49.3991,1.747],[-99.5245,50.623,1.747],[-97.9471,53.429,3.36],[-97.48,54.26,3.36],[-96.11,53.59,3.36],[-87.79,49.47,3.36],[-87.673,49.4047,3.36],[-84.0249,47.3683,5.551],[-82.8959,46.738,5.551],[-79.2548,44.7055,7.308],[-78.6,44.34,7.308],[-66.77,66.39,7.308]],'V26 from Xinmengyuan')
  follow([[-80.05,-30.75,0.134],[-62.28,-8.08,3.36],[-54.33,2.07,3.36],[-58.4703,6.7252,3.36],[-62.2544,10.9799,5.334],[-64.4953,13.4995,5.334],[-68.2794,17.7542,7.308],[-71.94,21.87,7.308],[-83.66,34.89,7.308],[-78.6,44.34,7.308]],'V25 from south')
  follow([[-62.28,-8.08,3.36],[-91.73,26.12,3.36],[-82.85,42.02,3.36],[-84.82,43.17,3.36],[-94.83,48.98,3.36],[-97.89,50.53,3.36],[-96.11,53.59,3.36]],'T29 commercial passage')
  follow([[-84.82,43.17,3.36],[-84.43,43.85,3.36],[-82.52,42.81,3.84],[-81.88,43.97,3.84],[-71.71,62.11,3.84],[-70.9,63.57,3.84],[-74.834,67.424,3.84],[-74.617,69.886,3.84],[-78.903,70.463,3.84],[-81.57,70.526,3.84],[-85.331,70.745,3.84],[-86.122,72.913,3.84]],'Dining passage below V26 stairs')
  follow([[-86.122,72.913,3.84],[-93.79,75.33,3.84],[-93.73,84.306,3.84],[-92.51,85.778,3.84],[-74.28,84.539,3.84]],'Dining terrace north and west')
  follow([[-83.66,34.89,7.308],[-78.6,44.34,7.308],[-66.77,66.39,7.308],[-62.88,74.72,7.308],[-54.89,72.25,7.308],[-45,75.51,7.308],[-40.38,79.98,7.308]],'V26 to T29 garden')
  follow([[-59.05,51.84,7.308],[-66.77,66.39,7.308],[-70.58,72.19,7.308],[-84.1,78.7,7.308]],'T29 garden to dining roof')
  follow([[-30.52,48.54,7.308],[-29.42,27.87,7.308]],'V25 clock court')
  follow([[-45.57,47.81,7.308],[-51.27,37.4,7.308],[-46.01,32.74,7.308],[-40.21,28.37,7.308],[-29.42,27.87,7.308]],'V25 gallery')
  follow([[-12.04,25.75,0.134],[-13.77,46.75,0.134],[-14.69,60.34,0.134],[-15,79.31,0.134],[-14.24,91.82,0.134]],'Red bridge underpass')
})


test('four parallel beds leave open paths on both sides and between the two stairs',()=>{
  follow([[200.462,-41.46,5.14],[210.164,-45.086,1.2968],[215.1595,-46.6302,1.2968],[219.3966,-36.3187,1.2968],[222.3366,-27.7942,1.2968],[222.9416,-22.631,1.2968],[223.6665,-20.6863,1.2968],[227.9335,-11.8297,5.14],[228.3018,-10.928,5.14]],'society stair from library steps')
  follow([[197.27,-40.51,5.14],[203.48,-31.608,5.14],[206.605,-26.401,5.14],[211.775,-24.751,5.14],[194.478,-5.205,5.14]],'library gallery and under T5')
  follow([[232.588,-58.0456,1.2968],[226.5079,-54.4356,1.2968],[219.818,-51.016,1.2968],[214.2012,-48.584,1.2968],[215.1595,-46.6302,1.2968],[219.3966,-36.3187,1.2968],[222.3366,-27.7942,1.2968]],'waterside to T4 beds')
  follow([[209.1092,-41.2316,1.2968],[210.83,-37.1721,1.2968],[213.9642,-29.6315,1.2968],[216.1815,-24.8439,1.2968],[217.1515,-23.6671,1.2968],[219.9393,-21.7513,1.2968],[222.9416,-22.631,1.2968]],'society to first garden aisle')
  follow([[220.9089,-49.2094,1.2968],[223.5286,-42.7816,1.2968],[225.1352,-38.7364,1.2968],[228.3257,-31.1802,1.2968],[229.7546,-27.9611,1.2968],[223.5617,-25.3026,1.2968]],'quay between T4 planters')
})


test('The lane beside V28 and approaches from Virtue Road stay connected',()=>{
  follow([[-31.82,-72.84,0.134],[-33.86,-70.22,0.134],[-36.18,-67.69,0.134],[-38.78,-65.26,0.134],[-80.05,-30.75,0.134],[-126.76,8.3,0.134],[-131.84,12.55,0.134],[-148.05,26.1,0.134],[-133.47,46.68,0.134],[-116.88,94.78,0.134]],'South residential entrance')
  follow([[-70.29,-148.17,0.134],[-64.31,-141.8,0.134],[-59.88,-137.09,0.134],[-58.54,-135.67,0.134],[-54.49,-130.66,0.134],[-50.84,-125.1,0.134],[-46.97,-116.93,0.134],[-31.82,-72.84,0.134],[-27.73,-60.94,0.134],[-26.12,-54.8,0.134],[-14.74,-11.39,0.134],[-13.23,-2.3,0.134],[-11.84,13.67,0.134],[-12.04,25.75,0.134],[-13.77,46.75,0.134],[-14.69,60.34,0.134],[-15,79.31,0.134],[-14.24,91.82,0.134]],'Virtue road under bridge')
  follow([[28.09,-125.59,5.14],[-5.56,-97.68,1.95],[-23.98,-82.4,0.247],[-27.15,-79.15,0.134],[-29.47,-76.37,0.134],[-31.82,-72.84,0.134]],'Changsheng to V28')
  follow([[-26.12,-54.8,0.134],[5.48,-68.84,5.14]],'Virtue Road to T3')
})


test('The clock crossing, edges and routes to the planted roof stay connected',()=>{
  follow([[81.35,-6.07,5.4278],[74.57,-3.51,5.14],[52.42,6.5,5.14],[42.92,-3.57,5.14],[26.25,9.49,5.14],[19,13.22,5.14]],'Lychee court to red walk')
  follow([[121.22,82.68,5.14],[103.01,81.55,5.14],[89.93,53.16,5.14],[55.01,50.37,5.14],[14.7,47.23,5.14],[19,13.22,5.14],[19.96,-27.58,5.14],[28.31,-30.78,5.14],[74.76,-48.52,5.14]],'T7 across the green to T3')
  follow([[74.76,-48.52,5.14],[68.6,-27.31,5.212],[75.36,-22.76,5.4051],[84.73,-16.43,6.1429],[87.61,-14.5,6.3703],[81.35,-6.07,5.4058]],'T3 to lawn fork')
  follow([[81.35,-6.07,5.4278],[70.33,9.47,5.14],[55.86,32.12,5.14],[55.01,50.37,5.14]],'Lawn fork to T8')
  follow([[2.5,49.22,5.14],[14.7,47.23,5.14]],'Bridge landing to T8')
  follow([[-38.2,47.819,7.31],[-30.52,48.54,7.31],[-18.92,48.779,7.36],[-8.1,49.6,6.279],[2.717,49.22,5.2],[14.7,47.23,5.14],[55.01,50.37,5.14],[89.93,53.16,5.14]],'V25 via bridge and T8')
  follow([[-18.6832,46.8773,7.3338],[-16.5458,47.1406,7.1212],[-14.429,47.353,6.9107],[-12.3113,47.5171,6.7001],[-10.1929,47.6331,6.4894],[-8.0735,47.7009,6.2786],[-5.9531,47.7204,6.0677],[-3.8316,47.6918,5.8568],[-1.709,47.6149,5.6457],[0.4148,47.4899,5.4345],[2.5612,47.3148,5.221]],'Clock bridge -1')
  follow([[-18.9175,48.7789,7.357],[-16.7586,49.0448,7.1423],[-14.5987,49.2616,6.9275],[-12.4378,49.4291,6.7126],[-10.2759,49.5474,6.4976],[-8.1129,49.6166,6.2825],[-5.949,49.6365,6.0673],[-3.784,49.6073,5.852],[-1.618,49.5289,5.6366],[0.549,49.4013,5.4211],[2.717,49.2245,5.2055]],'Clock bridge 0')
  follow([[-19.1517,50.6806,7.3803],[-16.9714,50.9491,7.1635],[-14.7684,51.1702,6.9444],[-12.5642,51.341,6.7252],[-10.3588,51.4618,6.5059],[-8.1524,51.5323,6.2865],[-5.9449,51.5526,6.0669],[-3.7364,51.5228,5.8473],[-1.527,51.4428,5.6276],[0.6832,51.3127,5.4078],[2.8727,51.1341,5.19]],'Clock bridge 1')
})


test('Shop approaches reach the right floor',()=>{
  follow([[-110.03,42.088,0.134],[-106.2,40.91,0.134],[-104.58,41.712,0.134],[-102.5,45.33,0.134]],'V26 street to two-level stair')
  follow([[-74.77,56.62,3.84],[-71.71,62.11,3.84],[-70.91,63.57,3.84]],'Activity centre restaurant entrance')
  follow([[218.501,-152.206,0.823],[220.61,-148.619,0.823],[222.763,-145.835,0.823],[224.148,-142.762,0.823],[227.606,-133.667,0.823]],'Lake shop and light')
})


test('The circle leads to University Hall and around the library above the low timber walk',()=>{
  follow([[232.1098,-147.8336,5.14],[228.2853,-145.7232,5.14],[223.8095,-155.2075,5.14],[217.5229,-160.2892,5.14],[205.5381,-161.4573,5.14],[189.0143,-173.4141,5.14],[181.4862,-180.072,5.14],[174.5832,-184.5829,5.14],[176.3764,-194.4209,5.14],[175.0718,-197.3015,5.14]],'Round terrace to University Hall')
  follow([[175.0718,-197.3015,5.14],[168.3054,-186.947,5.14],[163.6191,-179.7182,5.14],[135.5713,-154.9177,5.14],[141.9719,-142.1185,5.14],[145.7166,-138.7662,5.14],[135.8548,-128.9581,5.14],[123.0124,-116.6434,5.14],[143.174,-132.8873,5.14],[150.2729,-124.2646,5.14],[152.889,-120.8948,5.14],[166.1924,-107.6323,5.14],[172.7764,-94.635,5.14],[176.0648,-87.213,5.14]],'University Hall through T1 to LRC')
  follow([[176.0648,-87.213,5.14],[175.8156,-92.8836,5.14],[179.4377,-93.5936,5.14],[183.3374,-88.8229,5.14],[191.2808,-82.9176,5.14],[194.9849,-77.9521,5.14],[200.3569,-70.2081,5.14],[204.1473,-64.1573,5.14],[205.9715,-57.2126,5.14],[201.7953,-51.9307,5.14],[193.4644,-46.4786,5.14]],'LRC railing over water')
  follow([[199.607,-89.0195,0.823],[208.1261,-66.8781,0.823]],'LRC low landing')
})
