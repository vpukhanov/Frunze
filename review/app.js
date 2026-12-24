import {boundary,xy,lonLat,round,valid,format,center,coords,geometry,geometryError,signedArea,areaText,addedArea,distance,clamp,gameFragment,partialFlyover,mapGrowth} from './geo.js'
import {makeAtlas,places,panorama} from './atlas.js'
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
const date=t=>new Date(t).toLocaleString(undefined,{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})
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
    action.innerHTML=icon('copy',15)+' Copy reference'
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
  const title=partial?'Fly over mapped part':points.length>1?'Fly over area in game':'Visit in game'
  let coverage=''
  if(partial){
    const percent=100*(1-partial.outside/partial.area)
    const amount=percent>=99.95?'Over 99.9':percent<.05?'Under 0.1':percent.toFixed(1)
    coverage='<p class="hint" id="partialCoverage">'+amount+'% mapped · '+areaText(partial.outside)+' outside the playable area</p>'
  }
  return coverage+'<a href="/game'+fragment+'" target="_blank" rel="noopener noreferrer" class="openGame"'+
    (partial?' aria-describedby="partialCoverage"':'')+'>'+title+icon('external',16)+'</a>'
}
function reference(feature) {
  const kind=feature.properties.kind,points=coords(feature)
  let action='Inspect the mapped location and address the saved comment.'
  if(kind==='extension')action=addedArea(points)<.01
    ?'Verify this integrated extension in the game and review map. Address the saved comment and any remaining terrain, building, collision or routing issues.'
    :'Extend the playable area through this polygon. Update the terrain, models, collision and routes, then verify access in the game and review map.'
  if(byWay.get(feature.properties.sourceWayId)?.views.includes(feature.properties.comparison))action+=
    ' Look at OSM way '+feature.properties.sourceWayId+' and the “'+feature.properties.comparison+'” comparison in tools/architecture/review/index.html.'
  copy('Read review/data/feedback.geojson, feature ID '+feature.id+
    ' ('+fields.kind[kind].toLowerCase()+', '+format(center(points))+'). '+action,'Reference copied')
}
function modal(title,content,yes='Done',action=null,danger=false) {
  dialog.innerHTML='<div class="row between"><h2>'+escape(title)+'</h2>'+btn('dismiss','close','Close dialog')+
    '</div><div class="dialogContent">'+content+'</div><div class="row dialogActions">'+
    (action?'<button id="no">Cancel</button>':'')+'<button class="'+(danger?'filledDanger':'primary')+'" id="yes">'+escape(yes)+'</button></div>'
  el('dismiss').onclick=()=>dialog.close()
  if(action) el('no').onclick=()=>dialog.close()
  el('yes').onclick=()=>{dialog.close();action?.()}
  dialog.showModal()
}
async function copy(text,what='Copied') {
  try {await navigator.clipboard.writeText(text);message(what)}
  catch {
    modal('Copy text','<textarea id="manualCopy" rows="5" readonly>'+escape(text)+'</textarea>')
    el('manualCopy').select()
  }
}
function connection(status) {
  const c=el('connection')
  if(status==='saved' && dirty())status='draft'
  c.dataset.state=status
  const text=({saved:store.mode==='scratch'?'Test data':'Saved locally',draft:'Unsaved draft',saving:'Saving…',error:'Disconnected'})[status]
  c.querySelector('span').textContent=text
  c.title=store.problem||text
  c.setAttribute('aria-label',text+' · local save status')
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
  } catch {message('Draft recovery is unavailable. Save before reloading.')}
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
  message('Restored your unsaved draft in this tab.')
}
function leave(next) {
  if(store.busy) return message('Wait for the current save.')
  if(dirty()) modal('Discard changes?','<p>Your unsaved edits in this tab will be lost.</p>','Discard',next,true)
  else next()
}
function compareCoverage(on) {
  const active=Boolean(on && state.growth && !state.page && state.mode==='pan' && !state.drawing.length)
  if(active && !view.layers.boundary)view.layer('boundary',true)
  state.compare=active
  const b=el('compareArea')
  b.setAttribute('aria-pressed',String(active))
  b.title=active?'Restore saved reviews':'Compare the current map with the original four corners'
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
  el('instructions').textContent=!shape?'Click the map to place a pin':n<3?
    (!n?'Place the first corner':n===1?'Add two more corners':'Add another corner'):
    n+' corners · '+areaText(Math.abs(signedArea(state.drawing.map(xy))))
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
      if(handle.insert)title='Insert corner'
      if(drawing(state) && handle.index===0 && state.drawing.length>=3) title='Finish shape'
    }
    if(state.mode!=='pan') {
      const target=snap(p,view,state,alt)
      data={cursor:view.project(target.point),snap:target.snap}
      if(!title && target.snap) title='Snap to boundary'
    } else if(!state.draft) {
      const feature=featureAtPixel(p)
      const pos=view.toLocal(p)
      const prop=view.layers.props && view.k>=1.6 && atlas.nearest(pos,8/view.k)
      if(feature) {
        data.feature=feature
        title=feature.properties.comment||fields.kind[feature.properties.kind]
        cursor='pointer'
      } else if(prop) {cursor='pointer';title=prop.name+' #'+prop.index}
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
      else message('Drag the marker or a corner to move it. Save or cancel to leave.')
    }
    return
  }
  const point=snap(p,view,state,alt).point
  if(state.mode==='pin') newReview('pin',[point])
  else if(drawing(state)){
    if(handle?.index===0 && state.drawing.length>=3) return finish()
    if(handle) return message('Choose a new corner or drag this one.')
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
      ${d.fromList?btn('back','arrow','Back to reviews'):''}
      <h2>${d.original?'Edit':'New'} ${fields.kind[d.kind].toLowerCase()}</h2>
      ${btn('frame','fit','Focus on review')}${btn('close','close','Close editor')}
    </div>
    <div class="scroll">
      <div class="row between">${typeBadge(d.kind)}<span id="areaSize" class="muted"></span></div>
      <div id="summary"></div>
      ${ext?'<p class="proposal" id="extensionInfo"></p>':''}
      <button id="compareEdited" class="compareButton" aria-haspopup="dialog" hidden></button>
      <div id="conflict" class="warning" hidden>
        <b>This review has changed elsewhere.</b>
        <p id="theirs"></p>
        <div class="row"><button id="latest" class="secondary">Load latest</button><button id="duplicate" class="secondary">Save as new</button></div>
      </div>
      <label class="field">Comment
        <textarea id="comment" placeholder="${ext?'What should this extension include?':'What needs attention here?'}" maxlength="10000" rows="4">${escape(d.props.comment)}</textarea>
      </label>
      <div class="row fieldRow">
        <label class="field">Status<select id="status">${opts(fields.status,d.props.status)}</select></label>
        <label class="field">Priority<select id="priority">${opts({normal:'Normal',high:'High'},d.props.priority)}</select></label>
      </div>
      <details id="location" ${pin?'open':''}>
        <summary>${icon('focus',17)} ${pin?'Pin coordinates':'Edit corners'} ${icon('down',16)}</summary>
        ${pin?'':`<div class="row stepper">${btn('prev','left','Previous corner')}<span id="index"></span>${btn('next','right','Next corner')}${btn('remove','trash','Remove corner','icon danger')}</div>`}
        <div class="row fieldRow">
          <label class="field">Latitude<input id="lat" inputmode="decimal" autocomplete="off"></label>
          <label class="field">Longitude<input id="lon" inputmode="decimal" autocomplete="off"></label>
        </div>
        <div id="survey" class="mono"></div>
      </details>
      <p class="hint">${pin?'Drag the pin to move it.':'Drag a corner to move it. Select + on an edge to add a corner.'}</p>
      <button id="undoEdit" hidden class="smallButton">${icon('undo',16)} Undo move</button>
      <div id="error" role="alert" class="error" hidden></div>
      ${d.original?`<hr>${openGame(coords(d.original),d.kind)}<button class="wide secondary" id="copyRef">${icon('copy',17)} Copy reference for Codex</button>
        <div class="row between savedMeta"><span class="mono">#${escape(d.id.slice(0,8))}</span><small>Saved ${escape(date(d.props.updatedAt))}</small></div>`:''}
    </div>
    <div class="panelFoot row">
      ${d.original?btn('delete','trash','Delete review','icon danger'):''}
      <button id="cancelEdit">Cancel</button>
      <button class="primary" id="save">${icon('check',17)} ${d.original?'Save changes':'Save review'}</button>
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
    el('theirs').textContent=item?'Latest · '+(item.properties.comment||'No comment'):'It was deleted. Your draft is still here.'
    el('latest').textContent=item?'Load latest':'Dismiss draft'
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
    const point=pair.map(Number)
    if(!pair.every(Boolean) || !valid(point) || xy(point).some(n=>Math.abs(n)>200000)) {
      d.pending=pair
      remember()
      draftError('Enter coordinates near Frunze in decimal degrees.')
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
    el('delete').onclick=()=>modal('Delete this review?','<p>This removes the saved '+fields.kind[d.kind].toLowerCase()+' from the local GeoJSON file.</p>','Delete',()=>save(false,true),true)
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
  return 'E '+x.toFixed(1)+' m · N '+y.toFixed(1)+' m'+(alt===null?'':' · '+alt.toFixed(1)+' m elev.')
}
function updateDraft() {
  const d=state.draft, pin=d.kind==='pin'
  updateCoords()
  const {b,mapped}=atlas.info(center(d.points))
  if(pin) {
    el('summary').textContent=d.props.objectName||b?.title||'Map location'
    el('areaSize').textContent=mapped?'In mapped area':'Outside mapped area'
  } else {
    const area=Math.abs(signedArea(d.points.map(xy)))
    el('areaSize').textContent=d.points.length+' corners · '+areaText(area)
    if(d.kind==='extension') {
      const extra=addedArea(d.points)
      el('summary').textContent=extra<.01?'Included in this map':areaText(extra)+' to add'
      el('extensionInfo').textContent=extra<.01?'The playable area covers this outline. Drag a corner beyond the purple line to expand it further.':'Save this outline and copy its reference to have Codex extend the game.'
    } else {
      const ref=byWay.get(d.props.sourceWayId)
      const shot=ref?.views.includes(d.props.comparison) && globalThis.frunzeViews?.find(v=>v[0]===d.props.comparison)
      el('summary').textContent=shot?ref.name+' · '+shot[1].split(' · ').at(-1):d.props.footprintName||'Review area'
    }
    el('index').textContent='Corner '+(d.active+1)+' of '+d.points.length
    el('remove').disabled=d.points.length<=3
  }
  comparisons?.area(el('compareEdited'),d.points,d.props)
  el('undoEdit').hidden=!d.history.length
  draftError(d.pending?'Finish editing the coordinates.':geometryError(d.kind,d.points))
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
    message(remove?'Review deleted':d.kind==='extension' && addedArea(d.points)>=.01?'Extension saved for the next map build':'Review saved locally',next)
  } catch(e) {
    if(e instanceof Conflict){checkConflict();el('conflict').scrollIntoView({block:'nearest'})}
    else {
      const error=store.problem?'Could not reach the server. Your draft is still here.':e.message
      draftError(error);message(error)
    }
  } finally {panel.inert=false}
}

