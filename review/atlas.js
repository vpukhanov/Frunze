import {xy,lonLat,inside,center,bounds,altitude,boundary,useSurvey,signedArea,distance} from './geo.js'

// Keep the original survey identifier in sourceProp when saving a pin.
const objectNames={
  'Co-op gate':'Ворота ГСК',
  'Timber pole':'Деревянный столб',
  'Crossing':'Переход',
  'Signal':'Светофор',
  'Mast':'Мачта',
  'Parking':'Парковка',
  'Rail':'Ограждение',
  'Fence':'Забор',
  'Park fence':'Ограда парка',
  'Cross rail':'Ограждение у перехода',
  'Hoard':'Щит',
  'Blue works fence':'Синяя ограда стройки',
  'Twin light':'Двойной фонарь',
  'Lamp':'Фонарь',
  'Dunayka footbridge':'Пешеходный мост через Дунайку',
  'River culvert':'Водопропускная труба',
  'Dyadkovo stop':'Остановка «Дядьково»',
  'Stop sign':'Знак остановки',
  'Bin':'Урна',
  'Leskova stop':'Остановка «Улица Лескова»',
  'Bench':'Скамейка',
  'Climbing frame':'Детская горка',
  'Swings':'Качели',
  'Trolley return':'Навес для тележек',
  'Dumpster':'Контейнер',
  'Parasol':'Зонт',
  'Cypress':'Кипарис',
  'Lot light':'Фонарь парковки',
  'Flag':'Флаг',
  'Manhole':'Люк',
  'Drain':'Ливнёвка',
  'Bondarny gate':'Ворота в Бондарном переулке',
  'Washer kiosk':'Автомат омывателя',
  'Permit panel':'Информационный щит',
  'Yard railing':'Дворовое ограждение',
  'Lane sheet':'Листовое ограждение',
  'Line post':'Опора линии',
  'Nursery rail':'Ограда детского сада',
  'Blue entrance gate':'Синие ворота',
  'Screened bin':'Огороженные контейнеры',
  'Works store':'Склад стройматериалов',
  'Stacked shutters':'Штабель щитов',
  'Stacked slabs':'Стопка плит',
  'Bent grass':'Трава',
  'Rosebay':'Иван-чай',
  'Dyadkovo LED':'Табло «Дядьково»',
  'Leskova LED':'Табло «Улица Лескова»',
  'Bus':'Автобус',
  'Wagon':'Универсал',
  'Saloon':'Седан',
  'Crossover':'Кроссовер',
  'Courier':'Фургон',
  'Compact':'Компакт',
  'City':'Малолитражка',
  'SUV':'Внедорожник',
  'Estate':'Универсал',
  'Liftback':'Лифтбек',
  'Distant car':'Автомобиль',
  'Distant wagon':'Универсал'
}
export function objectLabel(name) {
  if(name.startsWith('Garage'))return 'Гараж '+name.slice(6).replace('_','-')
  if(name.startsWith('Billboard'))return 'Рекламный щит '+name.slice(9)
  if(name.startsWith('Dunayka plants'))return 'Растительность у Дунайки '+name.split(' ').at(-1)
  return objectNames[name] || name
}

// Street references follow src/reference.js. The links are only opened on request.
const panoramas = [
  [99779099,39.91245,57.580425,76,12], [94511643,39.912992,57.579963,42,17],
  [95867670,39.9140154,57.5790605,56,7,2019], [94511646,39.91555,57.577813,64.4,10],
  [95867660,39.916921,57.576658,67.88,16.99], [118481774,39.914610,57.577871,280,1],
  [894952980,39.914914,57.577418,261.92,11,2024], [1495438872,39.915556,57.577057,233.245,7.47],
  [481261831,39.914480,57.576452,235,4], [920041902,39.909669,57.579726,145,12],
  [94511642,39.921219,57.576137,311,5,2025,true], [95867668,39.921219,57.576137,331,4,2025,true],
  [95867607,39.920859,57.575916,319.89,7.66], [601207668,39.921219,57.576137,183,14.68],
  [88435896,39.921219,57.576137,109.96,5.1], [88435976,39.921584,57.576349,111.03,7.8],
  [88435908,39.921584,57.576349,52.61,4.71]
]
export function panorama(id) {
  const item=panoramas.find(p=>p[0]===id)
  if(!item) return
  const [,x,y,h,p,year=2025,close]=item
  const google=year===2019
  const url=google?'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint='+y+','+x+'&heading='+h+'&pitch='+p+'&fov=90':
    'https://yandex.ru/maps/16/yaroslavl/?'+new URLSearchParams({
      ll:[x,y],'panorama[direction]':[h,p],'panorama[full]':true,'panorama[point]':[x,y],
      'panorama[span]':close?'28.829135,23.701239':'98.072,60',z:17
    })
  return {url,provider:google?'Google':'Яндекс',year}
}

