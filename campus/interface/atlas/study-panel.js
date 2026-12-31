import {icon} from './icons.js'
import {zones} from './study-field.js'
import {limits} from './study-trial.js'

export const outcomes={
  selected:['Hits this pane','碰到所选玻璃'],otherGlass:['Hits other glass','碰到其他玻璃'],
  plants:['Plants first','先遇绿植'],obstacle:['Other surface first','先碰到其他表面'],
  clear:['No contact in range','范围内未触及表面']
}
export const sunlight={
  sun:['In direct sun','阳光直射'],shade:['In shadow','有遮挡'],
  night:['Sun below horizon','太阳在地平线下'],behind:['Sun behind glass','阳光来自背面']
}
export const names={plants:['Plants','植被'],open:['Open','未命中'],water:['Water','水面'],
  built:['Structures','建筑等'],hidden:['Obscured','受遮挡']}
export const layers={
  canopy:['Tree leaves','树叶'],shrubs:['Shrubs & herbs','灌木及草本'],flowers:['Flowers','花朵'],
  ground:['Grass & ground','草地及地被'],wood:['Stems & stakes','枝干及支架']
}
export const plantColors={canopy:'#116051',shrubs:'#97b937',flowers:'#c54578',ground:'#dcaa39',wood:'#855230'}
export const palette={plants:'#21836a',open:'#aecfe5',water:'#367aca',built:'#a2988c',hidden:'#344f63'}
export const clock=m=>[Math.floor(m/60),m%60].map(x=>('0'+x).slice(-2)).join(':')
export const pct=v=>v==null?'—':(100*v).toFixed(1)+'%'
export const districtNames={arts:'V16',lrc:'LRC',link:'T29 – T8'}
const locations={arts:['Arts Hill','艺峯'],lrc:['Library','图书馆'],link:['Bridge','连桥']}
export function paneOptions(t,field,district){
  return Object.entries(zones).filter(([id,[d]])=>d===district&&field.zones[id]?.length)
      .map(([id,[,en,zh]])=>`<option value="${id}">${t(en,zh)}</option>`).join('')
}

