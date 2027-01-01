import {photoComparison, saveView} from './photographs.js'
import {unpack,galleryAssets} from './assets.js'
import {visitFiles} from './visits.js'
import {makeCampus} from './engine.js'
import {Navigation,toLocal} from './navigation.js'
import {Locator,Markers,short} from './map.js'
import {brand,icon,esc} from './icons.js'
import {$,label,head,action,external,sourceList,siteNote,district,status} from './text.js'
import {finder} from './find.js'
import {fieldbook} from './field.js'
import {nearbyTour,tourList} from './tour.js'
import {studySites} from './study-field.js'
import {windowStudy} from './study.js'
import {tangent} from './lens.js'

// Preserve separate street, shop, and garden walk starts at multi-level sites.
const approaches={
 V26:['xinmeng','goethe'],T29:['zhuole','raised'],T29_SSAC_PODIUM:['zhuole','xinmeng'],
 V25:['redspan','redwalk','chime'],QUAY:['seven','round','gardensteps'],V16:['shelf','portico','woodland'],
 CC:['islandpalms'],P2_CIRCULAR_COMMONS:['orangebed'],T7:['door404','door403'],V18:['v18street','eastpath'],V22:['v22street'],V28:['shakespeare'],
 HALL:['hallplaza','round'],LRC:['terraces','librarystair','lowdeck','covered'],T5:['watercourt','colonnade','upper'],T4:['society','upper']
}
const shopApproach={11155323617:'xinmeng',11146188481:'zhuole',11141455262:'seven',11160357959:'cafedoor'}
const onFoot=new Set(['door404','door403','redspan','round','xinmeng','goethe','zhuole','seven','cafedoor','chime','gardensteps','portico','eastpath','v22street','shakespeare','terraces','librarystair','covered','colonnade','upper','society'])
const startTime=performance.now()
const canvas=$('world')
const compact=()=>matchMedia('(max-width:760px)').matches
let lang=navigator.language.startsWith('zh')?'zh':'en'
const t=(en,zh)=>lang==='zh'?zh:en
const title=(obj)=>t(obj.en||obj.name,obj.name||obj.cn||obj.en)
let toastTimer
function toast(message){
 clearTimeout(toastTimer)
 $('toast').textContent=message
 $('toast').hidden=false
 toastTimer=setTimeout(()=>{$('toast').hidden=true},3480)
}

const research=document.documentElement.hasAttribute('data-research')
const credits=document.documentElement.hasAttribute('data-credits')
let galleryData
function failed(err){
 console.error(err)
 $('splash').hidden=false
 const webgl=t('Use a current browser with WebGL 2 and graphics acceleration enabled. Close other 3D tabs and reload.','请使用支持 WebGL 2 的新版浏览器并开启硬件加速。关闭其他三维页面后刷新。')
 const gzip=t('Update your browser to open this compressed offline model.','请更新浏览器以打开离线压缩模型。')
 $('loading').textContent=err.message==='gzip'?gzip:webgl
 document.querySelector('.line').hidden=true
 $('splash').classList.add('fallback')
 const block=$('splashText')
 if(galleryData){
   const {directory,preview}=galleryData
   const figures=Object.entries(directory).map(([id,labels])=>
     '<figure><img alt="" src="data:image/jpeg;base64,'+preview[id]+'"><figcaption>'+esc(t(labels.en,labels.zh))+'</figcaption></figure>')
   block.insertAdjacentHTML('beforeend',tourList(t))
   if(figures.length)block.insertAdjacentHTML('beforeend','<h2>'+t('Campus views','校园视角')+'</h2><div class="static-grid">'+figures.join('')+'</div>')
 }
 try{
   const files=visitFiles()
   for(const [i,{raw}] of files.entries()){
     const link=document.createElement('a')
     link.href=URL.createObjectURL(new Blob([raw],{type:'application/json'}))
     const suffix=files.length>1?'-'+(i+1):''
     link.download='BNBU-visits-recovery'+suffix+'.json'
     link.textContent=t('Download saved field notes','下载已保存的巡查记录')
     if(suffix)link.textContent+=' '+(i+1)
     link.id=i?'recover-'+i:'recover'
     block.prepend(link)
   }
 }catch{ /* Private browsing can disable local storage. */ }
 block.insertAdjacentHTML('beforeend',external('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors'))
 if(credits)block.insertAdjacentHTML('beforeend',' · '+external('credits.html',t('Sources','资料')))

 window.__CAMPUS__={error:err.message}
}