const latin='a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya'.split(' ')
const letters=Object.fromEntries(Array.from('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',(ch,i)=>[ch,latin[i]]))
export function normal(text) {
  return text.toLowerCase().replace(/ьи/g,'yi').replace(/ья/g,'ya')
    .replace(/[а-яё]/g,l=>letters[l]).replace(/['’_]/g,'').replace(/[^a-z0-9]+/g,' ')
    .replace(/\b(avenue|ave)\b/g,'prospekt').replace(/\b(street|st)\b/g,'ulitsa')
    .replace(/\blane\b/g,'pereulok').replace(/\s+/g,' ').trim()
}
export function places(atlas,query) {
  const q=normal(query)
  if(!q) return []
  const id=q.match(/^(?:osm |way |model )?(\d{5,})$/)
  if(id) return atlas.entries.filter(p=>String(p.id)===id[1])
  const words=q.split(' ')
  return atlas.entries.filter(p=>words.every(w=>/^\d/.test(w)?p.match.split(' ').some(s=>s.startsWith(w)):p.match.includes(w)))
    .map(p=>({p,rank:(p.match.includes(q)?3:0)+(p.number===q?3:0)+(p.model?1:0)+(p.inArea?2:0)+(p.number && words.includes(p.number)?5:0)}))
    .sort((a,b)=>b.rank-a.rank || a.p.title.localeCompare(b.p.title,'ru',{numeric:true}))
    .slice(0,9).map(x=>x.p)
}
export function makeAtlas(osm,world) {
  useSurvey(world)
  const nodes=new Map(), ways=[], buildings=[], entries=[], points=[], streets=new Map()
  const models=new Map(world.buildings.map(b=>[b.id,b]))
  for(const n of osm.elements) if(n.type==='node') {
    const pos=xy([n.lon,n.lat])
    nodes.set(n.id,pos)
    const t=n.tags
    if(t && (t.name && (t.amenity||t.shop||t.highway==='bus_stop'||t.leisure)||t.natural==='tree'||t.highway==='crossing')) {
      const item={id:n.id,pos,t,title:t.name,kind:'node'}
      points.push(item)
      if(t.name) entries.push(item)
    }
  }
  for(const w of osm.elements) if(w.type==='way' && (w.tags || models.has(w.id))) {
    const model=models.get(w.id), t=w.tags||{}
    // Some multipolygon members in this extract have no tags, and two
    // are only partial paths. Use the assembled project ring in that case.
    const assembled=model && w.nodes[0]!==w.nodes.at(-1)
    const path=assembled?model.outline.slice():w.nodes.map(n=>nodes.get(n)).filter(Boolean)
    if(path.length<2) continue
    const closed=assembled || w.nodes[0]===w.nodes.at(-1) && path.length>=4
    if(closed && !assembled) path.pop()
    const way={id:w.id,t,path,closed,box:bounds(path),kind:'way'}
    ways.push(way)
    if((t.building && t.building!=='no' || model) && closed) {
      const number=model?.address || t['addr:housenumber'] || ''
      const street=model?.street || t['addr:street'] || ''
      const address=[street,number].filter(Boolean).join(', ')
      const name=model?.name || t.name
      const title=address || name || 'Здание '+w.id
      Object.assign(way,{building:true,number,street,name,title,model,pos:center(path,model?.holes),size:Math.abs(signedArea(path))})
      buildings.push(way)
      entries.push(way)
    } else if(t.name && t.highway) {
      const paths=streets.get(t.name) || []
      streets.set(t.name,paths.concat(path))
    } else if(t.name && closed && (t.amenity || t.landuse || t.leisure || t.shop)) {
      Object.assign(way,{pos:center(path),title:t.name})
      entries.push(way)
    }
  }
  for(const [title,path] of streets) {
    const pos=path.reduce((x,y)=>distance(x,[0,0])<distance(y,[0,0])?x:y)
    entries.push({title,pos,kind:'street'})
  }
  for(const place of entries) {
    const {title,name,number,t}=place
    place.inArea=inside(lonLat(place.pos),boundary)
    const aliases={'Лента':'Lenta','ПиццаФабрика':'PizzaFabrika','Шиномонтаж':'Tyre workshop','Школа № 21':'School 21','ГСК Судостроитель':'Sudostroitel garages'}
    place.match=normal([title,name,aliases[name||title],t?.['name:en'],number?.replace(/ /g,''),number?.replace(' к','/'),number?.replace('В','B')].filter(Boolean).join(' '))
  }
  buildings.sort((a,b)=>a.size-b.size)
  const props=[]
  for(const [name,objects] of Object.entries(world.props)) {
    for(const [index,[x,y]] of objects.entries()) props.push({pos:[x,y],name,index})
  }
  const {minlon,minlat,maxlon,maxlat}=osm.bounds
  const extent=[...xy([minlon,minlat]),...xy([maxlon,maxlat])]
  function at(position) {
    const [x,y]=position
    return buildings.find(({box:[a,b,c,d],path,model})=>x>=a && x<=c && y>=b && y<=d &&
      inside(position,path) && !model?.holes.some(hole=>inside(position,hole)))
  }
  function nearest(pos,radius) {
    let best
    for(const prop of props) {
      const d=distance(pos,prop.pos)
      if(d<radius){radius=d;best=prop}
    }
    return best
  }
  function info(point) {
    const pos=xy(point), b=at(pos)
    return {pos,b,alt:world.relief?altitude(world.relief,pos):null,mapped:inside(point,boundary)}
  }
  return {buildings,points,entries,ways,world,props,extent,at,nearest,info}
}