export function markup(t){
  const button=(name,glyph,text)=>`<button id="${name}" aria-label="${text}" title="${text}">${icon(glyph,18)}</button>`
  const range=(name,title)=>{
    const [low,high,step]=limits[name]
    return `<label class="lab-range" for="lab-${name}"><span>${title}</span>
      <input type="range" min="${low}" max="${high}" step="${step}" id="lab-${name}" data-setting="${name}">
      <output id="val-${name}"></output></label>`
  }
  const toggle=(name,label)=>`<label><input type="checkbox" id="lab-${name}" data-setting="${name}">${label}</label>`
  return `<aside id="labDesk">
    <div class="lab-head">
      ${icon('lab',22)}<h1>${t('Window lab','玻璃实验')}</h1>
      <button id="labReset">${t('Reset','重置')}</button>
      ${button('labExit','close',t('Exit window lab','退出实验'))}
    </div>
    <div id="labScroll">
      <p class="lab-caution">${t('Simulation only. No campus collision data.','仅为模拟。暂无校园鸟撞实测数据。')}</p>
      <div class="lab-tabs">${Object.entries(districtNames).map(([id,code])=>`<button data-area="${id}">${code}<small>${t(...locations[id])}</small></button>`).join('')}</div>
      <div class="lab-choose">
        <select id="labZone" aria-label="${t('Glass location','玻璃位置')}"></select>
        ${button('labPrev','prev',t('Previous pane','上一块玻璃'))}
        <label class="lab-index"><input id="labIndex" min="1" type="number" inputmode="numeric" aria-label="${t('Pane number','玻璃编号')}"><span id="labCount"></span></label>
        ${button('labNext','next',t('Next pane','下一块玻璃'))}
      </div>
      <div class="lab-row lab-fine"><span id="labDims"></span><span>${t('Or tap glass in 3D','也可点选玻璃')}</span></div>
      <button id="labPlantExample" class="lab-link" title="${t('Choose an example pane and flight path','切换到示例玻璃和飞行路线')}">
        ${icon('leaf',17)}<span id="labPlantLabel"></span>${icon('next',14)}
      </button>
      <section>
        <div class="lab-row"><h2>${t('Sunlight','日照')}</h2>
          <input type="date" id="lab-date" min="2000-01-01" max="2099-12-31" required aria-label="${t('Local date','日期')}"></div>
        <div class="lab-time">
          <input type="range" id="lab-minute" data-setting="minute" aria-label="${t('Time in Zhuhai','珠海时间')}" min="300" max="1200" step="5">
          <output id="val-minute"></output>
        </div>
        <div class="lab-row lab-fine"><span>${t('05:00 – 20:00 · Zhuhai','05:00 – 20:00 · 珠海')}</span><span class="lab-daykey">${t('Direct sun','直射时段')}</span></div>
        <div class="lab-row lightResult"><strong id="labLit"></strong><span id="labSun"></span></div>
        <div class="lab-row"><span id="labGlint"></span><button class="lab-link" id="labAlign">${t('Find a glint','查找反光角度')} ${icon('cross',15)}</button></div>
        <div id="labFixed" class="lab-fine"><span id="labWhen"></span><button id="labNextTime" class="lab-link"></button></div>
      </section>
      <section>
        <div class="lab-row"><h2>${t('Flight path','飞行轨迹')}</h2>
          <button class="lab-link" id="labAim">${t('Aim at centre','对准中心')}</button></div>
        <p class="lab-fine">${t('At 0° the path aims straight at the centre. Turn to test a different heading.','0° 时对准玻璃中心。调整转向可测试其他飞行方向。')}</p>
        ${range('steer',t('Turn','转向'))}
        ${range('angle',t('Start side','起点方位'))}
        ${range('pitch',t('Elevation','起点仰角'))}
        ${range('distance',t('Distance','距离'))}
        ${range('speed',t('Speed','速度'))}
        <div class="lab-check">${toggle('guides',t('Show paths','显示轨迹'))}${toggle('dots',t('Exterior dots','外侧圆点'))}</div>
        <p class="lab-fine" id="labDotNote" hidden>${t('6 mm dots at 50 mm spacing. Visual preview only. The readings use bare glass.','直径 6 毫米、间距 50 毫米。仅预览，计算仍按未贴点的玻璃。')}</p>
      </section>
      <section id="labMirror">
        <h2>${t('Reflection along the path','沿途所见反射')}</h2>
        <p class="lab-fine">${t('Pick a point to see the glass from there. Each reading shows how much of the pane reflects plants.','选择一个位置，从该处查看玻璃。下方比例表示反射植物的采样点占比。')}</p>
        <div id="labSpots"></div>
        <div id="labAt" class="lab-fine"></div>
        <div class="lab-check"><label><input id="labOnly" type="checkbox">${t('Isolate reflection','单独查看反射')}</label></div>
        <p id="labOnlyNote" class="lab-fine" hidden>${t('The view hides the room and glass tint. Calculations still use bare glass.','预览隐藏室内和玻璃底色。计算仍按普通裸玻璃。')}</p>
        <div class="lab-samples">
          <canvas id="labPixels" width="14" height="20" role="img" aria-label="${t('Sampled reflection on the pane','玻璃反射采样图')}"></canvas>
          <div id="labSurfaces">${Object.entries(names).map(([id,labels])=>`<div class="lab-key"><i style="background:${palette[id]}"></i>${t(...labels)}<span id="key-${id}"></span></div>`).join('')}</div>
          <div id="labLayers" hidden>${Object.entries(layers).map(([id,labels])=>`<div class="lab-key"><i style="background:${plantColors[id]}"></i>${t(...labels)}<span id="layer-${id}"></span></div>`).join('')}</div>
        </div>
        <div class="lab-check"><label><input id="labPlantDetail" type="checkbox">${t('Show plant types','查看植物类型')}</label></div>
        <p class="lab-fine" id="labPlantNote" hidden></p>
        <p class="lab-fine" id="labMapNote">${t('280 points across this pane. Open means no surface found within 180 m. Obscured points are hidden from this position.','在玻璃上采样 280 点。未命中表示 180 米内未发现表面。受遮挡表示从此位置看不到。')}</p>
      </section>
      <section id="labAnalysis">
        <h2>${t('25 possible headings','25 个飞行方向')}</h2>
        <div id="labSweep"></div>
        <div class="lab-row lab-fine"><span>−24°</span><span>0°</span><span>+24°</span></div>
        <p id="labSweepText"></p>
        <div id="labSweepKey" class="lab-fine"></div>
        <p class="lab-fine">${t('Each mark tests one direction, 2° apart. Tap to try it. These counts are not odds.','每隔 2° 测试一条路线。点击色块可切换方向。数量不代表概率。')}</p>
      </section>
      <section>
        <details><summary>${t('How the model works','模型原理与限制')}</summary>
          <p>${t('A point travels in a straight line until the first model surface or the end of the test. Zero turn aims directly at the glass centre. Speed changes flight time only.','用一个点模拟直线飞行，遇到模型表面或达到测试距离时结束。转向为 0° 时瞄准玻璃中心，速度仅影响时间。')}</p>
          <p>${t('The gold ray comes from the sun. Orange shows its reflection at the centre. A glint requires a clear path from part of the solar disc through a point on the pane to the starting eye. The time search keeps the start still and samples every five minutes. Find a glint moves the start and can also change the time.','金色线表示太阳光，橙色线表示中心的反射。太阳圆盘经玻璃上某点到达起点，且两段无遮挡，才显示反光。固定起点每隔五分钟检查一次。查找反光角度会移动起点，必要时也会改变时间。')}</p>
          <p id="labPhysics"></p>
          <p>${t('Local time is UTC+8. The model uses approximate solar position and a single air-to-glass interface with index 1.52. The camera image is illustrative. Tree shapes and windows are estimates. Weather, coatings, bird vision and avoidance are unknown.','珠海采用东八区时间。计算使用近似太阳位置和折射率为 1.52 的单层空气与玻璃界面。画面为示意，树形与玻璃均为估计。未测量天气、镀膜、鸟类视觉与避让行为。')}</p>
        </details>
        <div class="lab-files">
          <button id="labSave">${icon('export',16)}${t('Save trial','保存实验')}</button>
          <button id="labLoad">${icon('import',16)}${t('Open trial','打开实验')}</button>
          <input type="file" id="labFile" accept=".json,application/json" hidden>
        </div>
        <p class="lab-fine">${t('Saves a local JSON file. Trials stay separate from field notes.','保存为本地 JSON 文件，实验和巡查记录分别存放。')}</p>
      </section>
    </div>
    <div class="lab-foot">
      <div id="labBlocked" class="lab-row" hidden>
        <span class="lab-fine" id="labReason"></span>
        <button id="labClear" class="lab-link">${t('Find clear start','寻找畅通起点')}</button>
      </div>
      <div class="lab-row" aria-live="polite"><strong id="labFirst"></strong><span id="labTravel"></span></div>
      <div class="lab-row"><button id="labRun">${icon('play',18)}<span></span></button>
        <button id="labHold"></button></div>
    </div>
  </aside>
  <div id="labStage">
    <div class="lab-view paper">
      <button data-eye="context">${icon('orbit',16)}${t('Scene','场景')}</button>
      <button data-eye="eye">${icon('eye',17)}${t('Bird view','鸟的视角')}</button>
      <button data-eye="inspect">${icon('search',16)}${t('Close up','近看')}</button>
    </div>
    <div class="lab-zoom paper">${button('labPlus','plus',t('Zoom in','放大'))}${button('labMinus','minus',t('Zoom out','缩小'))}</div>
    <div id="labLegend">
      <div class="lab-keyline" id="labKeyline"><span>${t('Flight','飞行')}</span><span>${t('Sun','入射')}</span><span>${t('Reflection','反射')}</span></div>
      <div id="labIsolated" hidden>${t('Isolated reflection · illustrative view','单独显示反射 · 示意图')}</div>
      <div id="labCompare" hidden></div><div id="labLive"></div>
    </div>
    <div id="labMsg" role="status" hidden></div>
  </div>`
}
