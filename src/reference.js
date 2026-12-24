// Geographic viewpoints and their visual sources. The game builds the geometry
// locally. An external site is opened only if the player selects its link.
import {placeLabel} from './ru.js'
import {icon} from './icons.js'
const el=id=>document.getElementById(id)
export function referenceViews({origin,scale}){
 function pano(name,detail,lon,lat,heading,pitch,year=2025,view,provider='Yandex'){
   const point=lon+','+lat
   const url=provider==='Google'?
    'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint='+lat+','+lon+'&heading='+heading+'&pitch='+pitch+'&fov=90':
    'https://yandex.ru/maps/16/yaroslavl/?'+new URLSearchParams({
      ll:point,'panorama[direction]':heading+','+pitch,'panorama[full]':'true','panorama[point]':point,
      'panorama[span]':view?.length>=4?'28.829135,23.701239':'98.072,60',z:17})
   const [x,y,h=heading,p=pitch,agl=0]=view||[(lon-origin[1])*scale[0],(lat-origin[0])*scale[1]]
   return {name,detail,url,year,x,y,heading:h,pitch:p,agl,provider,kind:'street'}
 }
 return [
  pano('Frunze 45','Raised entrance and pharmacy',39.91245,57.580425,76,12),
  pano('Frunze 47','Red loggias and pale brick',39.912992,57.579963,42,17),
  pano('Frunze 49','Offset apartment wings',39.9140154,57.5790605,56,7,2019,undefined,'Google'),
  pano('Frunze 51','Six panel sections by the stop',39.91555,57.577813,64.4,10),
  pano('Frunze 53','Ten and twelve storeys',39.916921,57.576658,67.88,16.99),
  pano('Tyre workshop','Blue roof on Frunze 51 к4',39.914610,57.577871,280,1),
  pano('PizzaFabrika','Wood cladding at 56В',39.914914,57.577418,261.92,11,2024),
  pano('Dental clinic','Glazed entrance at 56Г',39.915556,57.577057,233.245,7.47),
  pano('Lenta','Raised sign at 56Д',39.914480,57.576452,235,4),
  pano('Leskova Street','Unfinished seven-storey block',39.909669,57.579726,145,12),
  pano('Ilyinskaya 30','Twin roof crowns · closer view',39.921219,57.576137,311,5,2025,[359,-108,321,18]),
  pano('Frunze 51 к3','Brick medallion · in flight',39.921219,57.576137,331,4,2025,[417,-62,329,1,24]),
  // Road cameras sit a few metres beyond the walkable edge. Recreate the
  // sight lines on the near verge and keep the links at their real positions.
  pano('ShinKo','Barred window and red fascia',39.920859,57.575916,319.89,7.66,2025,[467.5,-228.1]),
  pano('Workshop bay','Tyre stacks and side entrance',39.920516,57.575697,5,2,2025,[447,-251]),
  pano('Yaroslavskaya 33','Corner loggias and gable',39.921219,57.576137,183,14.68,2025,[489,-204.5]),
  pano('Baltiyskaya 2/31','Two-storey corner house',39.921219,57.576137,109.96,5.1,2025,[489,-204.5])
 ]
}
export function streetViews({player,data,travel,events}){
 const views=referenceViews(data.world),strip=el('comparison')
 let current=-1
 function close(){current=-1;strip.hidden=true}
 function view(i){
   const index=(i+views.length)%views.length,p=views[index]
   if(!travel(p))return
   current=index
   el('refName').textContent=placeLabel(p.name)
   el('refIndex').textContent=(index+1)+' / '+views.length
   const source=el('refLink')
   source.href=p.url
   source.innerHTML=placeLabel(p.provider)+' '+p.year+icon('external')
   source.setAttribute('aria-label','Открыть панораму «'+placeLabel(p.name)+'» в новой вкладке ('+placeLabel(p.provider)+')')
   strip.hidden=false
 }
 for(const [i,p] of views.entries()){
   const row=document.createElement('div'),button=document.createElement('button'),source=document.createElement('a')
   row.className='viewRow'
   button.innerHTML='<b>'+String(i+1).padStart(2,'0')+'</b><span>'+placeLabel(p.name)+'<small>'+placeLabel(p.detail)+'</small></span>'+icon('next')
   button.onclick=()=>view(i)
   button.title='Перейти к зданию «'+placeLabel(p.name)+'»'
   source.href=p.url;source.rel='noopener noreferrer';source.target='_blank'
   source.setAttribute('aria-label',placeLabel(p.name)+' · '+placeLabel(p.provider)+' · '+p.year+' (в новой вкладке)')
   source.innerHTML=p.year+icon('external')
   row.append(button,source)
   el('viewList').append(row)
 }
 el('refBack').onclick=()=>view(current-1)
 el('refNext').onclick=()=>view(current+1)
 el('refExit').onclick=()=>{close();el('view').focus({preventScroll:true})}
 events.addEventListener('travel',close)
 return {
   update(){
    if(current<0)return
    const v=views[current],s=player.state
    if(Math.hypot(v.x-s.x,v.y-s.y)>9||Math.abs(v.agl-s.agl)>9)close()
   },
   key(code){
    if(current<0)return false
    if(code==='BracketRight')view(current+1)
    else if(code==='BracketLeft')view(current-1)
    else if(code==='Escape')close()
    else return false
    return true
   }
 }
}
