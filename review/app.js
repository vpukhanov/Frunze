import {boundary,xy,lonLat,round,valid,format,center,coords,geometry,geometryError,signedArea,areaText,addedArea,distance,clamp,gameFragment,partialFlyover,mapGrowth} from './geo.js'
import {makeAtlas,places,panorama,objectLabel,normal} from './atlas.js'
import {ReviewStore,Conflict,uid,same,fields,prompt,importFeatures} from './store.js'
import {View} from './view.js'
import {paint,drawing,current,handleAt,featureAt,snap} from './overlay.js'
import {icon,putIcons} from './icons.js'
import {installComparisons,reviewGroup} from './buildings.js'
import {byWay} from './sites.js'

const el=id=>document.getElementById(id)
const panel=el('panel'), dialog=el('dialog'), search=el('search')
const escape=value=>String(value??'').replace(/[&<>"']/g,a=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[a]))
const btn=(id,name,label,css='icon')=>'<button id="'+id+'" class="'+css+'" aria-label="'+label+'" title="'+label+'">'+icon(name)+'</button>'
const typeBadge=kind=>'<span class="type '+kind+'">'+icon(kind,16)+fields.kind[kind]+'</span>'
const opts=(o,selected)=>Object.entries(o).map(([v,t])=>'<option value="'+v+'" '+(selected===v?'selected':'')+'>'+t+'</option>').join('')
const plurals=new Intl.PluralRules('ru')
const forms={building:{one:'здание',few:'здания',many:'зданий'},view:{one:'ракурс',few:'ракурса',many:'ракурсов'},corner:{one:'вершина',few:'вершины',many:'вершин'}}
const quantity=(n,word)=>n+' '+forms[word][plurals.select(n)]
const decimal=v=>v.toFixed(1).replace('.',',')
const date=t=>new Date(t).toLocaleString('ru-RU',{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})
const state={page:'',mode:'pan',drawing:[],draft:null,hover:null,inspection:null}
const filters={q:'',kind:'',status:''}
let atlas,view,timer,comparisons,alt=false
const store=new ReviewStore(changed,connection)
const stash='frunze.review.draft.v1'
putIcons()

function message(text,feature=null) {
  el('toast').textContent=text
  if(feature) {
    const action=document.createElement('button')
    action.innerHTML=icon('copy',15)+' Скопировать ссылку'
    action.onclick=()=>reference(feature)
    el('toast').append(action)
  }
  el('toast').hidden=false
  clearTimeout(timer)
  timer=setTimeout(()=>el('toast').hidden=true,feature?6500:3400)
}
function openGame(points,kind) {
  const complete=gameFragment(points)
  const partial=kind==='area' && !complete && partialFlyover(points)
  const fragment=complete || partial?.fragment
  if(!fragment)return ''
  const title=partial?'Облететь доступную часть':points.length>1?'Облететь участок в игре':'Открыть в игре'
  let coverage=''
  if(partial){
    const percent=100*(1-partial.outside/partial.area)
    const amount=percent>=99.95?'Более 99,9':percent<.05?'Менее 0,1':percent.toFixed(1).replace('.',',')
    coverage='<p class="hint" id="partialCoverage">'+amount+'% в игре · '+areaText(partial.outside)+' за границей игры</p>'
  }
  return coverage+'<a href="/game'+fragment+'" target="_blank" rel="noopener noreferrer" class="openGame"'+
    (partial?' aria-describedby="partialCoverage"':'')+'>'+title+icon('external',16)+'</a>'
}
function reference(feature) {
  const kind=feature.properties.kind,points=coords(feature)
  let action='Проверь место в игре и внеси исправления по заметке.'
  if(kind==='extension')action=addedArea(points)<.01
    ?'Проверь добавленный участок в игре и на карте замечаний. Учти комментарий и исправь оставшиеся проблемы с рельефом, зданиями, коллизиями и маршрутами.'
    :'Включи этот многоугольник в игровую зону. Обнови рельеф, модели, коллизии и маршруты. Проверь доступность участка в игре и на карте замечаний.'
  if(byWay.get(feature.properties.sourceWayId)?.views.includes(feature.properties.comparison))action+=
    ' Проверь объект OSM '+feature.properties.sourceWayId+' и ракурс «'+feature.properties.comparison+'» в tools/architecture/review/index.html.'
  copy('Прочитай review/data/feedback.geojson, ID заметки '+feature.id+
    ' ('+fields.kind[kind].toLowerCase()+', '+format(center(points))+'). '+action,'Ссылка скопирована')
}
function modal(title,content,yes='Готово',action=null,danger=false) {
  dialog.innerHTML='<div class="row between"><h2>'+escape(title)+'</h2>'+btn('dismiss','close','Закрыть окно')+
    '</div><div class="dialogContent">'+content+'</div><div class="row dialogActions">'+
    (action?'<button id="no">Отмена</button>':'')+'<button class="'+(danger?'filledDanger':'primary')+'" id="yes">'+escape(yes)+'</button></div>'
  el('dismiss').onclick=()=>dialog.close()
  if(action) el('no').onclick=()=>dialog.close()
  el('yes').onclick=()=>{dialog.close();action?.()}
  dialog.showModal()
}
async function copy(text,what='Скопировано') {
  try {await navigator.clipboard.writeText(text);message(what)}
  catch {
    modal('Скопируйте текст','<textarea id="manualCopy" rows="5" readonly>'+escape(text)+'</textarea>')
    el('manualCopy').select()
  }
}
function connection(status) {
  const c=el('connection')
  if(status==='saved' && dirty())status='draft'
  c.dataset.state=status
  const text=({saved:store.mode==='scratch'?'Тестовые данные':'Сохранено',draft:'Черновик',saving:'Сохранение…',error:'Нет связи'})[status]
  c.querySelector('span').textContent=text
  c.title=store.problem||text
  c.setAttribute('aria-label',text+' · сохранение на устройстве')
}
function changed() {
  el('reviewCount').textContent=store.features.length
  if(state.page==='list') renderList()
  if(state.page==='edit' && !store.busy) checkConflict()
  view?.refresh()
}
function dirty() {
  const d=state.draft
  if(!d) return state.drawing.length>0
  if(!d.original) return true
  return !same(d.props,d.original.properties) || !same(d.points,coords(d.original)) || Boolean(d.pending)
}
function remember() {
  if(!store.busy && store.tag) connection(store.problem?'error':'saved')
  try {
    if(!dirty()) sessionStorage.removeItem(stash)
    else sessionStorage.setItem(stash,JSON.stringify({draft:state.draft,drawing:state.drawing,mode:state.mode,source:store.mode}))
  } catch {message('Не удалось запомнить черновик. Сохраните его перед обновлением страницы.')}
}
function restore() {
  let saved
  try {saved=JSON.parse(sessionStorage.getItem(stash))}catch{}
  if(!saved || (store.mode && saved.source && saved.source!==store.mode)) return
  if(saved.draft) {
    const d=saved.draft
    if(!d.original && store.find(d.id)) return
    edit(d,true)
  } else if(saved.drawing?.length) {
    state.mode=saved.mode
    state.drawing=saved.drawing
    tools()
    view.fit(state.drawing,2)
  } else return
  message('Черновик восстановлен в этой вкладке.')
}
function leave(next) {
  if(store.busy) return message('Дождитесь сохранения.')
  if(dirty()) modal('Отменить изменения?','<p>Несохранённые изменения в этой вкладке будут потеряны.</p>','Не сохранять',next,true)
  else next()
}
function compareCoverage(on) {
  const active=Boolean(on && state.growth && !state.page && state.mode==='pan' && !state.drawing.length)
  if(active && !view.layers.boundary)view.layer('boundary',true)
  state.compare=active
  const b=el('compareArea')
  b.setAttribute('aria-pressed',String(active))
  b.title=active?'Вернуться к заметкам':'Сравнить границу с исходным четырёхугольником'
  el('formerKey').hidden=!active
  const split=active && (state.growth.roads>0 || state.growth.landing>0)
  el('expansionKeys').hidden=!split
  if(split) {
    el('addedReview').textContent=areaText(state.growth.marked)
    el('landingKey').hidden=!state.growth.landing
    el('addedLanding').textContent=areaText(state.growth.landing)
    el('addedRoad').textContent=areaText(state.growth.roads)
  }
  if(active || location.hash==='#coverage')
    history.replaceState(history.state,'',location.pathname+location.search+(active?'#coverage':''))
  hover(null)
}
el('compareArea').onclick=()=>compareCoverage(!state.compare)
el('backReviews').onclick=()=>{compareCoverage(false);el('compareArea').focus()}
document.querySelector('[data-layer="boundary"]').addEventListener('change',e=>{
  if(!e.target.checked && state.compare)compareCoverage(false)
  el('compareArea').hidden=!state.growth || !e.target.checked || !!state.page
})
window.addEventListener('hashchange',()=>{
  if(!view)return
  compareCoverage(location.hash==='#coverage')
  if(!reviewLink())comparisons?.deepLink()
})
function reset(mode='pan') {
  Object.assign(state,{page:'',mode,draft:null,drawing:[],inspection:null,hover:null})
  panel.hidden=true
  panel.replaceChildren()
  view.resize()
  tools()
  remember()
}
function openPanel(page,html) {
  state.page=page
  panel.hidden=false
  panel.innerHTML=html
  panel.scrollTop=0
  panel.querySelector('.scroll')?.scrollTo(0,0)
  view.resize()
  tools()
}
function tools() {
  if(state.compare && (state.page || state.mode!=='pan'))compareCoverage(false)
  el('compareArea').hidden=!state.growth || !view.layers.boundary || !!state.page
  if(el('toast').querySelector('button'))el('toast').hidden=true
  el('showReviews').setAttribute('aria-expanded',state.page==='list')
  for(const b of document.querySelectorAll('[data-mode]')) b.setAttribute('aria-pressed',b.dataset.mode===state.mode)
  const shape=drawing(state),n=state.drawing.length
  el('drawing').hidden=state.mode==='pan'
  el('undo').hidden=el('finish').hidden=!shape
  el('finish').disabled=n<3
  el('undo').disabled=!n
  el('instructions').textContent=!shape?'Укажите место на карте':n<3?
    (!n?'Поставьте первую вершину':n===1?'Добавьте ещё две вершины':'Добавьте ещё одну вершину'):
    quantity(n,'corner')+' · '+areaText(Math.abs(signedArea(state.drawing.map(xy))))
  hover(null)
}
function start(mode) {
  if(state.compare)compareCoverage(false)
  if(mode===state.mode && !state.page && !state.drawing.length) return
  leave(()=>reset(mode))
}
function finish() {
  const err=geometryError(state.mode,state.drawing)
  if(err) return message(err)
  newReview(state.mode,state.drawing)
}
function undoCorner() {
  state.drawing.pop()
  remember()
  tools()
}
function featureAtPixel(p,touch=false) {return featureAt(p,view,state,store.features,touch)}
function hover(p) {
  let title='',cursor=state.mode==='pan'?'grab':'crosshair'
  let data={}
  if(p) {
    const handle=handleAt(p,view,state,false)
    if(handle) {
      cursor=handle.insert?'copy':'move'
      if(handle.insert)title='Добавить вершину'
      if(drawing(state) && handle.index===0 && state.drawing.length>=3) title='Замкнуть контур'
    }
    if(state.mode!=='pan') {
      const target=snap(p,view,state,alt)
      data={cursor:view.project(target.point),snap:target.snap}
      if(!title && target.snap) title='Привязка к границе'
    } else if(!state.draft) {
      const feature=featureAtPixel(p)
      const pos=view.toLocal(p)
      const prop=view.layers.props && view.k>=1.6 && atlas.nearest(pos,8/view.k)
      if(feature) {
        data.feature=feature
        title=feature.properties.comment||fields.kind[feature.properties.kind]
        cursor='pointer'
      } else if(prop) {cursor='pointer';title=objectLabel(prop.name)+' № '+prop.index}
      else if((data.b=atlas.at(pos))) {
        cursor='pointer';title=data.b.title
      }
    }
  }
  el('overlay').style.cursor=cursor
  state.hover=data
  const tip=el('hover')
  tip.hidden=!title
  if(title) {
    tip.textContent=title
    tip.style.left=clamp(p[0]+13,5,view.w-tip.offsetWidth-6)+'px'
    tip.style.top=(p[1]>55?p[1]-39:p[1]+22)+'px'
  }
  view.refresh()
}
function editSnapshot() {
  const d=state.draft
  d.history.push({points:d.points.slice(),active:d.active})
  if(d.history.length>40)d.history.shift()
}
function drag(target,p,start) {
  const points=current(state)
  if(!target.started) {
    if(state.draft) editSnapshot()
    target.started=true
    if(target.insert) points.splice(target.index,0,null)
  }
  const cursor=p.map((v,i)=>v-start[i]+target.origin[i])
  points[target.index]=snap(cursor,view,state,alt).point
  if(state.draft){
    state.draft.active=target.index
    state.draft.pending=null
    updateCoords()
  }
  view.refresh()
}
function drop() {
  if(state.draft) updateDraft()
  else {remember();tools()}
}
function tap(p,handle,touch) {
  if(store.busy || dialog.open || el('buildings').open) return
  const d=state.draft
  if(d) {
    if(handle) {
      if(handle.insert) {
        editSnapshot()
        d.points.splice(handle.index,0,view.point(handle.origin))
      }
      d.active=handle.index
      d.pending=null
      updateDraft()
      el('location').open=true
    } else {
      const feature=featureAtPixel(p,touch)
      if(feature) leave(()=>openFeature(feature,false))
      else if(!dirty()) reset()
      else message('Перетащите метку или вершину. Для выхода сохраните или отмените изменения.')
    }
    return
  }
  const point=snap(p,view,state,alt).point
  if(state.mode==='pin') newReview('pin',[point])
  else if(drawing(state)){
    if(handle?.index===0 && state.drawing.length>=3) return finish()
    if(handle) return message('Выберите новую вершину или передвиньте эту.')
    state.drawing.push(point)
    remember()
    tools()
  } else {
    const feature=featureAtPixel(p,touch)
    if(feature) openFeature(feature,false)
    else {
      const prop=view.layers.props && view.k>=1.6 && atlas.nearest(view.toLocal(p),(touch?14:8)/view.k)
      inspect(prop?round(lonLat(prop.pos)):point,null,false,prop)
    }
  }
}

function newReview(kind,points,extra={}) {
  edit({id:uid(),kind,points:points.slice(),active:0,history:[],props:{kind,comment:'',status:'open',priority:'normal',...extra}},false)
  if(matchMedia('(pointer:fine)').matches)el('comment').focus({preventScroll:true})
}
function openFeature(f,zoom=true) {
  edit({id:f.id,kind:f.properties.kind,original:f,props:{...f.properties},points:coords(f),active:0,history:[]},zoom)
}
function edit(d,zoom) {
  const fromList=state.page==='list'||state.draft?.fromList
  if(fromList)d.fromList=true
  Object.assign(state,{mode:'pan',draft:d,drawing:[],inspection:null})
  const pin=d.kind==='pin'
  openPanel('edit',editorHTML(d))
  bindEditor(d)
  updateDraft()
  if(zoom) view.fit(d.points,Math.max(3,Math.min(view.k,8)))
  else if(pin) view.reveal(d.points[0])
  else if(d.points.some(p=>{const [x,y]=view.project(p);return x<16||x>view.w-16||y<85||y>view.h-22})) view.fit(d.points,view.k)
  view.fitted=false
  checkConflict()
}

function editorHTML(d) {
  const pin=d.kind==='pin',ext=d.kind==='extension'
  return `<div class="panelHead row">
      ${d.fromList?btn('back','arrow','К заметкам'):''}
      <h2>${fields.kind[d.kind]}${d.original?'':' · создание'}</h2>
      ${btn('frame','fit','Показать заметку на карте')}${btn('close','close','Закрыть редактор')}
    </div>
    <div class="scroll">
      <div class="row between">${typeBadge(d.kind)}<span id="areaSize" class="muted"></span></div>
      <div id="summary"></div>
      ${ext?'<p class="proposal" id="extensionInfo"></p>':''}
      <button id="compareEdited" class="compareButton" aria-haspopup="dialog" hidden></button>
      <div id="conflict" class="warning" hidden>
        <b>Заметку уже изменили в другом месте.</b>
        <p id="theirs"></p>
        <div class="row"><button id="latest" class="secondary">Обновить</button><button id="duplicate" class="secondary">Сохранить копию</button></div>
      </div>
      <label class="field">Комментарий
        <textarea id="comment" placeholder="${ext?'Что добавить на этот участок?':'Что здесь нужно исправить?'}" maxlength="10000" rows="4">${escape(d.props.comment)}</textarea>
      </label>
      <div class="row fieldRow">
        <label class="field">Статус<select id="status">${opts(fields.status,d.props.status)}</select></label>
        <label class="field">Приоритет<select id="priority">${opts({normal:'Обычный',high:'Высокий'},d.props.priority)}</select></label>
      </div>
      <details id="location" ${pin?'open':''}>
        <summary>${icon('focus',17)} ${pin?'Координаты метки':'Вершины контура'} ${icon('down',16)}</summary>
        ${pin?'':`<div class="row stepper">${btn('prev','left','Предыдущая вершина')}<span id="index"></span>${btn('next','right','Следующая вершина')}${btn('remove','trash','Удалить вершину','icon danger')}</div>`}
        <div class="row fieldRow">
          <label class="field">Широта<input id="lat" inputmode="decimal" autocomplete="off"></label>
          <label class="field">Долгота<input id="lon" inputmode="decimal" autocomplete="off"></label>
        </div>
        <div id="survey" class="mono"></div>
      </details>
      <p class="hint">${pin?'Перетащите метку в нужное место.':'Перетащите вершину, чтобы сдвинуть её. Нажмите + на стороне, чтобы добавить вершину.'}</p>
      <button id="undoEdit" hidden class="smallButton">${icon('undo',16)} Отменить сдвиг</button>
      <div id="error" role="alert" class="error" hidden></div>
      ${d.original?`<hr>${openGame(coords(d.original),d.kind)}<button class="wide secondary" id="copyRef">${icon('copy',17)} Ссылка для Codex</button>
        <div class="row between savedMeta"><span class="mono">#${escape(d.id.slice(0,8))}</span><small>Сохранено ${escape(date(d.props.updatedAt))}</small></div>`:''}
    </div>
    <div class="panelFoot row">
      ${d.original?btn('delete','trash','Удалить заметку','icon danger'):''}
      <button id="cancelEdit">Отмена</button>
      <button class="primary" id="save">${icon('check',17)} Сохранить</button>
    </div>`
}
function checkConflict() {
  const d=state.draft
  if(!d?.original) return
  const item=store.find(d.id),conflict=!same(item,d.original)
  el('conflict').hidden=!conflict
  el('save').disabled=conflict
  el('delete').disabled=conflict
  if(conflict) {
    el('theirs').textContent=item?'Новая версия · '+(item.properties.comment||'Без комментария'):'Заметка удалена. Ваш черновик остался в этой вкладке.'
    el('latest').textContent=item?'Обновить':'Удалить черновик'
  }
}
function bindEditor(d) {
  const close=()=>leave(()=>d.fromList?reviews():reset())
  if(el('back'))el('back').onclick=close
  el('close').onclick=el('cancelEdit').onclick=close
  el('frame').onclick=()=>view.fit(d.points,6)
  for(const key of ['comment','status','priority']) {
    el(key).oninput=e=>{
      d.props[key]=e.target.value
      remember();view.refresh()
    }
  }
  const applyInput=()=>{
    const pair=[el('lon').value.trim(),el('lat').value.trim()]
    const point=pair.map(s=>Number(s.replace(',','.')))
    if(!pair.every(Boolean) || !valid(point) || xy(point).some(n=>Math.abs(n)>200000)) {
      d.pending=pair
      remember()
      draftError('Укажите широту и долготу вблизи района в десятичных градусах.')
      return false
    }
    if(!same(point,d.points[d.active])) {
      editSnapshot()
      d.points[d.active]=point
      view.reveal(point)
    }
    d.pending=null
    updateDraft()
    return true
  }
  for(const field of [el('lat'),el('lon')]) {
    field.oninput=()=>{d.pending=[el('lon').value,el('lat').value];remember()}
    field.onchange=applyInput
    field.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();applyInput()}}
  }
  if(d.kind!=='pin') {
    const step=by=>{
      if(d.pending && !applyInput()) return
      d.active=(d.active+by+d.points.length)%d.points.length
      view.reveal(d.points[d.active])
      updateDraft()
    }
    el('prev').onclick=()=>step(-1)
    el('next').onclick=()=>step(1)
    el('remove').onclick=()=>{
      if(d.points.length<=3) return
      editSnapshot()
      d.points.splice(d.active,1)
      d.active%=d.points.length
      d.pending=null
      updateDraft()
    }
  }
  el('undoEdit').onclick=()=>{
    const last=d.history.pop()
    if(last){Object.assign(d,last,{pending:null});updateDraft();view.reveal(d.points[d.active])}
  }
  el('save').onclick=()=>{if(!d.pending || applyInput()) save()}
  if(d.original) {
    el('copyRef').onclick=()=>reference(d.original)
    el('delete').onclick=()=>modal('Удалить заметку?','<p>Запись будет удалена из локального файла GeoJSON.</p>','Удалить',()=>save(false,true),true)
    el('latest').onclick=()=>{const latest=store.find(d.id);if(latest)openFeature(latest);else reset()}
    el('duplicate').onclick=()=>{if(!d.pending || applyInput()) save(true)}
  }
}
function draftError(error) {
  el('error').textContent=error
  el('error').hidden=!error
}
function updateCoords() {
  const d=state.draft, p=d.points[d.active]
  el('lon').value=d.pending?.[0]??p[0]
  el('lat').value=d.pending?.[1]??p[1]
  const {pos,alt}=atlas.info(p)
  el('survey').textContent=survey(pos,alt)
}
function survey([x,y],alt) {
  return 'В '+decimal(x)+' м · С '+decimal(y)+' м'+(alt===null?'':' · выс. '+decimal(alt)+' м')
}
function updateDraft() {
  const d=state.draft, pin=d.kind==='pin'
  updateCoords()
  const {b,mapped}=atlas.info(center(d.points))
  if(pin) {
    const prop=d.props.sourceProp
    el('summary').textContent=typeof prop?.name==='string'?objectLabel(prop.name)+' № '+prop.index:d.props.objectName||b?.title||'Точка на карте'
    el('areaSize').textContent=mapped?'В игровой зоне':'За границей игры'
  } else {
    const area=Math.abs(signedArea(d.points.map(xy)))
    el('areaSize').textContent=d.points.length+' corners · '+areaText(area)
    if(d.kind==='extension') {
      const extra=addedArea(d.points)
      el('summary').textContent=extra<.01?'Уже в игре':areaText(extra)+' к добавлению'
      el('extensionInfo').textContent=extra<.01?'Участок уже в игре. Чтобы расширить зону, вынесите вершину за фиолетовую линию.':'Сохраните контур и скопируйте ссылку для Codex, чтобы расширить игровую зону.'
    } else {
      const ref=byWay.get(d.props.sourceWayId)
      const shot=ref?.views.includes(d.props.comparison) && globalThis.frunzeViews?.find(v=>v[0]===d.props.comparison)
      el('summary').textContent=shot?ref.name+' · '+shot[1].split(' · ').at(-1):d.props.footprintName||'Область проверки'
    }
    el('index').textContent='Вершина '+(d.active+1)+' из '+d.points.length
    el('remove').disabled=d.points.length<=3
  }
  comparisons?.area(el('compareEdited'),d.points,d.props)
  el('undoEdit').hidden=!d.history.length
  draftError(d.pending?'Завершите ввод координат.':geometryError(d.kind,d.points))
  remember()
  view.refresh()
}
function buildFeature(d,duplicate) {
  const now=new Date().toISOString()
  const properties={...d.props,createdAt:duplicate?now:d.props.createdAt||now,updatedAt:now}
  const {b,pos,alt,mapped}=atlas.info(center(d.points))
  properties.location={
    eastM:+pos[0].toFixed(2),northM:+pos[1].toFixed(2),elevationM:alt===null?null:+alt.toFixed(2),
    inPlayableArea:mapped,...(b?{osmWayId:b.id,address:b.title,...(b.model?{modelId:b.model.id}:{})}:{})
  }
  if(d.kind!=='pin')properties.areaM2=+Math.abs(signedArea(d.points.map(xy))).toFixed(2)
  if(d.kind==='extension')properties.outsideM2=+addedArea(d.points).toFixed(2)
  return {type:'Feature',id:duplicate?uid():d.id,properties,geometry:geometry(d.kind,d.points)}
}
async function save(duplicate=false,remove=false) {
  const d=state.draft
  if(store.busy || !d) return
  const err=geometryError(d.kind,d.points)
  if(!remove && err) {draftError(err);return message(err)}
  const next=remove?null:buildFeature(d,duplicate)
  panel.inert=true
  try {
    await store.change(duplicate?null:d.original,next)
    if(next) {
      view.layer(d.kind==='extension'?'extensions':'reviews',true)
      if(next.properties.status==='resolved')view.layer('resolved',true)
    }
    reset()
    if(d.fromList)reviews()
    message(remove?'Заметка удалена':d.kind==='extension' && addedArea(d.points)>=.01?'Расширение сохранено для следующей сборки':'Заметка сохранена на устройстве',next)
  } catch(e) {
    if(e instanceof Conflict){checkConflict();el('conflict').scrollIntoView({block:'nearest'})}
    else {
      const error=store.problem?'Нет связи с сервером. Черновик сохранён в этой вкладке.':e.message
      draftError(error);message(error)
    }
  } finally {panel.inert=false}
}

function inspect(point,place,zoom=false,prop=null) {
  const {pos,b:building,alt,mapped}=atlas.info(point)
  const b=place?.building?place:building
  const pano=b && panorama(b.id)
  const title=prop?objectLabel(prop.name)+' № '+prop.index:place?.title||b?.title||'Точка на карте'
  const id=b?.id??place?.id
  const details=[
    b?.name!==title?b?.name:null,
    b?.model?'Этажей в модели — '+b.model.levels:(b?.t['building:levels']?'Этажей — '+b.t['building:levels']:null),
    b?.model?'Модель '+b.model.id:null
  ].filter(Boolean).join(' · ')
  Object.assign(state,{mode:'pan',draft:null,drawing:[],inspection:{b,point}})
  remember()
  openPanel('inspect',`<div class="panelHead row"><h2>${prop?'Объект сцены':b?'Здание':'Место'}</h2>${btn('frame','zoom','Приблизить место')}${btn('close','close','Закрыть сведения')}</div>
    <div class="scroll">
      <div class="locationTitle">${icon(b?'building':'focus',21)}<h2>${escape(title)}</h2></div>
      <p class="muted">${mapped?'В игровой зоне':'За границей игры'}${details?' · '+escape(details):''}</p>
      <div class="coordCard">
        <div class="row between"><span class="mono">${format(point)}</span>${btn('copyPos','copy','Скопировать координаты')}</div>
        <div class="mono">${survey(pos,alt)}</div>
      </div>
      <button id="compareInspected" class="compareButton" aria-haspopup="dialog" hidden></button>
      <button id="pinHere" class="wide primary">${icon('pin')} Добавить метку</button>
      ${b?`<button id="outline" class="wide secondary">${icon('area')} Обвести по контуру здания</button>`:''}
      <hr>
      ${mapped?openGame([point]):''}
      ${pano?`<a href="${escape(pano.url)}" target="_blank" rel="noreferrer">Панорама · ${pano.provider} ${pano.year} ${icon('external',15)}</a>`:''}
      <a href="https://www.openstreetmap.org/${id?(b?'way':place.kind)+'/'+id:'?mlat='+point[1]+'&amp;mlon='+point[0]+'#map=19/'+point[1]+'/'+point[0]}" target="_blank" rel="noreferrer">OpenStreetMap ${id?'· '+id:''} ${icon('external',15)}</a>
    </div>`)
  if(b)comparisons?.at(el('compareInspected'),b.id)
  const frame=()=>b?view.fit(b.path.map(lonLat),8):view.go(point,Math.max(5,view.k))
  el('frame').onclick=frame
  el('close').onclick=()=>reset()
  el('copyPos').onclick=()=>copy(format(point),'Координаты скопированы')
  el('pinHere').onclick=()=>newReview('pin',[point],prop?{objectName:title,sourceProp:{name:prop.name,index:prop.index}}:{})
  if(b)el('outline').onclick=()=>newReview('area',b.path.map(q=>round(lonLat(q))),{footprintName:b.title,sourceWayId:b.id})
  if(zoom)frame()
  else view.reveal(point)
  view.fitted=false
  view.refresh()
}
function reviewLink(){
  if(!['#reviews','#reviews/active'].includes(location.hash))return false
  // On reload, a recovered edit takes precedence over a shortcut.
  if(!dirty() && !store.busy){
    Object.assign(filters,{q:'',kind:'',status:location.hash==='#reviews/active'?'active':''})
    reviews()
  }
  return true
}
function reviews() {
  reset()
  openPanel('list',`<div class="panelHead row"><h2>Заметки</h2>${btn('fitList','fit','Показать все отобранные заметки')}${btn('close','close','Закрыть заметки')}</div>
    <div class="scroll" id="reviewMatches"><div id="filters">
      <div class="searchFilter">${icon('search',17)}<input id="filter" type="search" placeholder="Текст, здание или ID" aria-label="Найти комментарий, здание или ID" value="${escape(filters.q)}"></div>
      <div class="row"><select aria-label="Фильтр по виду" id="kindFilter">${opts({'':'Все виды',...fields.kind},filters.kind)}</select>
      <select aria-label="Фильтр по статусу" id="statusFilter">${opts({'':'Все статусы',active:'Незакрытые',...fields.status},filters.status)}</select></div>
    </div>
    <div id="list"></div></div>
    <div class="panelFoot row"><button class="secondary" id="copyPrompt">${icon('copy',16)} Задание для Codex</button></div>`)
  el('close').onclick=()=>reset()
  el('copyPrompt').onclick=()=>copy(prompt,'Задание скопировано')
  el('filter').oninput=e=>{filters.q=e.target.value;renderList()}
  for(const key of ['status','kind'])el(key+'Filter').onchange=e=>{filters[key]=e.target.value;renderList()}
  renderList()
}
function renderList() {
  const query=filters.q.toLowerCase().trim(), folded=normal(query)
  const rows=store.features.filter(f=>{
    const p=f.properties
    if(filters.kind&&p.kind!==filters.kind)return false
    if(filters.status==='active')return p.status!=='resolved'
    return !filters.status||p.status===filters.status
  }).map(feature=>({feature,sites:comparisons?.forReview(feature)??[]})).filter(({feature,sites})=>{
    if(!query)return true
    const p=feature.properties
    return [feature.id,p.comment,p.location?.address,p.footprintName,...sites.flatMap(s=>[s.name,s.detail,s.id])]
      .some(word=>{
        const label=String(word??'').toLowerCase()
        return label.includes(query)||(folded&&normal(label).includes(folded))
      })
  })
  const rank=p=>(p.status==='resolved'?10:0)+(p.priority==='high'?0:1)
  rows.sort(({feature:a},{feature:b})=>rank(a.properties)-rank(b.properties)||Date.parse(b.properties.updatedAt)-Date.parse(a.properties.updatedAt))
  el('fitList').disabled=!rows.length
  el('fitList').onclick=()=>view.fit(rows.flatMap(r=>coords(r.feature)))
  el('filters').hidden=!store.features.length
  const group=reviewGroup(rows)
  const batch=group.length?`<button id="compareList" aria-haspopup="dialog">
    ${icon('building',18)}<span>Сравнить · ${quantity(group.length,'building')}</span>${icon('right',18)}
  </button>`:''
  const cards=rows.map(({feature:f,sites})=>{
    const p=f.properties
    const addition=p.kind==='extension'?addedArea(coords(f)):null
    const label=addition===null?'Без комментария':addition<.01?'Уже в игре':areaText(addition)+' к добавлению'
    const s=sites.find(site=>site.id===p.sourceWayId)??sites[0]
    const camera=s&&(s.views.includes(p.comparison)?p.comparison:s.views[0])
    const names=sites.map(site=>site.name)
    const caption=names.slice(0,2).join(', ')+(names.length>2?' и ещё '+(names.length-2):'')
    const shots=new Set(sites.flatMap(site=>site.views)).size
    const detail=sites.length>1?quantity(sites.length,'building'):s?.name
    const models=s?`<span class="modelSummary">
      <img src="/frames/${camera}-after.jpg" alt="" loading="lazy">
      <span>${escape(detail)} · ${quantity(shots,'view')}<small>${escape(sites.length>1?caption:s.detail)}</small></span>
    </span>`:''
    return `<button class="reviewRow" data-id="${escape(f.id)}">
      <span class="row">${typeBadge(p.kind)}${p.priority==='high'?'<span class="high">'+icon('flag',13)+' Высокий</span>':''}<small class="status ${p.status}">${fields.status[p.status]}</small></span>
      <strong>${escape(p.comment||p.footprintName||p.location?.address||label)}</strong>
      ${models}
      <span class="row between"><small class="mono">#${escape(f.id.slice(0,8))}</small><small>${escape(date(p.updatedAt))}</small></span>
    </button>`
  }).join('') || (store.features.length?'<p class="empty">Нет подходящих заметок</p>':
    '<div class="empty">'+icon('reviews',32)+'<h3>Заметок пока нет</h3><p>Поставьте метку, обведите область или отметьте расширение.</p><button id="first" class="secondary">'+icon('pin',17)+' Добавить метку</button></div>')
  el('list').innerHTML=batch+cards
  if(group.length)el('compareList').onclick=()=>comparisons.showGroup(group)
  for(const b of el('list').querySelectorAll('[data-id]')) b.onclick=()=>openFeature(store.find(b.dataset.id))
  if(el('first'))el('first').onclick=()=>start('pin')
}

let matches=[],chosen=0
function searchResults() {
  const q=search.value.trim()
  const decimalPair=q.match(/^(\d+,\d+)\s*[;\s]\s*(\d+,\d+)$/)
  const parts=decimalPair?decimalPair.slice(1).map(n=>Number(n.replace(',','.'))):q.split(/[,;\s]+/).map(Number)
  const byCoord=valid(parts) && parts.every(Number.isFinite)
  if(byCoord) {
    const p=parts[0]>parts[1]?[parts[1],parts[0]]:parts
    matches=xy(p).every(n=>Math.abs(n)<200000)?[{title:format(p),pos:xy(p),kind:'point'}]:[]
  } else matches=places(atlas,q)
  chosen=0
  el('matches').hidden=!q
  el('matches').innerHTML=matches.map((p,i)=>{
    const detail=p.model?'Модель '+p.model.id:p.kind==='point'?'Координаты':p.kind==='street'?'Улица':p.kind==='way'?'Линия OSM '+p.id:'Точка OSM '+p.id
    return '<button class="'+(i===0?'active':'')+'">'+icon(p.building?'building':'pin')+'<span>'+escape(p.title)+'<small>'+detail+(p.name && p.title!==p.name?' · '+escape(p.name):'')+'</small></span></button>'
  }).join('') || '<p>Ничего не найдено. Попробуйте «Фрунзе 47» или введите широту и долготу рядом с районом.</p>'
  for(const [i,b] of el('matches').querySelectorAll('button').entries()) b.onclick=()=>choose(i)
}
function choose(i) {
  const place=matches[i]
  if(!place) return
  closeSearch()
  const point=round(lonLat(place.pos))
  if(dirty()||state.mode!=='pan') {
    if(place.building)view.fit(place.path.map(lonLat),6)
    else view.go(point,4)
  } else inspect(point,place,true)
}
function closeSearch() {
  el('matches').hidden=true
  el('header').classList.remove('searching')
  search.blur()
}
function showSearch(){
  el('header').classList.add('searching')
  search.focus()
  search.select()
  searchResults()
}
search.oninput=search.onfocus=searchResults
search.onkeydown=e=>{
  if(e.key==='Escape')closeSearch()
  else if(e.key==='Enter'){e.preventDefault();choose(chosen)}
  else if(matches.length && ['ArrowDown','ArrowUp'].includes(e.key)) {
    e.preventDefault()
    chosen=(chosen+(e.key==='ArrowDown'?1:-1)+matches.length)%matches.length
    for(const [i,b] of el('matches').querySelectorAll('button').entries()) {
      b.classList.toggle('active',i===chosen)
      if(i===chosen)b.scrollIntoView({block:'nearest'})
    }
  }
  e.stopPropagation()
}
el('showSearch').onclick=showSearch
el('exitSearch').onclick=()=>{search.value='';closeSearch()}


function toggle(button,menu,on=el(menu).hidden) {
  el(menu).hidden=!on
  el(button).setAttribute('aria-expanded',on)
}
function options(on){toggle('more','options',on)}
function layers(on){toggle('toggleLayers','layers',on)}
document.addEventListener('pointerdown',e=>{
  if(!e.target.closest('#options,#more')) options(false)
  if(!e.target.closest('#layers,#toggleLayers')) layers(false)
  if(!e.target.closest('#searchWrap,#showSearch')) closeSearch()
})
el('more').onclick=()=>options()
el('options').onclick=()=>options(false)
el('toggleLayers').onclick=()=>layers()
el('closeLayers').onclick=()=>layers(false)
el('showReviews').onclick=()=>leave(()=>state.page==='list'?reset():reviews())
el('connection').onclick=()=>{
  const path=store.mode==='scratch'?'.scratch':'data'
  modal('Заметки на устройстве','<p>'+(store.problem?escape(store.problem)+' Перезапустите программу запуска, чтобы восстановить связь.':'Сохранённые заметки видны всем чатам этого проекта.')+
    '</p><code>review/'+path+'/feedback.geojson</code><p>Черновики остаются в этой вкладке. Сохранённые записи доступны в разделе «Заметки».</p>','Скопировать задание',()=>copy(prompt,'Задание скопировано'))
}
el('position').onclick=()=>copy(el('position').textContent,'Координаты скопированы')
el('areaInfo').onclick=()=>modal('Игровая зона',
  '<p>Площадь игровой зоны в Ярославле — '+(Math.abs(signedArea(boundary.map(xy)))/1e6).toFixed(5).replace('.',',')+' км². Фиолетовая линия показывает границу в игре.</p>'+
  (state.growth?'<p>Исходная площадь — '+areaText(state.growth.start)+', добавлено <b>'+areaText(state.growth.added)+'</b> (+'+state.growth.percent.toFixed(2).replace('.',',')+'%). Нажмите <b>Добавлено</b>, чтобы сравнить границы на карте.</p>':'')+
  (state.growth?.marked?'<p>Участок у Дунайки добавил <b>'+areaText(state.growth.marked)+'</b>.</p>':'')+
  (state.growth?.roads?'<p>Жёлтая полоса добавила <b>'+areaText(state.growth.roads)+'</b> для проезда от мастерской до проспекта Фрунзе по Ярославской улице.</p>':'')+
  (state.growth?.landing?'<p>Синий участок добавил <b>'+areaText(state.growth.landing)+'</b> для остановки «Улица Лескова» в сторону центра, перехода и дорожек.</p>':'')+
  '<p>Широта, долгота · WGS84</p>'+boundary.map(p=>'<code>'+format(p)+'</code>').join(''),'Показать район',()=>view.fit())
el('help').onclick=()=>modal('Как оставить заметку',`
  <p>Перетаскивайте карту мышью или пальцем. Масштаб меняется колёсиком, двумя пальцами и кнопками + и −. Нажмите на здание, чтобы посмотреть его модель, поставить метку или обвести его по контуру.</p>
  <p><b>Метка</b> обозначает точку. Для <b>области</b> или <b>расширения</b> укажите хотя бы три вершины и нажмите «Готово» или первую вершину. При расширении контур притягивается к границе игры. Удерживайте Alt, чтобы отключить привязку.</p>
  <p>В открытой заметке можно двигать метку или вершины, менять координаты и статус. Сохраните изменения, прежде чем копировать ссылку для Codex.</p>
  <p>Нажмите <b>Здания</b> или <kbd>B</kbd>, чтобы сравнить модели. Откройте область, чтобы увидеть здания в ней. Стрелки влево и вправо меняют ракурс, вверх и вниз — здание.</p>
  <p>Поиск принимает адреса на русском и английском, ID линий OSM и координаты. Для просмотра за границей района включите карту из интернета в разделе «Слои».</p>
  <p><kbd>V</kbd> Обзор &nbsp; <kbd>P</kbd> Метка &nbsp; <kbd>A</kbd> Область &nbsp; <kbd>E</kbd> Расширение</p>
  <p><kbd>F</kbd> Весь район &nbsp; <kbd>/</kbd> Поиск &nbsp; <kbd>Esc</kbd> Отмена</p>
  <p>Карта © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">участники OpenStreetMap</a> · ODbL</p>`)
el('copyAll').onclick=()=>copy(prompt,'Задание скопировано')
el('export').onclick=()=>{
  if(!store.tag)return message('Сначала подключитесь к локальному серверу.')
  const data=new Blob([JSON.stringify(store.collection,null,2)+'\n'],{type:'application/geo+json'})
  const link=document.createElement('a')
  link.href=URL.createObjectURL(data)
  link.download='frunze-feedback-'+new Date().toISOString().slice(0,10)+'.geojson'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),2000)
}
el('import').onclick=()=>el('upload').click()
el('upload').onchange=async e=>{
  const file=e.target.files[0]
  if(!file)return
  e.target.value=''
  try{
    if(file.size>8*1024*1024)throw new Error('Выберите файл размером до 8 МиБ.')
    const {added,duplicates}=importFeatures(JSON.parse(await file.text()),store.features)
    if(!added.length)return message('В файле нет новых заметок.')
    modal('Импортировать GeoJSON?',`<p>В проект будет добавлено заметок — ${added.length}. Пропустим совпадающие ID — ${duplicates}. Сохранённые заметки не изменятся.</p>`,'Импортировать',async()=>{
      try{await store.addAll(added);message('Добавлено заметок — '+added.length);if(!dirty())reviews()}
      catch(err){message(err.message)}
    })
  }catch(err){modal('Не удалось импортировать файл','<p>'+escape(err instanceof SyntaxError?'Проверьте синтаксис JSON.':err.message)+'</p>')}
}
for(const b of document.querySelectorAll('[data-mode]')) b.onclick=()=>start(b.dataset.mode)
el('undo').onclick=undoCorner
el('finish').onclick=finish
el('cancel').onclick=()=>start('pan')
document.addEventListener('keydown',e=>{
  alt=e.altKey
  if(!view || dialog.open || el('buildings').open || store.busy) return
  if(e.key==='Escape') {
    if(!el('layers').hidden)return layers(false)
    if(!el('options').hidden)return options(false)
    if(state.page==='edit') el('close').click()
    else start('pan')
    return
  }
  if((e.metaKey||e.ctrlKey)&&e.key==='Enter'&&state.draft){e.preventDefault();el('save').click();return}
  if(e.target.closest('input,textarea,select')||e.altKey||e.metaKey||e.ctrlKey)return
  const key=e.key.toLowerCase()
  const mode={v:'pan',a:'area',e:'extension',p:'pin'}[key]
  if(mode)start(mode)
  if(key==='b')comparisons?.open()
  if(key==='f')view.fit()
  if(key==='+'||key==='=')view.zoom(1.55)
  if(key==='-')view.zoom(1/1.55)
  if(key==='/'){e.preventDefault();showSearch()}
  if(key==='?')el('help').click()
  if(drawing(state)) {
    if(key==='backspace'){e.preventDefault();undoCorner()}
    if(key==='enter' && state.drawing.length>=3){e.preventDefault();finish()}
  }
})
document.addEventListener('keyup',e=>alt=e.altKey)
window.addEventListener('blur',()=>alt=false)
async function load(url) {
  const r=await fetch(url)
  if(!r.ok)throw new Error('Не удалось загрузить '+url)
  return r.json()
}
async function init() {
  try {
    const [osm,world]=await Promise.all([load('/map.osm.json.gz'),load('/world.json.gz').catch(()=>null),store.pull()])
    atlas=makeAtlas(osm,world||{buildings:[],props:{},garagePlots:[]})
    state.growth=mapGrowth(world)
    if(state.growth)el('compareArea').querySelector('strong').textContent='+'+areaText(state.growth.added)
    el('areaInfo').querySelector('strong').textContent=areaText(Math.abs(signedArea(boundary.map(xy))))
    if(!world) {
      for(const name of ['models','props'])document.querySelector('[data-layer="'+name+'"]').disabled=true
      message('Модели проекта недоступны. Открыта локальная копия OpenStreetMap.')
    }
    view=new View(atlas,{message,paint:(ctx,v)=>paint(ctx,v,state,store.features),
      handle:(p,t)=>!store.busy && handleAt(p,view,state,t),drag,drop,hover,tap})
    comparisons=installComparisons(atlas,{
      currentID:()=>state.draft?.props.sourceWayId,
      onMap:site=>leave(()=>inspect(site.point,site.way,true)),
      onMark:(site,shot)=>{
        if(state.draft?.props.sourceWayId===site.id) {
          state.draft.props.comparison=shot.id
          updateDraft()
          el('comment').focus({preventScroll:true})
          message('Ракурс выбран. Сохраните заметку, чтобы закрепить его.')
          return
        }
        leave(()=>{
          newReview('area',site.outline,{footprintName:site.name,sourceWayId:site.id,comparison:shot.id})
          view.fit(site.outline,9)
        })
      }
    })
    el('header').inert=false
    el('map').inert=false
    el('loading').hidden=true
    tools()
    restore()
    if(location.hash==='#coverage')compareCoverage(true)
    else if(!reviewLink())comparisons?.deepLink()
  }catch(err){
    el('loading').hidden=false
    el('loading').textContent='Карта недоступна · '+err.message+'. Проверьте файлы карты и обновите страницу.'
    console.error(err)
  }
}
init()
