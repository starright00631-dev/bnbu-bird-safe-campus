import {Raycaster,Vector3} from 'three'
import {buildField,maskFromTexture,zones,startPane,plantExample} from './study-field.js'
import {studyVisual} from './study-visual.js'
import {glintExample,clearApproach} from './study-math.js'
import {sceneView} from './study-camera.js'
import {trialModel,launchTest,record,report,readTrial,defaults,limits} from './study-trial.js'
import {outcomes,sunlight,names,palette,layers,plantColors,clock,pct,markup,paneOptions,districtNames} from './study-panel.js'
import {$} from './text.js'

const zonesAt={arts:'artsSide',lrc:'lake',link:'deck'}
const viewNames={
  arts:['See the lawn and hedge in the glass','查看草坪和绿篱的倒影'],
  lrc:['See pink flowers in the glass','查看粉色花朵的倒影'],
  link:['See shrubs in the bridge glass','查看连桥玻璃中的灌木倒影']
}
const grid=v=>new Vector3(v.x,-v.z,v.y)
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const set=(key,s)=>$(key).textContent=s
const press=(el,on)=>el.setAttribute('aria-pressed',String(on))
const fix=v=>v.toFixed(2)
const degree=v=>v==null?'—':v.toFixed(1)+'°'
const label=(s,t)=>districtNames[s.district]+' · '+t(...zones[s.zone].slice(1))+' '+(s.index+1)

