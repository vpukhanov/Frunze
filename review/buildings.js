import {bounds,center,coords,geometryError,inside,lonLat,round,xy} from './geo.js'
import {byWay} from './sites.js'
import {icon} from './icons.js'

const el=id=>document.getElementById(id)
const slug=id=>/^[a-z0-9]{1,30}$/.test(id)
const catalog=new Map((globalThis.frunzeViews||[]).filter(([id])=>slug(id)).map(([id,title,note])=>{
  const [reference,url]=globalThis.frunzeReferences[id]
  return [id,{id,title,note,reference,url}]
}))
const file=(key,side='after')=>'/frames/'+key+'-'+side+'.jpg'
const wrap=(n,len)=>(n%len+len)%len

// Work in the same east/north metres as the game. Include clipped wings even
// when all the corners of the review and the building fall outside each other.
const overlaps=([x,y,X,Y],[u,v,U,V])=>!(x>U||u>X||y>V||v>Y)
function cuts(polygon,ring) {
  const side=([x,y],[u,v],[a,b])=>(u-x)*(b-y)-(v-y)*(a-x)
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const a=ring[j], b=ring[i], extent=bounds([a,b])
    for(let k=0,l=polygon.length-1;k<polygon.length;l=k++) {
      const c=polygon[l],d=polygon[k]
      if(!overlaps(extent,bounds([c,d])))continue
      if(side(a,b,c)*side(a,b,d)<0 && side(c,d,a)*side(c,d,b)<0)return true
    }
  }
  return false
}
export function intersects(area,body,box=bounds(area)) {
  const {outline:ring,holes=[]}=body
  if(!overlaps(box,bounds(ring)))return false
  if(area.some(p=>inside(p,ring)&&!holes.some(h=>inside(p,h))))return true
  if(area.length<3)return false
  return ring.some(p=>inside(p,area)) || inside(center(ring,holes),area) ||
    cuts(area,ring) || holes.some(h=>cuts(area,h))
}

export function listSites(atlas) {
  const entries=new Map(atlas.buildings.map(b=>[b.id,b]))
  const result=[]
  for(const s of byWay.values()){
    const way=entries.get(s.id)
    const shots=s.views.map(id=>catalog.get(id)).filter(Boolean)
    if(!way?.model||!shots.length)continue
    const {outline,holes=[]}=way.model
    const p=center(outline,holes)
    result.push({...s,shots,way,outline:outline.map(v=>round(lonLat(v))),point:round(lonLat(p))})
  }
  return result
}
export function within(sites,points) {
  if(!points?.length||points.length===2)return []
  const a=points.map(xy),box=bounds(a)
  return sites.filter(s=>intersects(a,s.way.model,box))
}

// The review list is already ranked by priority. Preserve that order when
// several notes include the same building. A saved camera takes precedence
// over the default view for that building.
export function reviewGroup(rows) {
  const result=new Map()
  for(const {sites,feature} of rows)for(const s of sites){
    const p=feature.properties
    const old=result.get(s.id)
    const camera=s.id===p.sourceWayId && s.views.includes(p.comparison) ? p.comparison : undefined
    if(!old||(camera&&!old.camera))result.set(s.id,{...s,camera})
  }
  return [...result.values()]
}

