import {placeLabel,decimal} from './ru.js'
import {load} from './assets.js'
import {gameplay} from './gameplay.js'
import {district} from './scene.js'
import {walker,landmarks,clamp} from './walker.js'
import {cartography} from './cartography.js'
import {icon,icons} from './icons.js'
import {soundscape} from './audio.js'

const el=id=>document.getElementById(id)
const coarse=matchMedia('(pointer:coarse)').matches
const defaults={quality:coarse?0:1,fov:coarse?74:65,sky:1,sensitivity:100,bob:true,traffic:true,people:true,showMini:true,touch:coarse}
const settings={...defaults}
const storeKey='frunze.walk.v1'
try{
 const saved=JSON.parse(localStorage.getItem(storeKey))
 if(saved)for(const k of Object.keys(defaults))if(typeof saved[k]===typeof defaults[k])settings[k]=saved[k]
}catch{}
icons()
const sleepFrame=()=>new Promise(requestAnimationFrame)
const canvas=el('view'),panel=el('panel')
const eventBus=new EventTarget()
let toastId=0
function notify(msg,ms=2050) {
 const text=el('toast');text.textContent=msg;text.classList.add('show')
 clearTimeout(toastId)
 toastId=setTimeout(()=>text.classList.remove('show'),ms)
}
function setIcon(btn,k,info){
 btn.innerHTML=icon(k);btn.title=info;btn.setAttribute('aria-label',info)
}
async function start() {
 const data=await load()
 const border=data.world.area
 const twiceArea=border.reduce((sum,[x,y],i)=>{
  const [east,north]=border[(i+1)%border.length]
  return sum+x*north-east*y
 },0)
 el('districtArea').textContent=decimal(Math.abs(twiceArea)/2e6,3)+' км²'
 el('loadingText').textContent='Настраиваем освещение'
 await sleepFrame()
 const world=district(canvas,data,settings)
 const player=walker(data,settings,eventBus),audio=soundscape(eventBus)
 const {state}=player
 let moved=false,drag=null,stickId=null,pending=false,quietAt=0
 const keys=new Set(),joy={x:0,y:0,run:false}
 const locked=()=>document.pointerLockElement===canvas
 function clean(value=false){
  document.body.classList.toggle('clean',value)
 }
 function clearInput(){
  keys.clear();joy.x=joy.y=0;joy.rise=joy.sink=false;drag=null;stickId=null
  el('stick').firstElementChild.style.transform=''
 }
 function escapeLock(){if(locked())document.exitPointerLock?.()}
 function hidePanel(){
  panel.close()
  canvas.focus({preventScroll:true})
  clearInput()
 }
 function travel(point) {
  hidePanel()
  if(player.teleport(point)){
   map.clear()
   if(point.kind==='street'){
    clearTimeout(toastId);el('toast').classList.remove('show')
   }else notify(placeLabel(point.name))
   return true
  }
  notify('Здесь нельзя встать')
  return false
 }
 const map=cartography(data,player,travel,notify)
 const game=gameplay({player,world,data,settings,events:eventBus,travel,notify,keys,joy,show})
 const heading={references:['Исходные снимки','Панорамы'],map:['Ярославль  /  '+el('districtArea').textContent,'Карта района'],settings:['Прогулка по району','Настройки'],help:['Прогулка по району','Управление'],info:['Ярославль','О карте']}
 function show(which){
   clearInput();escapeLock();clean()
   for(const name in heading)el(name+'Pane').hidden=which!==name
   ;[el('kicker').textContent,el('panelTitle').textContent]=heading[which]
   panel.classList.toggle('map',which==='map')
   panel.classList.toggle('references',which==='references')
   if(!panel.open)panel.showModal()
   panel.scrollTop=0
   if(which==='map')map.draw()
 }
 for(const btn of document.querySelectorAll('[data-action]'))btn.onclick=()=>show(btn.dataset.action)
 el('close').onclick=hidePanel
 panel.addEventListener('cancel',e=>{e.preventDefault();hidePanel()})
 panel.addEventListener('click',e=>{
  if(e.target!==panel)return
  const r=panel.getBoundingClientRect()
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)hidePanel()
 })
 el('home').onclick=()=>travel(landmarks[0])
 const shortcuts=[['Движение','W A S D'],['Осмотреться','Вести мышью'],['Захват мыши','Щелчок по сцене'],['Освободить мышь','Esc'],['Ходьба и поворот','↑ ↓ ← →'],['Взгляд вверх и вниз','Page Up / Down'],['Бег','Shift'],['Прыжок или подъём','Пробел'],['Взлёт и посадка','J'],['Подъём и спуск','E / Q'],['Ускорение в полёте','Shift'],['Карта района','M'],['Панорамы','V'],['Смена панорамы','[ / ]'],['Скрыть или показать меню','H'],['На весь экран','F'],['Вернуться к остановке','R'],['Управление','?']]
 for(const [label,key] of shortcuts){
  const row=document.createElement('div');row.className='row'
  row.innerHTML='<span>'+label+'</span><kbd>'+key+'</kbd>'
  el('shortcuts').append(row)
 }
 function sync(refresh=true){
  settings.quality=clamp(Math.round(settings.quality),0,2)
  settings.sky=clamp(Math.round(settings.sky),0,2)
  for(const key of ['quality','sky'])Array.from(el(key).children).forEach((btn,j)=>{
    btn.classList.toggle('active',settings[key]===j)
    btn.setAttribute('aria-pressed',settings[key]===j)
    btn.onclick=()=>{settings[key]=j;sync()}
  })
  for(const key of ['fov','sensitivity','bob','traffic','people','showMini','touch']){
    const input=el(key)
    const check=input.type==='checkbox'
    if(check)input.checked=settings[key];else input.value=settings[key]
    input.oninput=()=>{settings[key]=check?input.checked:+input.value;sync(false);if(key==='fov')world.resize()}
  }
  el('angle').textContent=settings.fov+'°'
  el('sval').textContent=settings.sensitivity+'%'
  el('mini').hidden=!settings.showMini
  document.body.classList.toggle('touch',settings.touch)
  if(!settings.touch)joy.run=false
  el('sprint').classList.toggle('on',joy.run)
  el('sprint').setAttribute('aria-pressed',joy.run)
  try{localStorage.setItem(storeKey,JSON.stringify(settings))}catch{}
  if(refresh)world.refresh()
 }
 sync(false)
 el('reset').onclick=()=>{Object.assign(settings,defaults);sync()}
 const sound=el('sound')
 let audible=false
 sound.onclick=async()=>{
  if(pending)return
  pending=true
  try{
   audible=await audio.set(!audible)
   setIcon(sound,audible?'volume':'mute',audible?'Отключить звук':'Включить звук')
   sound.classList.toggle('on',audible);sound.setAttribute('aria-pressed',audible)
  }catch(e){notify('Браузер не поддерживает звук');console.warn(e)}
  finally{pending=false}
 }
 const fs=()=>document.fullscreenElement||document.webkitFullscreenElement
 async function fullscreen(){
   try{
    if(fs())await (document.exitFullscreen||document.webkitExitFullscreen).call(document)
    else{
     if(!document.fullscreenEnabled&&!document.webkitFullscreenEnabled)throw Error('unsupported')
     const root=document.documentElement
     await (root.requestFullscreen||root.webkitRequestFullscreen).call(root)
    }
   }catch{notify('Включите полноэкранный режим в браузере')}
 }
 el('full').onclick=fullscreen
 for(const evt of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(evt,()=>{
   setIcon(el('full'),fs()?'exit':'full',fs()?'Выйти из полноэкранного режима (F)':'На весь экран (F)')
   world.resize()
 })
 if(!document.fullscreenEnabled&&!document.webkitFullscreenEnabled)el('full').hidden=true
 let lastWarning=0
 eventBus.addEventListener('edge',()=>{
  if(performance.now()-lastWarning>2500){notify('Граница района',1400);lastWarning=performance.now()}
 })
 function engaged(){
  if(!moved){document.body.classList.add('walking');moved=true}
  quietAt=performance.now()+8000
 }
 const jet=el('jet')
 function jetDisplay(){
  const flying=state.flight!=='off',landing=state.flight==='landing'
  el('flight').hidden=!flying
  el('flyHelp').hidden=el('liftControl').hidden=!flying
  el('walkHelp').hidden=flying
  jet.firstElementChild.innerHTML=icon(flying&&!landing?'land':'fly')
  jet.children[1].textContent=landing?'Зависнуть':flying?'Посадка':'Взлететь'
  jet.title=(landing?'Отменить посадку':flying?'Приземлиться':'Включить реактивный ранец')+' (J)'
  jet.setAttribute('aria-pressed',flying)
  jet.setAttribute('aria-label',jet.title)
  document.body.classList.toggle('airborne',flying)
 }
 const toggleJet=()=>{player.toggleJet();canvas.focus({preventScroll:true})}
 jet.onclick=toggleJet
 eventBus.addEventListener('flight',({detail})=>{
  jetDisplay()
  if(detail==='hover')notify(settings.touch?'Стрелки меняют высоту. Нажмите на бегуна для ускорения.':'Пробел — вверх  ·  Q — вниз  ·  Shift — разгон',3100)
  else if(detail==='landing')notify(settings.touch?'Снижаемся  ·  Нажмите ещё раз, чтобы зависнуть':'Снижаемся  ·  J — зависнуть',1500)
  else notify('Приземлились',950)
 })
 jetDisplay()
 for(const id of ['rise','sink']){
   const b=el(id)
   b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);joy[id]=true;engaged();e.preventDefault()}
   b.onlostpointercapture=()=>{joy[id]=false}
   b.onpointerup=b.onpointercancel=()=>{joy[id]=false}
 }
 let meterTime=0
 function gauges(t){
  if(t-meterTime<90||state.flight==='off')return
  meterTime=t
  el('height').textContent=state.agl<10?decimal(state.agl,1):Math.round(state.agl)
  el('speed').textContent=Math.round(3.6*Math.hypot(state.speed,state.dz))
  el('flightMode').textContent=state.flight==='landing'?'Посадка':state.boost?'Разгон':'Ранец'
 }
 const motion=['KeyE','KeyQ','KeyC','KeyA','KeyD','KeyW','KeyS','ShiftLeft','ShiftRight','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','PageUp','PageDown']
 window.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return
  const code=e.code
  if(!e.repeat&&(code==='KeyM'||code==='Slash'||code==='KeyV')){
   const name=code==='KeyM'?'map':code==='KeyV'?'references':'help'
   if(panel.open&&!el(name+'Pane').hidden)hidePanel()
   else show(name)
   e.preventDefault();return
  }
  if(panel.open)return
  if(!e.repeat&&game.key(code)){if(code==='Escape'){clearInput();clean();escapeLock()}e.preventDefault();return}
  if(code==='Space'){
   e.preventDefault();keys.add(code)
   if(!e.repeat){player.jump();engaged()}
   return
  }
  if(motion.includes(code)){e.preventDefault();keys.add(code);if(!code.startsWith('Shift'))engaged();return}
  if(e.repeat)return
  if(code==='KeyH')clean(!document.body.classList.contains('clean'))
  if(code==='KeyF')fullscreen()
  if(code==='KeyR')travel(landmarks[0])
  if(code==='Escape'){clearInput();clean();escapeLock()}
  if(code==='KeyJ')toggleJet()
 })
 window.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',clearInput)
 document.addEventListener('visibilitychange',clearInput)
 function rotate(x,y,touch=false) {
  const k=(touch?.00495:.00265)*settings.sensitivity/100
  player.look(x*k,y*k)
  if(Math.abs(x)+Math.abs(y)>1)engaged()
 }
 canvas.addEventListener('pointerdown',e=>{
  if(locked()||drag||e.button!==0)return
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,d:0}
  canvas.setPointerCapture(e.pointerId)
 })
 canvas.addEventListener('pointermove',e=>{
   if(!drag||drag.id!==e.pointerId||locked())return
   let dx=e.clientX-drag.x,dy=e.clientY-drag.y
   drag.d+=Math.abs(dx)+Math.abs(dy);drag.x=e.clientX;drag.y=e.clientY
   rotate(dx,dy,e.pointerType==='touch')
 })
 canvas.addEventListener('pointerup',e=>{
  if(!drag||e.pointerId!==drag.id)return
  const request=drag.d<5&&e.pointerType==='mouse'&&!locked()
  drag=null
  if(request){
   if(canvas.requestPointerLock){
    try{canvas.requestPointerLock()?.catch(()=>notify('Для осмотра ведите мышью с зажатой кнопкой'))}catch{notify('Для осмотра ведите мышью с зажатой кнопкой')}
   }else notify('Для осмотра ведите мышью с зажатой кнопкой')
  }
 })
 canvas.addEventListener('pointercancel',()=>drag=null)
 canvas.addEventListener('contextmenu',e=>e.preventDefault())
 document.addEventListener('pointerlockchange',()=>{
  clearInput();if(locked()){engaged();notify('Esc — освободить мышь',1600)}
 })
 document.addEventListener('mousemove',e=>{if(locked()&&!panel.open)rotate(e.movementX,e.movementY)})
 const stick=el('stick')
 const steer=e=>{
  if(e.pointerId!==stickId)return
  const r=stick.getBoundingClientRect(),x=(e.clientX-r.x-r.width/2)/(r.width*.34),y=(e.clientY-r.y-r.height/2)/(r.height*.34)
  const k=Math.max(1,Math.hypot(x,y))
  joy.x=x/k;joy.y=-y/k
  stick.firstElementChild.style.transform='translate('+joy.x*r.width*.31+'px,'+-joy.y*r.height*.31+'px)'
  engaged()
 }
 stick.onpointerdown=e=>{stickId=e.pointerId;stick.setPointerCapture(stickId);steer(e)}
 stick.onpointermove=steer
 stick.onlostpointercapture=()=>{stickId=null;joy.x=joy.y=0;stick.firstElementChild.style.transform=''}
 el('sprint').onclick=()=>{joy.run=!joy.run;el('sprint').classList.toggle('on',joy.run);el('sprint').setAttribute('aria-pressed',joy.run)}
 window.addEventListener('resize',()=>{world.resize();if(panel.open)map.draw()})
 // Position links use #east,north,bearing,pitch[,height-above-grade] in metres.
 const a=location.hash.slice(1).split(',').map(Number)
 if(![4,5].includes(a.length)||!a.every(Number.isFinite)||!player.teleport({x:a[0],y:a[1],heading:a[2],pitch:clamp(a[3],-80,80),agl:a[4]}))player.teleport(landmarks[0])
 let last=0,frames=0,slow=0,scale=1,previous=settings.quality
 const perf=new URLSearchParams(location.search).has('stats')?document.createElement('output'):null
 let windowStart=0,rendered=0
 if(perf){
  perf.id='stats'
  document.body.append(perf)
 }
 function tick(t) {
  const elapsed=(t-last)/1000
  const dt=last&&elapsed<.4?Math.min(.09,elapsed):0
  last=t
  if(!panel.open){
    player.update(dt,keys,joy)
    game.update(dt)
    if(quietAt&&quietAt<t&&!locked()){moved=false;document.body.classList.remove('walking');quietAt=0}
    map.update(t);gauges(t)
  }
  audio.update(state,panel.open)
  world.draw(state,dt,panel.open)
  if(perf){
    const d=t-windowStart;rendered++
    if(d>=1000){
     const {calls,triangles}=world.renderer.info.render
     perf.textContent=Math.round(rendered*1000/d)+' кадр/с · '+Math.round(triangles/1000)+' тыс. треугольников · '+calls+' вызовов · '+canvas.width+'×'+canvas.height
     rendered=0;windowStart=t
    }
  }
  if(previous!==settings.quality){
   previous=settings.quality;slow=0;scale=1;world.setScale(scale)
  }
  if(!panel.open&&state.speed>.4&&dt>0&&frames>34){
   slow=clamp(slow+(dt>.044?1:-.45),0,52)
   if(slow>48&&scale>.76){slow=0;scale-=.14;world.setScale(scale)}
  }
  if(++frames===2){
    el('loading').style.opacity=0
    setTimeout(()=>el('loading').hidden=true,380)
  }
  requestAnimationFrame(tick)
 }
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();notify('Графика недоступна. Восстанавливаем сцену…',5000)})
 canvas.addEventListener('webglcontextrestored',()=>world.refresh())
 requestAnimationFrame(tick)
}
start().catch(err=>{
 console.error(err)
 document.querySelector('.progress').hidden=true
 el('loadingText').textContent='Не удалось открыть сцену. Обновите браузер и включите аппаратное ускорение WebGL 2. '+err.message
})
