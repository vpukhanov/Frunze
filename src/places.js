// Place names are separate from the movement code. Use the nearest named
// street, the co-operative boundary and verified destination approaches.
import {landmarks,clamp,inside} from './walker.js'
const names={
 'улица Лескова':'Leskova Street','проспект Фрунзе':'Frunze Avenue',
 'Ильинская улица':'Ilyinskaya Street','Лебедевская улица':'Lebedevskaya Street',
 'улица Лебедевского':'Lebedevskaya Street','Ильинский переулок':'Ilyinsky Lane',
 '2-й Бондарный переулок':'2nd Bondarny Lane','Дядьковская улица':'Dyadkovskaya Street',
 'Ярославская улица':'Yaroslavskaya Street','Морозовская улица':'Morozovskaya Street',
 'улица Жуковского':'Zhukovskogo Street','Балтийская улица':'Baltiyskaya Street','Дружная улица':'Druzhnaya Street'
}
function address(b) {
 if(b.id===920041902)return 'Leskova Street'
 if(b.name)return ({'Школа № 21':'School No. 21','ПиццаФабрика':'PizzaFabrika','Лента':'Lenta','Шиномонтаж':'Tyre workshop','Шинко':'ShinKo'})[b.name]||b.name
 if(!b.address||!b.street)return ''
 const street=names[b.street]||b.street
 const number=b.address.replace(' к',' / ')
 return street.replace(/ (Street|Avenue)$/,'')+' '+number
}
export function placeIndex(world) {
 const edges=[]
 for(const [w,pts,name] of world.roads)if(name){
  for(let i=1;i<pts.length;i++)edges.push([...pts[i-1],pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1],names[name]||name])
 }
 const blocks=world.buildings.filter(b=>b.near).map(b=>{
  const xs=b.outline.map(p=>p[0]),ys=b.outline.map(p=>p[1])
  return {...b,name:address(b),u:Math.min(...xs),v:Math.min(...ys),X:Math.max(...xs),Y:Math.max(...ys)}
 })
 function at(x,y){
  return blocks.find(b=>x>=b.u&&y>=b.v&&x<=b.X&&y<=b.Y&&inside(x,y,b.outline)&&!b.holes.some(p=>inside(x,y,p)))
 }
 function street(x,y){
  const building=at(x,y)
  if(building?.name)return building.name
  if(world.coop&&inside(x,y,world.coop))return 'Sudostroitel garages'
  let name='Frunze district',distance=Infinity
  for(const [u,v,dx,dy,n] of edges){
    const r=clamp(((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy||1),0,1)
    const d=(u+r*dx-x)**2+(v+r*dy-y)**2
    if(d<distance){name=n;distance=d}
  }
  let prior=Infinity
  const reach=[26,46,30,54,63,84,28,55,38,42]
  for(const [i,p] of landmarks.entries()){
    const d=Math.hypot(x-p.x,y-p.y)
    if(d<reach[i]&&d<prior){
      prior=d;name=p.name
    }
  }
  if(prior<Infinity)return name
  if(distance<12**2)return name
  if(y< -326&&x<150)return 'Birch grove'
  if(y< -155&&x> -80&&x<150)return 'Lenta'
  if(x>235&&y<100&&distance>55**2)return 'Ilyinskaya Street'
  if(x>115&&y>90&&distance>55**2)return 'Residential courtyard'
  return name
 }
 return {at,street}
}