function inspect(point,place,zoom=false,prop=null) {
  const {pos,b:building,alt,mapped}=atlas.info(point)
  const b=place?.building?place:building
  const pano=b && panorama(b.id)
  const title=prop?prop.name+' #'+prop.index:place?.title||b?.title||'Map location'
  const id=b?.id??place?.id
  const details=[
    b?.name!==title?b?.name:null,
    b?.model?b.model.levels+' model levels':(b?.t['building:levels']?b.t['building:levels']+' levels':null),
    b?.model?'Model '+b.model.id:null
  ].filter(Boolean).join(' · ')
  Object.assign(state,{mode:'pan',draft:null,drawing:[],inspection:{b,point}})
  remember()
  openPanel('inspect',`<div class="panelHead row"><h2>${prop?'Scene object':b?'Building':'Location'}</h2>${btn('frame','zoom','Zoom to location')}${btn('close','close','Close details')}</div>
    <div class="scroll">
      <div class="locationTitle">${icon(b?'building':'focus',21)}<h2>${escape(title)}</h2></div>
      <p class="muted">${mapped?'Inside mapped area':'Outside mapped area'}${details?' · '+escape(details):''}</p>
      <div class="coordCard">
        <div class="row between"><span class="mono">${format(point)}</span>${btn('copyPos','copy','Copy coordinates')}</div>
        <div class="mono">${survey(pos,alt)}</div>
      </div>
      <button id="compareInspected" class="compareButton" aria-haspopup="dialog" hidden></button>
      <button id="pinHere" class="wide primary">${icon('pin')} Add pin here</button>
      ${b?`<button id="outline" class="wide secondary">${icon('area')} Use building outline</button>`:''}
      <hr>
      ${mapped?openGame([point]):''}
      ${pano?`<a href="${escape(pano.url)}" target="_blank" rel="noreferrer">Street panorama · ${pano.provider} ${pano.year} ${icon('external',15)}</a>`:''}
      <a href="https://www.openstreetmap.org/${id?(b?'way':place.kind)+'/'+id:'?mlat='+point[1]+'&amp;mlon='+point[0]+'#map=19/'+point[1]+'/'+point[0]}" target="_blank" rel="noreferrer">OpenStreetMap ${id?'· '+id:''} ${icon('external',15)}</a>
    </div>`)
  if(b)comparisons?.at(el('compareInspected'),b.id)
  const frame=()=>b?view.fit(b.path.map(lonLat),8):view.go(point,Math.max(5,view.k))
  el('frame').onclick=frame
  el('close').onclick=()=>reset()
  el('copyPos').onclick=()=>copy(format(point),'Coordinates copied')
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
  openPanel('list',`<div class="panelHead row"><h2>Reviews</h2>${btn('fitList','fit','Fit shown reviews')}${btn('close','close','Close reviews')}</div>
    <div class="scroll" id="reviewMatches"><div id="filters">
      <div class="searchFilter">${icon('search',17)}<input id="filter" type="search" placeholder="Comment, building or ID" aria-label="Find a comment, building or ID" value="${escape(filters.q)}"></div>
      <div class="row"><select aria-label="Filter by type" id="kindFilter">${opts({'':'All types',...fields.kind},filters.kind)}</select>
      <select aria-label="Filter by status" id="statusFilter">${opts({'':'All statuses',active:'Unresolved',...fields.status},filters.status)}</select></div>
    </div>
    <div id="list"></div></div>
    <div class="panelFoot row"><button class="secondary" id="copyPrompt">${icon('copy',16)} Copy prompt for Codex</button></div>`)
  el('close').onclick=()=>reset()
  el('copyPrompt').onclick=()=>copy(prompt,'Prompt copied')
  el('filter').oninput=e=>{filters.q=e.target.value;renderList()}
  for(const key of ['status','kind'])el(key+'Filter').onchange=e=>{filters[key]=e.target.value;renderList()}
  renderList()
}
function renderList() {
  const query=filters.q.toLowerCase().trim()
  const rows=store.features.filter(f=>{
    const p=f.properties
    if(filters.kind&&p.kind!==filters.kind)return false
    if(filters.status==='active')return p.status!=='resolved'
    return !filters.status||p.status===filters.status
  }).map(feature=>({feature,sites:comparisons?.forReview(feature)??[]})).filter(({feature,sites})=>{
    if(!query)return true
    const p=feature.properties
    return [feature.id,p.comment,p.location?.address,p.footprintName,...sites.flatMap(s=>[s.name,s.detail,s.id])]
      .some(word=>String(word??'').toLowerCase().includes(query))
  })
  const rank=p=>(p.status==='resolved'?10:0)+(p.priority==='high'?0:1)
  rows.sort(({feature:a},{feature:b})=>rank(a.properties)-rank(b.properties)||Date.parse(b.properties.updatedAt)-Date.parse(a.properties.updatedAt))
  el('fitList').disabled=!rows.length
  el('fitList').onclick=()=>view.fit(rows.flatMap(r=>coords(r.feature)))
  el('filters').hidden=!store.features.length
  const group=reviewGroup(rows)
  const count=(n,word)=>n+' '+word+(n===1?'':'s')
  const batch=group.length?`<button id="compareList" aria-haspopup="dialog">
    ${icon('building',18)}<span>Compare ${count(group.length,'building')}</span>${icon('right',18)}
  </button>`:''
  const cards=rows.map(({feature:f,sites})=>{
    const p=f.properties
    const addition=p.kind==='extension'?addedArea(coords(f)):null
    const label=addition===null?'No comment':addition<.01?'Included in this map':areaText(addition)+' to add'
    const s=sites.find(site=>site.id===p.sourceWayId)??sites[0]
    const camera=s&&(s.views.includes(p.comparison)?p.comparison:s.views[0])
    const names=sites.map(site=>site.name)
    const caption=names.slice(0,2).join(', ')+(names.length>2?' + '+(names.length-2)+' more':'')
    const shots=new Set(sites.flatMap(site=>site.views)).size
    const detail=sites.length>1?count(sites.length,'building'):s?.name
    const models=s?`<span class="modelSummary">
      <img src="/frames/${camera}-after.jpg" alt="" loading="lazy">
      <span>${escape(detail)} · ${count(shots,'view')}<small>${escape(sites.length>1?caption:s.detail)}</small></span>
    </span>`:''
    return `<button class="reviewRow" data-id="${escape(f.id)}">
      <span class="row">${typeBadge(p.kind)}${p.priority==='high'?'<span class="high">'+icon('flag',13)+' High</span>':''}<small class="status ${p.status}">${fields.status[p.status]}</small></span>
      <strong>${escape(p.comment||p.footprintName||p.location?.address||label)}</strong>
      ${models}
      <span class="row between"><small class="mono">#${escape(f.id.slice(0,8))}</small><small>${escape(date(p.updatedAt))}</small></span>
    </button>`
  }).join('') || (store.features.length?'<p class="empty">No matching reviews</p>':
    '<div class="empty">'+icon('reviews',32)+'<h3>No reviews yet</h3><p>Add a pin, draw an area or mark an extension.</p><button id="first" class="secondary">'+icon('pin',17)+' Add a pin</button></div>')
  el('list').innerHTML=batch+cards
  if(group.length)el('compareList').onclick=()=>comparisons.showGroup(group)
  for(const b of el('list').querySelectorAll('[data-id]')) b.onclick=()=>openFeature(store.find(b.dataset.id))
  if(el('first'))el('first').onclick=()=>start('pin')
}

