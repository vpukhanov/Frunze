import {placeLabel,decimal} from './ru.js'
import {landmarks,rad,degrees,clamp} from './walker.js'
import {icon} from './icons.js'
import {placeIndex} from './places.js'
import {pathfinder,itinerary,rimPoint} from './navigation.js'
import {relief} from './relief.js'
const el=id=>document.getElementById(id)
const gold='#ffbe52'
function line(c,p,close=false){
 c.beginPath()
 for(const [x,y] of p)c.lineTo(x,-y)
 if(close)c.closePath()
}
function circle(c,x,y,r,color){
 c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()
}
function mapImage(w) {
 const canvas=document.createElement('canvas');canvas.width=canvas.height=3200
 const c=canvas.getContext('2d')
 c.fillStyle='#273335';c.fillRect(0,0,3200,3200)
 c.translate(1600,1600);c.scale(2.6,2.6)
 for(const [area] of w.forest){line(c,area,true);c.fillStyle='#324941';c.fill()}
 for(const [area] of w.water){line(c,area,true);c.fillStyle='#3e6879';c.fill()}
 for(const [x,y,h] of w.trees)circle(c,x,-y,h*.32,'#66845f46')
 for(const [area] of w.parking){line(c,area,true);c.fillStyle='#404a4e';c.fill()}
 c.lineCap='round';c.lineJoin='round'
 for(let j=0;j<2;j++){
  for(const [width,p] of w.roads){
   line(c,p)
   c.strokeStyle=!j?'#162426':width>=10?'#bfc5bf':width>5?'#97a29f':width>3?'#687575':'#495857'
   c.lineWidth=width+(j?0:1.55);c.stroke()
  }
 }
 for(const [q] of w.garagePlots){line(c,q,true);c.fillStyle='#796e62';c.fill()}
 for(const b of w.buildings){
  line(c,b.outline,true);c.fillStyle='#879291';c.fill()
  c.strokeStyle='#b8beb8';c.lineWidth=.74;c.stroke()
 }
 c.beginPath();c.rect(-640,-640,1280,1280)
 w.area.forEach(([x,y],j)=>j?c.lineTo(x,-y):c.moveTo(x,-y))
 c.closePath();c.fillStyle='#0c151a9b';c.fill('evenodd')
 line(c,w.area,true);c.lineWidth=2.1;c.strokeStyle='#ffc469';c.setLineDash([8,5]);c.stroke()
 return canvas
}
function arrow(c,x,y,yaw,r){
 c.save();c.translate(x,y);c.rotate(yaw)
 const g=c.createRadialGradient(0,0,1,0,0,r*4)
 g.addColorStop(0,'rgba(255,200,87,.56)');g.addColorStop(1,'rgba(255,200,87,0)')
 c.fillStyle=g;c.beginPath();c.moveTo(0,0);c.arc(0,0,r*4,-2.18,-.96);c.fill()
 c.lineJoin='round';c.strokeStyle='#262326';c.lineWidth=r*.19
 c.shadowBlur=r*.5;c.shadowColor='#050e18'
 c.beginPath();c.moveTo(0,-r);c.lineTo(r*.67,r*.75);c.lineTo(0,r*.45);c.lineTo(-r*.67,r*.75);c.closePath()
 c.fillStyle=gold;c.stroke();c.fill()
 c.restore()
}
export function cartography(data,walker,travel,notify){
 const {world,navigation,ground}=data
 const elevation=(x,y)=>ground(x,y)+world.relief.datum
 const finder=pathfinder(navigation,walker.collision),guide=itinerary(finder),places=placeIndex(world)
 let route=null,navigate=false,contours=false,reliefMap=null
 const img=mapImage(world)
 const mini=el('radar').getContext('2d'),bar=el('compass').getContext('2d'),big=el('district').getContext('2d')
 const s=walker.state;let target=null,mapScale=1,mx=0,my=0,prevTime=-1,old=-100
 function radar(){
  const c=mini, r=194
  c.clearRect(0,0,r*2,r*2)
  c.save();c.translate(r,r)
  circle(c,0,0,194,'rgba(15,22,23,.80)')
  circle(c,0,0,185,'#192222')
  c.save();c.beginPath();c.arc(0,0,182,0,Math.PI*2);c.clip()
  c.rotate(-s.yaw)
  const a=1.68/(1+Math.min(s.agl,155)*.012)
  c.drawImage(img,-1600*a/2.6-s.x*a,-1600*a/2.6+s.y*a,3200*a/2.6,3200*a/2.6)
  for(const p of landmarks) {
   const x=(p.x-s.x)*a,y=(s.y-p.y)*a
   if(Math.hypot(x,y)<32)continue
   circle(c,x,y,9,'#1c2324');circle(c,x,y,5.6,'#ffda98')
  }
  if(target){
   const marker=rimPoint(route,149/a)
   const dx=(marker.x-s.x)*a,dy=(s.y-marker.y)*a
   trace(c,a,5,s.x,s.y)
   circle(c,dx,dy,13,'#192428');circle(c,dx,dy,8,gold)
  }
  c.restore()
  const g=c.createRadialGradient(0,0,127,0,0,185);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.48)')
  circle(c,0,0,184,g)
  c.strokeStyle='#ffffff92';c.lineWidth=2.6;c.stroke()
  for(let j=0;j<36;j++){
   const v=rad(j*10)-s.yaw
   c.beginPath();c.moveTo(Math.sin(v)*181,-Math.cos(v)*181);c.lineTo(Math.sin(v)*(j%9?176:170),-Math.cos(v)*(j%9?176:170))
   c.strokeStyle=j%9?'#ffffff78':'white';c.lineWidth=j%9?1.8:3;c.stroke()
  }
  const nx=-Math.sin(s.yaw)*151,ny=-Math.cos(s.yaw)*151
  circle(c,nx,ny,21,'#111b20d9')
  c.textAlign='center';c.textBaseline='middle';c.font='800 26px Manrope';c.fillStyle='#fff';c.fillText('С',nx,ny)
  arrow(c,0,0,0,29)
  c.restore()
 }
 function compass() {
  const c=bar,w=c.canvas.clientWidth,h=58
  if(c.canvas.width!==w*2){c.canvas.width=w*2;c.canvas.height=116}
  c.setTransform(2,0,0,2,0,0)
  c.clearRect(0,0,w,h)
  const angle=degrees(s.yaw),names=['С','СВ','В','ЮВ','Ю','ЮЗ','З','СЗ']
  c.textAlign='center';c.textBaseline='middle'
  for(let t=Math.floor(angle/5)*5-60;t<=angle+60;t+=5){
    let x=w*.5+(t-angle)*w/117
    c.globalAlpha=Math.max(0,Math.min(1,(w*.5-Math.abs(w*.5-x))/(w*.24)))
    const major=t%45===0,mid=t%15===0
    c.fillStyle=major?'#fff':'#ffffffc9'
    if(major){c.font=(t%90===0?'800 13px':'700 11px')+' Manrope';c.fillText(names[(t/45+8)%8],x,11)}
    c.fillRect(x,major?22:mid?25:29,major?2:1,major?13:mid?10:6)
  }
  c.globalAlpha=1
 }
 function position() {
  const a=world.origin[0]+s.y/world.scale[1],o=world.origin[1]+s.x/world.scale[0]
  el('coords').textContent=decimal(a,5)+'° с. ш.  '+decimal(o,5)+'° в. д.'
  el('grade').textContent=Math.round(elevation(s.x,s.y))+' м'
  el('street').textContent=placeLabel(places.street(s.x,s.y))
 }
 function update(t){
  if(t-prevTime<50&&Math.abs(old-s.yaw)<.02)return
  prevTime=t;old=s.yaw
  if(target){
    route=guide.follow(s,target)
    const p=route.next,d=Math.atan2(p.x-s.x,p.y-s.y)-s.yaw
    if(route.length<3.6&&s.agl<2.5){clear();notify('Вы у цели')}
    else el('goal').textContent=['↑','↗','→','↘','↓','↙','←','↖'][Math.round(degrees(d)/45)%8]+'  '+Math.round(route.length)+' м'+(route.mode==='Fly to pin'?' · Нужен ранец':'')
  }
  if(!document.body.classList.contains('clean')){radar();compass();position()}
 }
 function trace(ctx,scale,width,dx=0,dy=0){
  if(!route)return
  ctx.save();ctx.beginPath();ctx.lineCap='round';ctx.lineJoin='round'
  for(const p of route.points)ctx.lineTo((p.x-dx)*scale,(dy-p.y)*scale)
  if(route.mode!=='Walk')ctx.setLineDash([width*2,width*2])
  ctx.strokeStyle='#352712c9';ctx.lineWidth=width*1.88;ctx.stroke()
  ctx.strokeStyle=gold;ctx.lineWidth=width;ctx.stroke()
  ctx.restore()
 }
 function draw(){
  const c=big, w=c.canvas.clientWidth,h=c.canvas.clientHeight
  if(!w||!h)return
  c.canvas.width=w*2;c.canvas.height=h*2
  c.setTransform(2,0,0,2,0,0)
  mapScale=Math.min(w,h)/1120;mx=w/2;my=h/2
  c.fillStyle='#172225';c.fillRect(0,0,w,h)
  c.save();c.translate(mx,my)
  const size=3200*mapScale/2.6
  c.drawImage(img,-size/2,-size/2,size,size)
  if(contours)reliefMap(c,mapScale,[s,...landmarks,...(target?[target]:[])])
  if(target)trace(c,mapScale,2.4)
  c.fillStyle='#faf9eb';c.textAlign='center';c.textBaseline='middle'
  if(w>335&&!contours)for(const [x,y,text,a] of [[60,98,'ПР-Т ФРУНЗЕ',57],[-233,180,'УЛ. ЛЕСКОВА',-32],[314,102,'ИЛЬИНСКАЯ УЛ.',7],[-301,-193,'ДЯДЬКОВСКАЯ УЛ.',-57]]){
    c.save();c.translate(x*mapScale,-y*mapScale);c.rotate(rad(a))
    c.font='bold '+(w>445?10:8)+'px Manrope';c.strokeStyle='#233033c9';c.lineWidth=3
    c.strokeText(text,0,0);c.fillText(text,0,0)
    c.restore()
  }
  for(const [i,p] of landmarks.entries()){
   const u=p.x*mapScale,v=-p.y*mapScale
   if(Math.hypot(p.x-s.x,p.y-s.y)*mapScale<15)continue
   circle(c,u,v,11.5,'#122022');circle(c,u,v,9.4,gold)
   c.fillStyle='#141f23';c.font='800 11px Manrope';c.fillText(String(i+1),u,v)
  }
  if(target){
   const x=target.x*mapScale,y=-target.y*mapScale
   if(target.id!==undefined){
    c.beginPath();c.arc(x,y,13,0,Math.PI*2);c.strokeStyle='white';c.lineWidth=2;c.stroke()
   }else{
    circle(c,x,y,8,'#fff');circle(c,x,y,6,gold)
   }
  }
  arrow(c,s.x*mapScale,-s.y*mapScale,s.yaw,13)
  c.restore()
  el('routeText').textContent=target?placeLabel(route.mode)+' · '+Math.round(route.length)+' м  /  '+Math.round(elevation(target.x,target.y))+' м над ур. моря':'Укажите цель внутри границы района.'
  el('clear').hidden=!target
  el('goal').hidden=!target
  document.querySelector('.scale').style.width=mapScale*100+'px'
  for(const [i,btn] of [...el('places').children].entries())btn.classList.toggle('active',target?.id===i)
 }
 function clear(){target=null;route=null;el('goal').hidden=true;draw()}
 el('clear').onclick=clear
 function locate(e){return {x:(e.offsetX-mx)/mapScale,y:(my-e.offsetY)/mapScale}}
 function setPin(p,id){
   const point=finder.pin(p)
   if(!point){el('routeText').textContent='Выберите место ближе к дорожке.';return}
   target={...point,id}
   route=guide.follow(s,target)
   draw()
 }
 function choose(i){
   if(navigate)setPin(landmarks[i],i)
   else travel(landmarks[i])
 }
 const modeSwitch=el('mapAction').children
 for(const [i,btn] of [...modeSwitch].entries())btn.onclick=()=>{
   navigate=i===1
   for(const b of modeSwitch){b.classList.toggle('active',b===btn);b.setAttribute('aria-pressed',b===btn)}
 }
 const canvas=el('district'),description=el('lookUp'),toggle=el('terrainToggle')
 toggle.onclick=()=>{
   contours=!contours
   toggle.setAttribute('aria-pressed',contours)
   toggle.setAttribute('aria-label',(contours?'Hide':'Show')+' two-metre elevation contours')
   if(contours&&!reliefMap)reliefMap=relief(world)
   description.hidden=true
   draw()
 }
 canvas.onclick=e=>{
  const {x,y}=locate(e)
  const spot=landmarks.findIndex(k=>Math.hypot(k.x-x,k.y-y)*mapScale<12)
  if(spot>=0){choose(spot);return}
  if(!walker.collision.inside(x,y)){el('routeText').textContent='Выберите место внутри золотой границы.';return}
  setPin({x,y})
 }
 canvas.onpointermove=e=>{
   const {x,y}=locate(e),b=places.at(x,y)
   const spot=landmarks.find(k=>Math.hypot(k.x-x,k.y-y)*mapScale<12)
   if(!walker.collision.inside(x,y)){description.hidden=true;return}
   canvas.style.cursor=spot?'pointer':'crosshair'
   description.hidden=!spot&&!b?.name&&!contours
   if(!description.hidden)description.textContent=placeLabel(spot?.name||b?.name||places.street(x,y))+' · '+decimal(elevation(x,y),1)+' м над ур. моря'
 }
 canvas.onpointerleave=()=>{description.hidden=true}
 for(const [i,p] of landmarks.entries()){
  const btn=document.createElement('button')
  btn.className='place'
  btn.innerHTML='<b>'+icon(p.icon)+'</b><span>'+(i+1)+' · '+placeLabel(p.name)+'<small>'+placeLabel(p.label)+'</small></span>'+icon('next')
  btn.onclick=()=>choose(i)
  el('places').append(btn)
 }
 return {update,draw,clear}
}