export function windowStudy({engine,data,canvas,nav,t,clear,refresh}){
  const el=$('labSheet')
  let field,solve,visual,allowed,restore,pane,settings,trial,held,mode
  let loop=0,timer=0,finished=false,spot=0
  const hash=data.model.sha256
  const active=()=>!el.hidden
  const chooseArea=id=>select(startPane(field,id))
  function message(s){
    clearTimeout(timer)
    set('labMsg',s)
    $('labMsg').hidden=false
    timer=setTimeout(()=>{$('labMsg').hidden=true},4000)
  }
  function init(){
    if(field)return
    const {objects,crown,spray}=engine.studyGeometry()
    field=buildField(objects,{leaf:maskFromTexture(crown,.29),spray:maskFromTexture(spray,.235)})
    allowed=launchTest(data,nav.ground)
    solve=trialModel(field,allowed)
    visual=studyVisual(engine,field.cast)
  }
  function open(area){
    if(active()||!clear())return
    init()
    restore={view:nav.view,walk:nav.walk,lens:nav.lens,wide:nav.wide,plans:engine.plans}
    engine.plans=false
    el.innerHTML=markup(t)
    el.hidden=false
    $('app').classList.add('studying')
    $('labOpen').setAttribute('aria-expanded','true')
    engine.resize()
    settings={...defaults}
    held=null
    mode='context'
    connect()
    chooseArea(area||zonesAt.arts)
    $('labExit').focus({preventScroll:true})
  }
  function close(){
    if(!active())return
    stop()
    clearTimeout(timer)
    visual.hide()
    $('app').classList.remove('studying')
    $('labOpen').setAttribute('aria-expanded','false')
    el.hidden=true
    el.replaceChildren()
    engine.plans=restore.plans
    engine.resize()
    nav.jump(restore.view,{...restore,animate:false,exact:true})
    refresh()
    $('labOpen').focus({preventScroll:true})
  }
  function select(p){
    pane=p
    spot=0
    // Retain conditions across panes for comparisons, including
    // obstructed approaches. Never erase a blocked trial silently.
    for(const b of el.querySelectorAll('[data-area]'))press(b,b.dataset.area===p.district)
    $('labZone').innerHTML=paneOptions(t,field,p.district)
    $('labZone').value=p.zone
    const total=field.zones[p.zone].length
    $('labIndex').max=total
    $('labIndex').value=p.index+1
    set('labCount','/ '+total)
    set('labDims',fix(p.width)+' × '+fix(p.height)+' m')
    $('labPlantExample').hidden=!plantExample(field,p.district)
    set('labPlantLabel',t(...viewNames[p.district]))
    $('labMsg').hidden=true
    update(true)
  }
  function step(by){
    const list=field.zones[pane.zone]
    select(list[(list.length+pane.index+by)%list.length])
  }
  function pick(x,y){
    const b=canvas.getBoundingClientRect(),r=new Raycaster()
    r.setFromCamera({x:2*(x-b.left)/b.width-1,y:1-2*(y-b.top)/b.height},engine.camera)
    const from=grid(r.ray.origin),dir=grid(r.ray.direction)
    const h=field.cast(from,dir)
    const p=h&&field.panels.get(h.code)
    if(p&&dir.dot(p.normal)<-.02){select(p);return}
    message(t('Tap the outer glass. Frames, branches and other buildings can block it.','请点选玻璃外侧。窗框、树枝或其他建筑可能挡住玻璃。'))
  }
  function frame(){
    const {center:c,normal:n}=pane
    const ratio=Math.min(engine.camera.aspect,1.65)
    let origin,target=c.clone(),fov=45
    if(mode==='eye'){
      origin=trial.views[spot].eye.clone()
      fov=Math.max(22,Math.min(82,Math.atan2(Math.max(pane.height,pane.width/ratio)*.69,origin.distanceTo(c))*360/Math.PI))
      // Near a large pane a glint may be far outside a centred camera's
      // view. Aim at the actual unobstructed ray, including a limb ray.
      const glint=trial.views[spot].glintPoint
      if(glint){
        const toCentre=c.clone().sub(origin).normalize(),toSpot=glint.clone().sub(origin).normalize()
        const limit=fov*Math.PI/360*Math.min(1,ratio)
        if(toSpot.angleTo(toCentre)>limit*.65)target.copy(glint)
      }
    }else if(mode==='inspect'){
      origin=c.clone().addScaledVector(n,.93)
      fov=45
    }else{
      nav.jump(sceneView(pane,trial.result,engine.camera.aspect,field.cast),{animate:false,exact:true})
      return
    }
    nav.jump([...origin.toArray(),...target.toArray(),fov],{animate:false,exact:true})
  }
  function sync(){
    for(const [key,[,,,unit]] of Object.entries(limits)){
      $('lab-'+key).value=settings[key]
      set('val-'+key,key==='minute'?clock(settings.minute):settings[key]+unit)
    }
    $('lab-date').value=settings.date
    for(const key of ['dots','guides'])$('lab-'+key).checked=settings[key]
    $('labDotNote').hidden=!settings.dots
    for(const b of el.querySelectorAll('[data-eye]')){
      press(b,mode===b.dataset.eye)
      b.disabled=b.dataset.eye==='eye'&&!trial.result
    }
  }
  function summary(r){
    const {flight:f,settings:s}=r
    return label({...r.pane,district:zones[r.pane.zone][0],index:r.pane.number-1},t)+' · '+clock(s.minute)+
      ' · '+t(...outcomes[f.outcome])+' · '+fix(f.seconds)+' s · '+
      pct(r.mirror.counts.plants/r.mirror.total)+' '+t('plants','绿植')+
      (r.solar.glintFromStart?' · '+t('glint','反光'):'')+(s.dots?' · '+t('dots','圆点'):'')+
      (held?' · '+s.steer+'°':'')
  }
  function renderSpots(){
    const names=[t('Start','起点'),t('Halfway','中途'),t('90% along','行程 90%')]
    $('labSpots').replaceChildren(...trial.views.map(({samples:m},i)=>{
      const b=document.createElement('button')
      const value=document.createElement('b')
      value.textContent=pct(m.counts.plants/m.total)
      b.append(names[i],value)
      press(b,i===spot)
      b.onclick=()=>{mode='eye';spot=i;update(true)}
      return b
    }))
    const v=trial.views[spot]
    const text=fix(v.meters)+' m · '+fix(v.seconds)+' s · '+(v.glint?t('Glint','可见反光'):t('No glint','无反光'))
    set('labAt',text)
    return names[spot]+' · '+text+' · '+pct(v.samples.counts.plants/v.samples.total)+' '+t('plants','绿植')
  }

  function reflectMap(m){
    const detail=$('labPlantDetail').checked
    $('labSurfaces').hidden=detail
    $('labLayers').hidden=!detail
    $('labPlantNote').hidden=!detail
    $('labMapNote').hidden=detail
    const pixels=$('labPixels')
    const ctx=pixels.getContext('2d')
    m.cells.forEach((key,i)=>{
      ctx.fillStyle=detail ? plantColors[m.layers[i]]??'#dae3ea' : palette[key]
      ctx.fillRect(i%m.cols,Math.floor(i/m.cols),1,1)
    })
    const breakdown=detail?m.plantCounts:m.counts
    const description=[]
    for(const [key,value] of Object.entries(breakdown)){
      const percent=pct(value/m.total)
      set((detail?'layer-':'key-')+key,percent)
      description.push(t(...(detail?layers:names)[key])+' '+percent)
    }
    pixels.setAttribute('aria-label',description.join(', '))
    set('labPlantNote',t('Plants in ','共有 ')+m.counts.plants+t(' of 280 points. Grey means other surfaces or blocked views. Modelled ground includes planted roofs.',' / 280 个采样点反射植被。灰色表示其他表面或遮挡。地被包含绿化屋顶。'))
  }

  function present(){
    const {sun,trace,light:l,result:r,paths,times}=trial
    const m=trial.views[spot]?.samples
    const c={sun:'#e3a233',shade:'#86949e',behind:'#d1dfe7',night:'#334f68'}
    const stops=trace.flatMap(({state},j)=>{
      if(j>0&&trace[j-1].state===state)return []
      const p=(100*j/trace.length).toFixed(2)+'%'
      return j?[c[trace[j-1].state]+' '+p,c[state]+' '+p]:[c[state]+' 0%']
    })
    $('lab-minute').style.setProperty('--hours','linear-gradient(to right,'+stops.join(',')+')')
    set('labLit',t(...sunlight[l.state]))
    set('labSun',l.state==='sun'?pct(l.solarReflectance)+t(' reflected',' 反射'):t('Sun height ','太阳高度 ')+degree(sun.altitude))
    set('labGlint',!r?'—':l.glint?t('Glint at start','起点可见反光'):t('No glint at start','起点无直射反光'))
    $('labGlint').classList.toggle('is-lit',!!r&&l.glint)
    $('labFixed').hidden=!r
    const next=times.find(v=>v>settings.minute)??times[0]
    const toTime=$('labNextTime')
    toTime.hidden=!times.length
    set('labWhen',times.length?t('Glint from this start','此起点可见反光的时刻'):
        t('No glint here in the 5-minute checks.','每五分钟测试一次，此起点未见反光。'))
    if(times.length){
      toTime.textContent=t('Show ','查看 ')+clock(next)+' ›'
      toTime.onclick=()=>{settings.minute=next;mode='eye';spot=0;update(true)}
    }
    set('labPhysics',t('Solar altitude ','太阳高度角 ')+degree(sun.altitude)+t(', azimuth ','，方位角 ')+degree(sun.azimuth)+
      t('. Incidence at centre ','。中心入射角 ')+degree(l.incidence)+t('. Reflected fraction of direct normal light ','。相对法向直射光的反射比例 ')+pct(l.direct)+
      (r?t('. Mean reflectance at visible samples ','。可见采样点平均反射率 ')+pct(m.visibleReflectance):'')+t('.','。'))
    $('labBlocked').hidden=!!r&&(r.kind==='selected'||settings.steer!==0)
    set('labReason',!r?t('Start inside the model','起点位于建筑或地面内'):
        r.kind==='plants'?t('Plant in the way','绿植遮挡'):t('Centre line blocked','中心路线受阻'))
    $('labMirror').hidden=$('labAnalysis').hidden=!r
    $('labRun').disabled=!r
    $('labHold').disabled=!r&&!held
    $('labSave').disabled=!r
    set('labHold',held?t('Clear A','清除 A'):t('Keep as A','保留为 A'))
    $('labCompare').hidden=!held
    if(held)set('labCompare','A   '+summary(held))
    set('labFirst',r?t(...outcomes[r.kind]):t('Move the start','请移动起点'))
    set('labTravel',r?fix(r.meters)+' m · '+fix(r.time)+' s':'')
    $('labKeyline').hidden=mode!=='context'||!settings.guides
    $('labKeyline').classList.toggle('withoutSun',l.state!=='sun')
    if(!r){
      set('labLive',t('Start inside terrain or a building. Adjust distance or elevation.','起点在地面以下或建筑内，请调整距离或仰角。'))
      return
    }
    reflectMap(m)
    const spotSummary=renderSpots()
    set('labLive',spot?spotSummary:(held?'B   ':'')+summary(record(pane,settings,trial)))
    $('labCompare').hidden=!held||spot!==0
    $('labSweep').replaceChildren(...paths.map(({kind,steer})=>{
      const b=document.createElement('button')
      b.title=steer+'° · '+t(...outcomes[kind])
      b.setAttribute('aria-label',b.title)
      b.dataset.hit=kind
      press(b,steer===settings.steer)
      b.onclick=()=>{settings.steer=steer;update()}
      return b
    }))
    const kinds=[...new Set(paths.map(p=>p.kind))]
    $('labSweepKey').replaceChildren(...kinds.map(k=>{
      const label=document.createElement('span')
      label.dataset.hit=k
      label.textContent=t(...outcomes[k])
      return label
    }))
    set('labSweepText',paths.filter(p=>p.kind==='selected').length+t(' to this pane · ',' 条接触所选玻璃 · ')+
      paths.filter(p=>p.kind==='otherGlass').length+t(' to other glass',' 条接触其他玻璃'))
  }
  function update(reframe=false){
    stop()
    trial=solve(pane,settings)
    if(!trial.result&&mode==='eye'){mode='context';reframe=true}
    if(mode!=='eye'||!trial.views[spot])spot=0
    sync();present()
    const isolated=$('labOnly').checked&&!!trial.result
    $('labIsolated').hidden=$('labOnlyNote').hidden=!isolated
    visual.update(pane,trial.result,trial.sun,trial.light,settings,mode,trial.views[spot]?.eye,isolated)
    if(reframe||mode==='eye')frame()
    nav.request()
  }
  function stop(){
    if(loop)cancelAnimationFrame(loop)
    loop=0;finished=false
    $('labRun').querySelector('span').textContent=t('Run flight','模拟飞行')
  }
  function run(){
    if(!trial.result)return
    if(loop){update(true);return}
    settings.guides=true
    mode='context'
    update(true)
    const duration=trial.result.time*1000
    const caption=$('labRun').querySelector('span')
    caption.textContent=t('Stop','停止')
    let start=null
    function tick(now){
      start??=now
      const fraction=reduced.matches?1:Math.min(1,(now-start)/duration)
      visual.move(fraction,(now-start)/1000)
      if(fraction<1){
        nav.request(true)
        loop=requestAnimationFrame(tick)
      }else{
        loop=0;finished=true
        nav.request()
        caption.textContent=t('Replay','重播')
        message(t(...outcomes[trial.result.kind])+' · '+fix(trial.result.time)+' s')
      }
    }
    loop=requestAnimationFrame(tick)
  }
  function save(){
    if(!trial.result)return
    const items=[record(pane,settings,trial)]
    if(held)items.unshift(held)
    const file=new Blob([JSON.stringify(report(hash,items),null,2)],{type:'application/json'})
    const a=document.createElement('a')
    a.href=URL.createObjectURL(file)
    a.download='BNBU-simulation-'+pane.zone+'-'+(pane.index+1)+'-'+settings.date+'.json'
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),2000)
  }
  async function load(){
    const file=$('labFile').files[0]
    if(!file)return
    $('labFile').value=''
    try{
      if(file.size>256*1024)throw new Error('File size')
      const raw=await file.text()
      if(!active())return
      const inputs=readTrial(JSON.parse(raw),hash,field)
      const records=inputs.map(({pane,settings})=>record(pane,settings,solve(pane,settings)))
      held=records.length===2?records[0]:null
      settings=inputs.at(-1).settings
      $('labOnly').checked=false
      mode='context'
      select(inputs.at(-1).pane)
      message(t('Recalculated from saved inputs.','已按保存的条件重新计算。'))
    }catch(e){
      if(!active())return
      if(e.message==='Covered glass')message(t('This older trial uses covered glass. Replay it in version 1.1.0.','旧实验选中了被结构遮盖的玻璃。请用 1.1.0 版本查看。'))
      else message(t('Choose a simulation saved with this campus model.','请选择同一校园模型保存的实验文件。'))
    }
  }
  function connect(){
    for(const b of el.querySelectorAll('[data-area]'))b.onclick=()=>chooseArea(zonesAt[b.dataset.area])
    for(const b of el.querySelectorAll('[data-eye]'))b.onclick=()=>{mode=b.dataset.eye;spot=0;update(true)}
    $('labPrev').onclick=()=>step(-1)
    $('labNext').onclick=()=>step(1)
    $('labZone').onchange=e=>chooseArea(e.target.value)
    $('labIndex').onchange=e=>select(field.zones[pane.zone][Number(e.target.value)-1]||pane)
    $('labIndex').onkeydown=e=>{if(e.key==='Enter')e.target.blur()}
    $('labPlus').onclick=()=>nav.zoom(.75)
    $('labMinus').onclick=()=>nav.zoom(1.33)
    $('labExit').onclick=close
    $('labReset').onclick=()=>{
      settings={...defaults};mode='context';held=null
      $('labOnly').checked=false
      $('labPlantDetail').checked=false
      chooseArea(pane.zone)
      $('labScroll').scrollTop=0
    }
    $('labPlantExample').onclick=()=>{
      const example=plantExample(field,pane.district)
      if(!example)return
      settings={...settings,...example.approach}
      mode='eye'
      $('labOnly').checked=true
      $('labPlantDetail').checked=true
      select(example.pane)
      $('labMirror').scrollIntoView({block:'center'})
      message(t('Example pane and flight path loaded.','已切换到示例玻璃和飞行路线。'))
    }
    $('labPlantDetail').onchange=()=>reflectMap(trial.views[spot].samples)
    $('labOnly').onchange=()=>{
      if($('labOnly').checked)mode='eye'
      update(true)
    }
    $('labAim').onclick=()=>{settings.steer=0;update()}
    $('labRun').onclick=run
    $('labClear').onclick=()=>{
      const alternative=clearApproach(pane,settings,field.cast,allowed)
      if(!alternative){
        message(t('No clear centre path found. Try a neighbouring pane.','未找到到玻璃中心的畅通路径，请尝试相邻窗格。'))
        return
      }
      settings=alternative;mode='context';update(true)
      message(t('Moved the start and aimed at the centre.','已移动起点并对准中心。'))
    }
    $('labAlign').onclick=()=>{
      const s=glintExample(pane,settings,trial.trace,field.cast,allowed)
      if(!s){message(t('No clear centre reflection in the tested range. Try another pane or date.','测试范围内没有找到无遮挡的中心反光。请换窗或日期。'));return}
      settings=s;mode='eye';spot=0;update(true)
      message(t('Aligned to the reflected sun at ','已对准太阳反光 ')+clock(s.minute)+' · '+s.distance+' m')
    }
    $('labHold').onclick=()=>{
      held=held?null:record(pane,settings,trial)
      if(spot){spot=0;update(true)}else present()
    }
    $('labSave').onclick=save
    $('labLoad').onclick=()=>$('labFile').click()
    $('labFile').onchange=load
    $('lab-date').onchange=e=>{
      if(e.target.validity.valid)settings.date=e.target.value
      else message(t('Use a valid date from 2000 to 2099.','请使用 2000 至 2099 年的有效日期。'))
      update()
    }
    for(const input of el.querySelectorAll('[data-setting]'))input.oninput=()=>{
      const key=input.dataset.setting
      settings[key]=input.type==='checkbox'?input.checked:Number(input.value)
      update(mode==='context'&&['angle','pitch','distance','steer'].includes(key))
    }
  }
  return {open,close,pick,resize(){if(active())frame()},get active(){return active()},
    get status(){return !active()?null:{
      id:pane.id,zone:pane.zone,number:pane.index+1,count:field.panels.size,mode,held:!!held,
      running:!!loop,finished,settings:{...settings},light:trial.light.state,
      spotCounts:trial.views[spot]?.samples.counts,plantCounts:trial.views[spot]?.samples.plantCounts,
      plantDetail:$('labPlantDetail').checked,
      glintTimes:trial.times,spot,isolated:!$('labIsolated').hidden,approach:trial.views.map(v=>v.fraction),
      glint:!!trial.result&&trial.light.glint,first:trial.result?.kind,counts:trial.samples?.counts
    }}}
}