export function installComparisons(atlas,{onMap,onMark,currentID}) {
  const sites=listSites(atlas)
  const dialog=el('buildings'), opener=el('showBuildings')
  if(!sites.length)return null
  const byID=new Map(sites.map(s=>[s.id,s]))
  const button=(id,glyph,title)=>'<button id="'+id+'" class="icon" title="'+title+'" aria-label="'+title+'">'+icon(glyph,19)+'</button>'
  const keys=['before','after']
  let group=[],site,shot,position=44,linkActive=false
  dialog.innerHTML=`
    <header class="buildingHeader">
      <div class="buildingLabel">${icon('building',21)}<h2 id="buildingTitle">Building comparisons</h2></div>
      <div class="buildingChoice">
        ${button('priorBuilding','left','Previous building')}
        <select id="chooseBuilding" aria-label="Building"></select>
        ${button('nextBuilding','right','Next building')}
      </div>
      <span class="mono" id="buildingCount"></span>${button('endComparison','close','Close building comparisons')}
    </header>
    <div class="buildingBody">
      <div id="buildingList" role="group" aria-label="Buildings in view"></div>
      <section class="compareBody">
        <div id="pair">
          <img id="afterFrame" draggable="false" alt="">
          <img id="beforeFrame" draggable="false" alt="">
          <div class="pairMarker" aria-hidden="true"><span>${icon('left',16)}${icon('right',16)}</span></div>
          <span class="pairLabel old">Before</span><span class="pairLabel now">Current</span>
          <p id="pairProblem" hidden>This comparison is unavailable. Check the local gallery files.</p>
          <input type="range" id="pairSlider" min="0" max="100" aria-label="Original model on the left, current model on the right">
        </div>
        <div class="shotRow">
          <div class="shotTitle"><h3 id="siteName"></h3><div class="muted" id="siteDetail"></div></div>
          <div class="shotControls">${button('priorFrame','left','Previous view')}<select id="chooseFrame" aria-label="Building view"></select>${button('nextFrame','right','Next view')}</div>
        </div>
        <p id="siteNote" aria-live="polite"></p>
        <div class="pairActions">
          <button id="locateBuilding" class="secondary" aria-label="On map" title="On map">${icon('focus',17)}<span>On map</span></button>
          <a id="visitBuilding" rel="noreferrer" target="_blank">In game ${icon('external',15)}</a>
          <a id="siteSource" rel="noreferrer" target="_blank"></a>
          <button id="markBuilding" class="primary">${icon('area',17)}Comment on building</button>
        </div>
      </section>
    </div>`
  const slider=el('pairSlider'),list=el('buildingList'),buildings=el('chooseBuilding'),views=el('chooseFrame')
  function split(percent) {
    const pair=el('pair')
    position=percent
    slider.value=position
    slider.setAttribute('aria-valuetext',position+'% before, '+(100-position)+'% current')
    pair.style.setProperty('--cut',position+'%')
    pair.querySelector('.old').hidden=position<20
    pair.querySelector('.now').hidden=position>80
    pair.querySelector('.pairMarker').hidden=position===0||position===100
  }
  function openFrame(index) {
    shot=site.shots[wrap(index,site.shots.length)]
    views.value=shot.id
    el('visitBuilding').href='/game#view='+shot.id
    el('siteNote').textContent=shot.note
    const source=el('siteSource')
    source.href=shot.url
    source.replaceChildren(shot.reference)
    source.insertAdjacentHTML('beforeend',icon('external',15))
    source.title='Open the real-world reference on '+new URL(shot.url).hostname+
      '. Photo dates refer to publication or upload.'
    source.setAttribute('aria-label',shot.reference+' for '+shot.title+' (opens in a new tab)')
    el('pairProblem').hidden=true
    for(const key of keys){
      const img=el(key+'Frame')
      img.alt=shot.title+' · '+(key==='before'?'original model':'current model')
      img.src=file(shot.id,key)
    }
    if(linkActive)history.replaceState(history.state,'','#buildings/'+site.id+'/'+shot.id)
  }
  function choose(index,frameID) {
    index=wrap(index,group.length)
    site=group[index]
    buildings.value=String(site.id)
    el('buildingCount').textContent=(index+1)+' / '+group.length
    for(const item of list.children)item.setAttribute('aria-pressed',String(Number(item.dataset.way)===site.id))
    if(dialog.open)list.children[index].scrollIntoView({block:'nearest'})
    el('siteName').textContent=site.name
    el('siteDetail').textContent=site.detail+' · OSM '+site.id
    el('markBuilding').innerHTML=icon('area',17)+(site.id===currentID()?'Use this view':'Comment on building')
    el('markBuilding').disabled=!!geometryError('area',site.outline)
    const solo=site.shots.length===1
    el('priorFrame').hidden=el('nextFrame').hidden=solo
    views.disabled=solo
    views.replaceChildren(...site.shots.map((s,i)=>new Option((solo?'':(i+1)+'  ·  ')+s.title.split(' · ').at(-1),s.id)))
    openFrame(Math.max(0,site.shots.findIndex(s=>s.id===(frameID??site.camera))))
  }
  function open(rows=sites,id=null,frameID=null,deep=false,heading='') {
    if(!rows.length)return
    group=rows
    linkActive=deep
    el('buildingTitle').textContent=heading?heading:group.length===sites.length?'Building comparisons':group.length===1?'Building comparison':'Buildings in this area'
    el('priorBuilding').disabled=el('nextBuilding').disabled=group.length<2
    buildings.disabled=group.length===1
    buildings.replaceChildren(...rows.map(s=>new Option(s.name,String(s.id))))
    const active=Math.max(0,group.findIndex(s=>s.id===id))
    list.replaceChildren(...rows.map((s,i)=>{
      const item=document.createElement('button')
      item.dataset.way=s.id
      // These names and labels come from the fitted-building catalog.
      const img=document.createElement('img')
      img.loading='lazy';img.alt='';img.src=file(s.camera??s.shots[0].id)
      const title=document.createElement('span'),sub=document.createElement('small')
      title.textContent=s.name;sub.textContent=s.detail
      title.append(sub);item.append(img,title)
      item.onclick=()=>choose(i)
      return item
    }))
    dialog.classList.toggle('oneSite',rows.length===1)
    split(44)
    choose(active,frameID)
    if(!dialog.open)dialog.showModal()
    dialog.scrollTop=0
    list.children[active].scrollIntoView({block:'nearest'})
    el('endComparison').focus({preventScroll:true})
  }
  function shiftSite(by){choose(group.indexOf(site)+by)}
  function shiftShot(by){openFrame(site.shots.indexOf(shot)+by)}
  el('endComparison').onclick=()=>dialog.close()
  dialog.addEventListener('close',()=>{
    if(linkActive&&location.hash.startsWith('#buildings'))history.replaceState(history.state,'',location.pathname+location.search)
    linkActive=false
    // A gallery can contain many full-size frames. Release them on close.
    list.replaceChildren()
    for(const key of keys)el(key+'Frame').removeAttribute('src')
  })
  dialog.addEventListener('keydown',e=>{
    if(e.target instanceof HTMLSelectElement||e.altKey||e.ctrlKey||e.metaKey)return
    if(e.target===slider && ['ArrowRight','ArrowLeft'].includes(e.key))return
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
      e.preventDefault()
      shiftShot(e.key==='ArrowRight'?1:-1)
    } else if(e.key==='ArrowDown'||e.key==='ArrowUp') {
      e.preventDefault()
      shiftSite(e.key==='ArrowDown'?1:-1)
    }
  })
  for(const key of keys)el(key+'Frame').onerror=()=>{if(dialog.open)el('pairProblem').hidden=false}
  el('priorBuilding').onclick=()=>shiftSite(-1)
  el('nextBuilding').onclick=()=>shiftSite(1)
  el('priorFrame').onclick=()=>shiftShot(-1)
  el('nextFrame').onclick=()=>shiftShot(1)
  buildings.onchange=()=>choose(buildings.selectedIndex)
  views.onchange=()=>openFrame(views.selectedIndex)
  slider.oninput=()=>split(Number(slider.value))
  slider.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return
    slider.setPointerCapture(e.pointerId)
    slider.focus({preventScroll:true})
    const move=event=>{
      const r=slider.getBoundingClientRect()
      split(Math.max(0,Math.min(100,Math.round((event.clientX-r.left)*100/r.width))))
    }
    e.preventDefault()
    slider.onpointermove=event=>{if(slider.hasPointerCapture(event.pointerId)){move(event);event.preventDefault()}}
    move(e)
  }
  slider.onlostpointercapture=()=>{slider.onpointermove=null}
  el('locateBuilding').onclick=()=>{dialog.close();onMap(site)}
  el('markBuilding').onclick=()=>{dialog.close();onMark(site,shot)}
  opener.hidden=false
  opener.onclick=()=>open()
  function deepLink(){
    const parts=location.hash.match(/^#buildings(?:\/(\d+)(?:\/([a-z0-9]+))?)?$/)
    if(parts)open(sites,Number(parts[1]),parts[2],true)
  }
  function bind(button,rows,id,frame) {
    if(!button)return
    button.hidden=!rows.length
    if(!rows.length)return
    const heading=rows.length===1?'Compare building':'Compare '+rows.length+' buildings'
    const key=rows[0].shots[0].id
    if(button.dataset.preview!==key || button.dataset.count!==String(rows.length)){
      button.innerHTML='<img src="'+file(key)+'" alt=""><span>'+heading+'<small>Before and current models</small></span>'+icon('right',18)
      button.dataset.preview=key
      button.dataset.count=rows.length
    }
    button.onclick=()=>open(rows,id,frame)
  }
  const matches=new WeakMap()
  function forReview(feature){
    if(!matches.has(feature)){
      const sitesHere=within(sites,coords(feature))
      matches.set(feature,sitesHere)
    }
    return matches.get(feature)
  }
  return {deepLink,open,forReview,
    showGroup:rows=>open(rows,null,null,false,'Review buildings'),
    at:(button,id)=>bind(button,byID.has(id)?[byID.get(id)]:[]),
    area:(button,points,props)=>bind(button,within(sites,points),props.sourceWayId,props.comparison)
  }
}