async function boot(){
 document.querySelector('#splash .title').innerHTML=brand+'BNBU'
 $('loading').textContent=t('Opening the campus…','正在打开校园…')
 galleryData=galleryAssets()
 const {preview}=galleryData
 const {data,model,urlFor,photos}=await unpack()
 $('loading').textContent=t('Building the lakeside view…','正在绘制湖畔…')
 let nav,book,compare,study
 const engine=await makeCampus(canvas,data,model,urlFor,()=>nav?.request())
 const cams=Object.keys(data.cameras)
 const state={station:'lake',selected:null,place:null,drawLabels:false,drawPins:true,picking:false,
   constrain:null,popup:'',started:false}
 const markers=new Markers($('markers'),open)
 const map=new Locator($('map'),data,mapEvent)
 const options=$('popover'),detail=$('details'),gallery=$('stations')
 const find=finder(data,{t,plans:()=>engine.plans,before:()=>clear({keepSearch:true}),open})
 let countFrames=0,firstPaint=0,edgeTime=0
 nav=new Navigation(engine,canvas,data,{
    pick,blocked:()=>book.editing,
    mode:(walk,lens=false)=>{
      $('lens').setAttribute('aria-pressed',String(lens))
      $('app').classList.toggle('inspecting',lens)
      $('app').classList.toggle('walking',walk)
      $('joystick').hidden=!walk||lens
      $('walk').setAttribute('aria-pressed',String(walk))
      label($('walk'),walk?t('Leave walking mode','退出步行'):t('Walk','步行'))
    },
    edge:()=>{
      if(performance.now()-edgeTime<3300)return
      edgeTime=performance.now()
      toast(t('Path blocked. Turn or step to the side.','前方受阻。请转向或侧移。'))
    },
    frame:()=>{
      countFrames++
      if(!state.started){
        state.started=true
        firstPaint=performance.now()-startTime
        $('splash').hidden=true
        $('hud').hidden=false
        document.body.dataset.ready='true'
      }
      locate()
    }
 })
 nav.joystick($('joystick'))
 book=fieldbook(data,{t,toast,refresh,start:startPin,replay:v=>{
    state.selected=null
    state.place=null
    state.drawPins=true
    engine.mood=v.mood
    nav.jump(v.view,{walk:v.walk,animate:false,exact:true})
    focus()
 }})
 function focus(){canvas.focus({preventScroll:true})}
 function locate(){
   if(!state.started||study?.active)return
   const zoom=nav.lens?tangent(nav.wide)/tangent(nav.camera.fov):1
   const text=nav.lens && Math.abs(zoom-1)>.023 ?(zoom<10?zoom.toFixed(1):Math.round(zoom))+'×':'360°'
   if($('lens').textContent!==text)$('lens').textContent=text
   $('north').firstElementChild.style.transform='rotate('+nav.heading+'rad)'
   map.update(nav,{selection:state.selected,language:lang,plans:engine.plans,visits:state.drawPins?book.records:[]})
   markers.update(nav.camera,nav.walk)
 }
 function refresh(){
   markers.refresh(data,{...state,lang,plans:engine.plans,drawPins:state.drawPins&&!state.picking,
     drawLabels:state.drawLabels&&!state.picking,visits:book.records,point:book.point,active:book.active})
   $('notes').setAttribute('aria-pressed',String(book.visible))
   $('options').innerHTML=icon(['sun','sunset','moon'][engine.mood])
   $('choose').setAttribute('aria-expanded',String(!gallery.hidden))
   $('station').textContent=title(data.cameras[state.station])
   $('options').setAttribute('aria-pressed',String(state.popup==='options'))
   $('help').setAttribute('aria-pressed',String(state.popup==='help'))
   locate()
 }
 function language(){
   document.documentElement.lang=t('en','zh-CN')
   document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
   document.querySelectorAll('[data-text]').forEach(el=>el.textContent=t(...el.dataset.text.split('|')))
   document.querySelectorAll('[data-en]').forEach(el=>label(el,t(el.dataset.en,el.dataset.zh)))
   $('brand').innerHTML=brand+'BNBU'
   $('lang').textContent=t('中','EN')
   label($('lang'),t('简体中文','English'))
   $('query').placeholder=compact()?t('Search','搜索校园'):t('Find a building','搜索建筑或地点')
   $('query').setAttribute('aria-label',t('Search buildings and places','搜索建筑与地点'))
   label($('choose'),t('Choose a campus view','选择校园视角'))
   label($('map'),t('Expand campus map','展开校园地图'))
   canvas.setAttribute('aria-label',t('Interactive 3D campus','校园三维模型'))
   label($('walk'),nav.walk?t('Leave walking mode','退出步行'):t('Walk','步行'))
   refresh()
 }
 function expand(active){
   map.setExpanded(active)
   $('growMap').setAttribute('aria-expanded',String(active))
   label($('growMap'),active?t('Collapse map','收起地图'):t('Expand map','展开地图'))
 }
 function clear({keepSearch=false,keepSite=false}={}){
   if(book.visible&&!book.close())return false
   if(!keepSearch)find.close()
   if(map.large)expand(false)
   state.popup=''
   state.picking=false
   state.constrain=null
   $('app').classList.remove('picking')
   $('pinGuide').hidden=options.hidden=detail.hidden=gallery.hidden=true
   if(!keepSite)state.selected=state.place=null
   refresh()
   return true
 }
 function preset(key,{animate=true}={}){
   if(!clear())return
   state.station=key
   const alternate=engine.camera.aspect<.84 && data.cameras[key].portrait
   nav.jump(alternate||data.cameras[key].view,{animate,exact:!!alternate})
   refresh()
   focus()
   if(key==='north')toast(t('North campus includes buildings with unconfirmed completion.','北区部分建筑的完工情况待核实。'))
 }
 function cycle(n){
   const i=cams.indexOf(state.station)
   preset(cams[(i+n+cams.length)%cams.length])
 }
 function stations(online=false){
    if(!clear())return
    gallery.hidden=false
    const tabs='<div class="tour-tabs group">'+
      '<button data-tab="local" aria-pressed="'+!online+'">'+t('3D views','三维视角')+'</button>'+
      '<button data-tab="online" aria-pressed="'+online+'">'+t('360° photo tour','360° 实景导览')+'</button></div>'
    gallery.innerHTML=head(t('Campus views','校园视角'),t)+tabs+(online?tourList(t):`<div class="view-grid">${cams.map(id=>{
      const photo=preview[id]?`<img alt="" src="data:image/jpeg;base64,${preview[id]}">`:''
      return `<button data-camera="${id}" aria-current="${state.station===id}">${photo}<span>${esc(title(data.cameras[id]))}</span></button>`
    }).join('')}</div>`)
    gallery.scrollTop=0
    gallery.querySelector('button[aria-current=true]')?.scrollIntoView({block:'nearest'})
    refresh()
 }
 function walk(on,id=state.selected){
    if(!clear())return
    nav.setWalk(on,id)
    if(nav.walk)toast(compact()?t('Drag to look. Use the circle to move.','拖动观察，用左侧圆盘移动。'):t('Use WASD or arrow keys to walk. Drag to look.','用 WASD 或方向键步行，拖动观察。'))
    focus()
 }
 function showSite(id,move=true){
    const s=data.sites[id]
    if(!s||!clear())return
    state.selected=id
    const n=book.records.filter(v=>v.site===id).length
    const related=Object.entries(data.cameras).find(([,c])=>c.site===id&&c.view.every((n,i)=>n===s.view[i]))
    if(move){
      if(related)state.station=related[0]
      nav.jump(s.view)
    }
    const tag=short(s)+' · '+district(s.district,t)
    const second=t(s.name,s.en)
    const actions=s.status==='design'?'':`<div class="actions">
       ${action('pin','pin',t('Pin a visit','标记巡查'),'primary')}
       ${n?action('visits','note',t('Visits','记录')+' ('+n+')'):''}
     </div>`
    detail.innerHTML=head(tag,t)+`<div class="body">
     <h2>${esc(title(s))}</h2>${second===title(s)?'':`<div class="cn">${esc(second)}</div>`}
     ${s.status==='mapped'?'':`<p class="warning">${esc(status(s,t))}</p>`}
     <div class="actions">${action('look','orbit',t('View building','查看建筑'))}${action('walk','walk',t('Walk here','前往步行'))}</div>
     ${(approaches[id]||[]).filter(key=>data.cameras[key]).map(key=>`<div class="actions">${action('approach-'+key,onFoot.has(key)?'walk':'orbit',title(data.cameras[key]))}</div>`).join('')}
     ${actions}
     ${studySites[id]?`<div class="actions">${action('lab','lab',t('Try Window lab','打开玻璃实验'))}</div>`:''}
     <h3>${t('What to look for','建筑特征')}</h3>
     <p>${esc(siteNote(s,t))}</p>
     ${s.alias?`<p class="fine">v89 · ${esc(s.alias)}</p>`:''}
     ${nearbyTour(id,t)}
     <details><summary>${t('Photos and sources','照片与依据')} (${s.sources.length})</summary>
      <p>${t('The shape and windows are reconstructed. Links open the original sources online.','形体和门窗为推测重建。点击链接在线查看原始资料。')}</p>
      ${sourceList(data,s.sources,t)}
     </details>
     </div>`
    detail.hidden=false
    detail.scrollTop=0
    refresh()
 }

 function go(x,y){
   const z=nav.ground.height(x,y)
   nav.jump([x+41,y-56,z+69,x,y,z+3,47])
 }
 function showPlace(id){
   const p=data.places.find(p=>p.id===id)
   if(!p||!clear())return
   const [x,y]=p.xy
   const key=shopApproach[id]
   const view=data.cameras[key]?.view
   const z=view?view[2]:Math.max(1.2,nav.ground.height(x,y)+1)
   state.place={id,name:title(p),point:[x,y,z],approach:view?key:null}
   if(view){
      state.station=key
      nav.jump(view,{animate:false})
   }else go(x,y)
   detail.innerHTML=head(t('Map location','地图位置'),t)+`<div class="body">
     <h2>${esc(title(p))}</h2><div class="cn">${esc(p.en&&p.name!==p.en?t(p.name,p.en):'')}</div>
     ${view?`<p>${esc(title(data.cameras[key]))} · ${t('Approximate frontage','店面为推测复原')}</p>`:''}
     <p>${t('The marker shows a mapped point. Check access, floor and opening times locally.','标记为地图参考点。请另行确认楼层、开放时间与通行情况。')}</p>
     <div class="actions">${action('walk','walk',t('Walk nearby','在附近步行'))}</div>
     <p>${external('https://www.openstreetmap.org/node/'+id,'OpenStreetMap · '+p.date)}</p>
   </div>`
   detail.scrollTop=0
   detail.hidden=false
   refresh()
 }
 function mapEvent(type,value){
   if(type==='expand'){
     const want=!map.large
     if(clear())expand(want)
   }else if(type==='select')showSite(value)
   else if(type==='go'&&clear())go(...value)
 }
 function open(type,id){
   if(type==='site')showSite(id)
   if(type==='camera')visitView(id)
   if(type==='place')showPlace(id)
   if(type==='visit'&&clear())book.show(id)
 }
 function startPin(site=null){
   if(!clear())return
   state.picking=true
   state.constrain=site
   $('app').classList.add('picking')
   $('pinGuide').innerHTML=`${icon('pin',17)}${site?esc(short(data.sites[site]))+' · ':''}${t('Tap the building surface','点选建筑表面')}
      <button data-action="cancel">${t('Cancel','取消')}</button>`
   $('pinGuide').hidden=false
   refresh()
   focus()
 }
 function pick(x,y){
   if(study?.active){study.pick(x,y);return}
   if(compare?.active||book.editing)return
   if(!gallery.hidden||map.large||!options.hidden||!$('matches').hidden){clear();return}
   const hit=engine.hit(x,y)
   if(state.picking){
     if(!hit||state.constrain&&hit.site!==state.constrain){
       toast(state.constrain?t('Choose a surface on ','请选择对应建筑表面 ')+short(data.sites[state.constrain]):
                        t('Choose a building surface.','请选择建筑表面。'))
       return
     }
     if(data.sites[hit.site].status==='design'){
       toast(t('Visits cannot be pinned to a proposed design.','无法在设计方案上记录巡查。'))
       return
     }
     const pin={site:hit.site,point:toLocal(hit.point),normal:toLocal(hit.normal),finish:hit.finish,
          view:nav.view,walk:nav.walk,mood:engine.mood}
     if(clear())book.form(pin)
     return
   }
   if(hit)showSite(hit.site,false)
   else clear()
 }
 function panel(mode){
   const close=state.popup===mode
   if(!clear()||close)return
   state.popup=mode
   options.hidden=false
   options.scrollTop=0
   if(mode==='options')drawOptions()
   else help()
   refresh()
 }
 function drawOptions(){
   const lights=[t('Day','日间'),t('Sunset','日落'),t('Dusk','暮色')]
   const row=(id,title,checked)=>`<label class="row">${title}<input type="checkbox" data-layer="${id}" ${checked?'checked':''}></label>`
   options.innerHTML=head(t('Light and layers','光线和图层'),t)+`<div class="body">
     <div class="group">${lights.map((text,i)=>`<button data-light="${i}" aria-pressed="${engine.mood===i}">${icon(['sun','sunset','moon'][i])}${text}</button>`).join('')}</div>
     <h3>${t('Layers','图层')}</h3>
     ${row('drawLabels',t('Building labels','建筑标签'),state.drawLabels)}
     ${row('drawPins',t('Visit pins','巡查标记'),state.drawPins)}
     ${row('plans',t('Proposed designs','拟建方案'),engine.plans)}
     <div class="actions camera-tools">${action('compare','compare',t('Compare photos','实景对比'))}${action('capture','camera',t('Save view','保存视图'))}</div>
     <h3>${t('Graphics','画面')}</h3>
     <div class="group">
       <button data-quality="balanced" aria-pressed="${engine.quality==='balanced'}">${t('Balanced','均衡')}</button>
       <button data-quality="high" aria-pressed="${engine.quality==='high'}">${t('High detail','高细节')}</button>
     </div>
     <p class="fine">${t('High detail adds reflections in glass and shows small features farther away.','高细节模式启用玻璃反射和更远的细节显示。')}</p>
     </div>`
 }
 function help(){
   const keys=['map','campusPhotos','lrcPhotos','teachingPhotos','ccPhotos','virtual','phase2','commonsLake','commonsT4','commonsCC','osm','newlibrary']
   options.innerHTML=head(t('Explore BNBU','探索北师港浸大'),t)+`<div class="body">
     <p>${t('Drag to orbit. Scroll or pinch to zoom. Right-drag or use two fingers to slide. Select a building to inspect it.','拖动环绕，滚轮或双指缩放。按住鼠标右键或双指拖动平移。点选建筑查看详情。')}</p>
     <p>${t('360° locks your position. Drag to look around, then pinch or scroll over a window to inspect it. Press Esc to leave. Open Campus views for the university’s online photo tour.','选择 360° 固定位置，拖动画面环顾四周，双指或滚轮对准窗户放大，按 Esc 退出。在校园视角中可打开学校的在线实景导览。')}</p>
     <p>${t('Open Window lab to test glass near Arts Hill, the library or the T29–T8 bridge. Try several headings and compare the reflections. Simulations stay separate from field notes.','打开玻璃实验，测试艺峯附近、图书馆或 T29–T8 连桥的玻璃。尝试更换飞行方向并比较反射。模拟与巡查记录分开保存。')}</p>
     <p>${t('Select Walk and use WASD, arrows or the on-screen stick. Hold Shift to move faster. The compass turns you north.','选择步行，使用 WASD、方向键或屏幕摇杆移动。按住 Shift 加速。点击指南针转向北方。')}</p>
     <p>${t('Use / to search and Esc to close a panel. Select the bird to return to the lake.','按 / 搜索，按 Esc 关闭面板。点击小鸟返回湖畔。')}</p>
     ${action('reset','home',t('Return to the lake','返回湖畔'),'full')}
     <h3>${t('About this model','关于模型')}</h3>
     <p>${t('An independent reconstruction of BNBU in Zhuhai, including both phases. Surfaces, windows, paths and plants are estimates. The north campus includes construction and design studies. Confirm real access on site.','这是珠海北师港浸大一、二期的独立重建。立面、窗格、道路和植物为推测。北区含在建与设计方案，实际通行情况以现场为准。')}</p>
     ${research?'<p>'+external('research.html',t('Building records and evidence · v89','旧版建筑记录和证据校核 · v89'))+'</p>':''}
     <details><summary>${t('Photos and maps','照片与地图')}</summary>${sourceList(data,keys,t)}</details>
     <details><summary>${t('Credits','鸣谢')}</summary>
        <p>${external('https://www.openstreetmap.org/copyright','© OpenStreetMap contributors')} · ODbL</p>
        <p>${external('https://polyhaven.com/license','Poly Haven')} · CC0</p>
        <p>${external('https://threejs.org','Three.js')} · MIT</p>
        ${credits?'<p>'+external('credits.html',t('Full credits and data','详细许可与数据'))+'</p>':''}
     </details></div>`
 }

 study=windowStudy({engine,data,canvas,nav,t,clear,refresh})
 $('labOpen').onclick=()=>study.open(studySites[state.selected])
 compare=photoComparison({photos,canvas,data,nav,engine,t,clear,toast})
 $('compare').onclick=()=>compare.open(state.station)
 $('brand').onclick=()=>preset('lake')
 $('previous').onclick=()=>cycle(-1)
 $('next').onclick=()=>cycle(1)
 $('choose').onclick=()=>{if(gallery.hidden)stations();else clear()}
 $('lens').onclick=()=>{
   if(book.editing)return
   if(!state.picking&&!clear())return
   nav.setLens(!nav.lens)
   if(nav.lens)toast(t('Drag to look around. Scroll or pinch to zoom in place.','拖动环顾四周，滚轮或双指原地放大。'))
   else {clearTimeout(toastTimer);$('toast').hidden=true}
   focus()
 }
 $('plus').onclick=()=>{nav.zoom(.78);focus()}
 $('minus').onclick=()=>{nav.zoom(1.28);focus()}
 $('all').onclick=()=>preset('overview')
 $('walk').onclick=()=>walk(!nav.walk)
 $('north').onclick=()=>{nav.rotateNorth();focus()}
 $('lang').onclick=()=>{
   const site=state.selected,place=state.place?.id,panelKey=state.popup
   if(!clear())return
   lang=t('zh','en')
   language()
   if(site)showSite(site,false)
   if(place)showPlace(place)
   if(panelKey)panel(panelKey)
 }
 $('options').onclick=()=>panel('options')
 $('help').onclick=()=>panel('help')
 $('notes').onclick=()=>{
   const open=book.visible
   if(clear()&&!open)book.list()
 }
 $('pinGuide').onclick=e=>{if(e.target.closest('button'))clear()}
 $('growMap').onclick=()=>mapEvent('expand')
 $('fit').hidden=!document.fullscreenEnabled
 $('fit').onclick=async()=>{
   try{
     if(document.fullscreenElement)await document.exitFullscreen()
     else await document.documentElement.requestFullscreen()
   }catch{toast(t('Full screen is unavailable.','无法使用全屏模式。'))}
 }
 document.addEventListener('fullscreenchange',()=>{
    $('fit').innerHTML=icon(document.fullscreenElement?'shrink':'expand')
    label($('fit'),document.fullscreenElement?t('Exit full screen','退出全屏'):t('Full screen','全屏'))
 })
 gallery.onclick=e=>{
    const b=e.target.closest('button')
    if(!b)return
    if(b.dataset.tab)stations(b.dataset.tab==='online')
    else if(b.dataset.camera)preset(b.dataset.camera)
    else clear()
 }
 // A published viewpoint uses the same floor and mode as its building
 // card. Only named cameras can be opened, never a lab trial or a visit.
 function visitView(key,animate=true){
    if(onFoot.has(key))approach(key)
    else preset(key,{animate})
 }
 function approach(key){
    const cam=data.cameras[key]
    if(!cam||!clear())return
    const view=engine.camera.aspect<.84 && cam.portrait || cam.view
    if(!nav.jump(view,{walk:onFoot.has(key)})){toast(t('No clear approach nearby.','附近未找到可通行位置。'));return}
    state.station=key
    refresh()
    focus()
 }
 detail.onclick=e=>{
    const cmd=e.target.closest('button')?.dataset.action
    if(cmd==='close')clear()
    if(cmd?.startsWith('approach-'))return approach(cmd.slice(9))
    if(cmd==='lab')return study.open(studySites[state.selected])
    if(cmd==='look'){
       const s=state.selected
       if(clear()){nav.jump(data.sites[s].view);focus()}
    }
    if(cmd==='walk'){
       if(state.place){
          if(state.place.approach)return approach(state.place.approach)
          const [x,y]=state.place.point
          const p=nav.ground.nearest(x+9,y-9,engine.plans)
          if(!p){toast(t('No clear approach nearby.','附近未找到可通行位置。'));return}
          clear()
          nav.jump([...p,x,y,p[2],56],{walk:true})
          focus()
       }else{
          const site=state.selected
          if(nav.walk){
            clear()
            nav.jump(data.sites[site].walk,{walk:true})
            focus()
          }else walk(true,site)
       }
    }
    if(cmd==='pin')startPin(state.selected)
    if(cmd==='visits'){
      const site=state.selected
      if(clear())book.list(site)
    }
 }
 options.onclick=e=>{
    const b=e.target.closest('button')
    if(!b)return
    if(b.dataset.action==='close'){clear();return}
    if(b.dataset.action==='capture'){saveView(canvas,engine,nav,t,toast);return}
    if(b.dataset.action==='compare'){compare.open(state.station);return}
    if(b.dataset.action==='reset'){preset('lake');return}
    if(b.dataset.quality)engine.quality=b.dataset.quality
    if(b.dataset.light!==undefined)engine.mood=Number(b.dataset.light)
    drawOptions()
    refresh()
 }
 options.onchange=e=>{
    const key=e.target.dataset.layer
    if(key==='plans')engine.plans=e.target.checked
    else if(key)state[key]=e.target.checked
    refresh()
 }
 document.addEventListener('keydown',e=>{
   if(e.isComposing||e.ctrlKey||e.altKey||e.metaKey)return
   if(study.active){
     if(e.key==='Escape')study.close()
     return
   }
   if(compare.active){
     if(e.key==='Escape')compare.close()
     return
   }
   if(e.key==='Escape'){
     if(state.picking||map.large||book.visible||!detail.hidden||!gallery.hidden||!options.hidden||!$('matches').hidden){
       if(clear())focus()
     }else if(nav.lens){nav.setLens(false);focus()}
     else if(nav.walk)walk(false)
     return
   }
   if(e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName)){
     e.preventDefault()
     $('query').focus()
   }
 })
 window.addEventListener('resize',()=>{engine.resize();study.resize()})
 canvas.addEventListener('webglcontextlost',e=>{
   e.preventDefault()
   toast(t('3D graphics paused. Save your notes and reload.','画面已暂停。请保存记录后刷新。'))
 })
 canvas.addEventListener('webglcontextrestored',()=>engine.resize())
 language()
 book.sync()
 function linkedView(){
    const key=new URLSearchParams(location.hash.slice(1)).get('view')
    return cams.includes(key)?key:'lake'
 }
 visitView(linkedView(),false)
 window.addEventListener('hashchange',()=>{
    if(!study.active&&!compare.active&&!book.editing)visitView(linkedView(),false)
 })
 // Read-only diagnostics for release checks. Do not expose visit contents.
 window.__CAMPUS__={
    get status(){return {
       ready:state.started,frames:countFrames,firstPaint,model:data.version,sites:Object.keys(data.sites).length,
       view:nav.view,station:state.station,walk:nav.walk,lens:nav.lens,flying:!!nav.flight,site:state.selected,
       study:study.status,comparison:compare.active?compare.reference:null,picking:state.picking,visits:book.records.length,lang,...engine.stats
    }}
 }
}
boot().catch(failed)