let matches=[],chosen=0
function searchResults() {
  const q=search.value.trim()
  const parts=q.split(/[,;\s]+/).map(Number)
  const byCoord=valid(parts) && parts.every(Number.isFinite)
  if(byCoord) {
    const p=parts[0]>parts[1]?[parts[1],parts[0]]:parts
    matches=xy(p).every(n=>Math.abs(n)<200000)?[{title:format(p),pos:xy(p),kind:'point'}]:[]
  } else matches=places(atlas,q)
  chosen=0
  el('matches').hidden=!q
  el('matches').innerHTML=matches.map((p,i)=>{
    const detail=p.model?'Model '+p.model.id:p.kind==='point'?'Coordinates':p.kind==='street'?'Street':p.kind==='way'?'OSM way '+p.id:'OSM point '+p.id
    return '<button class="'+(i===0?'active':'')+'">'+icon(p.building?'building':'pin')+'<span>'+escape(p.title)+'<small>'+detail+(p.name && p.title!==p.name?' · '+escape(p.name):'')+'</small></span></button>'
  }).join('') || '<p>No local match. Try “Frunze 47” or a latitude, longitude pair near the project.</p>'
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
  modal('Local reviews','<p>'+(store.problem?escape(store.problem)+' Reopen the launcher to reconnect.':'Saved notes are available to any chat working in this project.')+
    '</p><code>review/'+path+'/feedback.geojson</code><p>Unsubmitted drafts stay in this browser tab. Open the Reviews list to find saved work.</p>','Copy prompt',()=>copy(prompt,'Prompt copied'))
}
el('position').onclick=()=>copy(el('position').textContent,'Coordinates copied')
el('areaInfo').onclick=()=>modal('Mapped area',
  '<p>The current playable area in Yaroslavl covers '+(Math.abs(signedArea(boundary.map(xy)))/1e6).toFixed(5)+' km². The purple line follows the game build.</p>'+
  (state.growth?'<p>Expanded from '+areaText(state.growth.start)+' by <b>'+areaText(state.growth.added)+'</b> (+'+state.growth.percent.toFixed(2)+'%). Use <b>Added land</b> on the map to compare the two outlines.</p>':'')+
  (state.growth?.marked?'<p>The marked Dunayka extension adds <b>'+areaText(state.growth.marked)+'</b>.</p>':'')+
  (state.growth?.roads?'<p>The amber strip adds <b>'+areaText(state.growth.roads)+'</b> to connect the workshop to Frunze Avenue along Yaroslavskaya Street.</p>':'')+
  (state.growth?.landing?'<p>The blue area adds <b>'+areaText(state.growth.landing)+'</b> for the city-bound Leskova stop, the crossing and the paved paths beside it.</p>':'')+
  '<p>Latitude, longitude · WGS84</p>'+boundary.map(p=>'<code>'+format(p)+'</code>').join(''),'Fit area',()=>view.fit())
el('help').onclick=()=>modal('Reviewing Frunze',`
  <p>Pan by dragging. Zoom with the wheel, pinch or + and −. Select a building to inspect its model, add a pin or trace its footprint.</p>
  <p><b>Pin</b> marks a point. For <b>Area</b> and <b>Extension</b>, add at least three corners and select Finish or the first corner. Extensions snap to the playable boundary. Hold Alt to skip snapping.</p>
  <p>Select a review to drag its marker or corners, edit coordinates and change status. Save it before sharing a reference with Codex.</p>
  <p>Use <b>Buildings</b> or press <kbd>B</kbd> to compare models. Open a review area to see just the buildings it touches. Use the left and right arrows to switch views and up and down for buildings.</p>
  <p>Use the search field for addresses in English or Russian, OSM way IDs, or latitude and longitude. Switch to the online map in Layers for places beyond the local extract.</p>
  <p><kbd>V</kbd> Pan &nbsp; <kbd>P</kbd> Pin &nbsp; <kbd>A</kbd> Area &nbsp; <kbd>E</kbd> Extension</p>
  <p><kbd>F</kbd> Fit &nbsp; <kbd>/</kbd> Search &nbsp; <kbd>Esc</kbd> Cancel</p>
  <p>Map data © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap contributors</a> · ODbL</p>`)
el('copyAll').onclick=()=>copy(prompt,'Prompt copied')
el('export').onclick=()=>{
  if(!store.tag)return message('Connect to the local server first.')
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
    if(file.size>8*1024*1024)throw new Error('Choose a file smaller than 8 MiB.')
    const {added,duplicates}=importFeatures(JSON.parse(await file.text()),store.features)
    if(!added.length)return message('No new reviews to import.')
    modal('Import GeoJSON?',`<p>Add ${added.length} reviews to this project. ${duplicates} matching IDs will be skipped. Existing reviews will be kept.</p>`,'Import',async()=>{
      try{await store.addAll(added);message('Imported '+added.length+' reviews');if(!dirty())reviews()}
      catch(err){message(err.message)}
    })
  }catch(err){modal('Cannot import file','<p>'+escape(err.message)+'</p>')}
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
  if(!r.ok)throw new Error('Cannot load '+url)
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
      message('Project models unavailable. Using the local OpenStreetMap extract.')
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
          message('View selected. Save the review to keep it.')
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
    el('loading').textContent='Map unavailable · '+err.message+'. Check local assets and reload.'
    console.error(err)
  }
}
init()
